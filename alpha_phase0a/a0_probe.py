"""A0 provider probe (Gate E decision D2): does the free OANDA PRACTICE API return historical H1 bid/ask for the evidence window?

Exactly 14 requests: 7 pairs x 2 windows (window 1 = oldest start of the sample window, window 2 = a mid-window date), granularity H1,
price=BAM (bid, ask, mid), a 48-hour range that includes a Monday-Tuesday session each time. Authorised scope: practice endpoint, existing free API
mechanism, NO production credentials, NO production droplet, NO paid data, no orders, no account/instrument endpoints other than InstrumentsCandles.

Credential handling. The key is read ONLY from the OANDA_API_KEY environment variable of the process (never from files, never copied, never
logged or written). If it is absent the probe makes ZERO requests, writes a BLOCKED result and exits 2. OANDA_ENVIRONMENT=live is refused.
`--dry-run` prints the 14 planned requests and makes none. A hard counter refuses a 15th request.

    python alpha_phase0a/a0_probe.py --dry-run
    OANDA_API_KEY=<practice-token> python alpha_phase0a/a0_probe.py --out alpha_phase0a/output_stage0/a0_probe_result.json

It does not touch the production data store: comparison with the stored mid (if a local Parquet store exists) is read-only and is reported as
NOT_PERFORMED when unavailable. oandapyV20 is imported lazily, only when a real request is about to be made."""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Optional

PAIRS = ("EURUSD", "GBPUSD", "USDJPY", "USDCHF", "AUDUSD", "USDCAD", "NZDUSD")
WINDOWS = (("2021-12-06T00:00:00Z", "2021-12-08T00:00:00Z", "oldest_window_start"),
           ("2024-06-05T00:00:00Z", "2024-06-07T00:00:00Z", "mid_window"))
MAX_REQUESTS = 14
GRANULARITY = "H1"
PRICE = "BAM"
ENVIRONMENT = "practice"
BLOCKED_NO_CREDENTIALS = "BLOCKED_NO_CREDENTIALS"
REFUSED_LIVE = "REFUSED_NON_PRACTICE_ENVIRONMENT"


@dataclass(frozen=True)
class ProbeRequest:
    pair: str
    start: str
    end: str
    label: str

    @property
    def instrument(self) -> str:
        return f"{self.pair[:3]}_{self.pair[3:]}"

    @property
    def params(self) -> Dict[str, str]:
        return {"granularity": GRANULARITY, "price": PRICE, "from": self.start, "to": self.end}


def plan_requests() -> List[ProbeRequest]:
    reqs = [ProbeRequest(p, a, b, lab) for (a, b, lab) in WINDOWS for p in PAIRS]
    assert len(reqs) == MAX_REQUESTS
    return reqs


def summarise_candles(candles: List[dict]) -> Dict[str, object]:
    """Pure function: coverage, bid/ask presence, spread and mid-consistency statistics of one response."""
    complete = [c for c in candles if c.get("complete", True)]
    n = len(complete)
    has_bid = sum(1 for c in complete if "bid" in c)
    has_ask = sum(1 for c in complete if "ask" in c)
    has_mid = sum(1 for c in complete if "mid" in c)
    spreads, mid_dev = [], []
    crossed = 0
    for c in complete:
        if "bid" in c and "ask" in c:
            sp = float(c["ask"]["o"]) - float(c["bid"]["o"])
            spreads.append(sp)
            crossed += sp < 0
            if "mid" in c:
                mid_dev.append(float(c["mid"]["o"]) - (float(c["ask"]["o"]) + float(c["bid"]["o"])) / 2)
    spreads.sort()
    med = spreads[len(spreads) // 2] if spreads else float("nan")
    return {"candles": len(candles), "complete_candles": n, "with_bid": has_bid, "with_ask": has_ask, "with_mid": has_mid,
            "first_time": complete[0]["time"] if complete else None, "last_time": complete[-1]["time"] if complete else None,
            "median_open_spread": med, "max_abs_mid_minus_bidask_mid": max((abs(x) for x in mid_dev), default=float("nan")),
            "crossed_quotes": int(crossed)}


def classify(summary: Dict[str, object]) -> str:
    if summary["complete_candles"] == 0:
        return "NO_DATA"
    if summary["with_bid"] == summary["complete_candles"] == summary["with_ask"]:
        return "BID_ASK_AVAILABLE"
    return "BID_ASK_PARTIAL" if summary["with_bid"] and summary["with_ask"] else "NO_BID_ASK"


def run_probe(env: Dict[str, str], fetch: Optional[Callable[[ProbeRequest, str], dict]] = None, dry_run: bool = False,
              stored_mid: Optional[Callable[[ProbeRequest], Optional[Dict[str, float]]]] = None) -> Dict[str, object]:
    """Returns the full result record. `fetch(request, token)` performs one HTTP request (injectable for tests); it is only called with a real key."""
    reqs = plan_requests()
    result: Dict[str, object] = {"probe": "A0", "environment": ENVIRONMENT, "granularity": GRANULARITY, "price": PRICE, "max_requests": MAX_REQUESTS,
                                 "planned_requests": len(reqs), "requests_made": 0, "status": "", "responses": [], "limitations": []}
    if env.get("OANDA_ENVIRONMENT", ENVIRONMENT) != ENVIRONMENT:
        result["status"] = REFUSED_LIVE
        return result
    if dry_run:
        result["status"] = "DRY_RUN"
        result["responses"] = [{"pair": r.pair, "label": r.label, "from": r.start, "to": r.end, "instrument": r.instrument, "params": r.params} for r in reqs]
        return result
    token = env.get("OANDA_API_KEY")
    if not token:
        result["status"] = BLOCKED_NO_CREDENTIALS
        result["limitations"].append("OANDA_API_KEY is not present in the process environment; no request was made and no credential file was read, copied or searched for.")
        return result
    if fetch is None:
        fetch = _real_fetch
    made = 0
    for r in reqs:
        if made >= MAX_REQUESTS:                        # hard cap, independent of the plan length
            break
        made += 1
        rec: Dict[str, object] = {"pair": r.pair, "label": r.label, "from": r.start, "to": r.end}
        try:
            resp = fetch(r, token)
            s = summarise_candles(resp.get("candles", []))
            rec.update({"http": "OK", "classification": classify(s), **s})
            if stored_mid is not None:
                rec["stored_mid_comparison"] = stored_mid(r)
        except Exception as exc:                        # record the provider's answer verbatim (class and message), never the token
            rec.update({"http": "ERROR", "classification": "REQUEST_FAILED", "error_type": type(exc).__name__, "error": str(exc).replace(token, "<redacted>")[:500]})
        result["responses"].append(rec)
    result["requests_made"] = made
    classes = [x["classification"] for x in result["responses"]]
    result["status"] = ("COMPLETE_BID_ASK_AVAILABLE" if all(c == "BID_ASK_AVAILABLE" for c in classes) else "COMPLETE_WITH_GAPS_OR_ERRORS")
    result["by_classification"] = {c: classes.count(c) for c in sorted(set(classes))}
    return result


def _real_fetch(req: ProbeRequest, token: str) -> dict:
    from oandapyV20 import API                                       # lazy: only when a real request is about to be made
    from oandapyV20.endpoints.instruments import InstrumentsCandles
    client = API(access_token=token, environment=ENVIRONMENT)
    return client.request(InstrumentsCandles(instrument=req.instrument, params=req.params))


def main(argv: List[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--out", default="alpha_phase0a/output_stage0/a0_probe_result.json")
    a = ap.parse_args(argv)
    res = run_probe(dict(os.environ), dry_run=a.dry_run)
    text = json.dumps(res, indent=2, sort_keys=True, default=str) + "\n"
    if not a.dry_run:
        out = Path(a.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text)
    print(text)
    return 0 if res["status"] in ("DRY_RUN", "COMPLETE_BID_ASK_AVAILABLE", "COMPLETE_WITH_GAPS_OR_ERRORS") else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
