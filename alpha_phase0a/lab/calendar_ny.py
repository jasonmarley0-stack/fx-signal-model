"""Clock, trading-day and closure-evidence helpers (CSC 1.1.0). All times are UTC pandas Timestamps unless stated."""
from __future__ import annotations

from datetime import date, timedelta

import pandas as pd

NY = "America/New_York"
LON = "Europe/London"
HOLIDAY_WINDOW_START = (12, 24)   # conventional holiday window, NY local dates Dec 24 .. Jan 2
HOLIDAY_WINDOW_END = (1, 2)
MIN_CLOSURE_RUN_HOURS = 6


def local_to_utc(d: date, hhmm: str, tz: str) -> pd.Timestamp:
    """Local wall-clock instant to UTC; a nonexistent or ambiguous local time raises (never silently shifted)."""
    h, m = (int(x) for x in hhmm.split(":"))
    return pd.Timestamp(d.year, d.month, d.day, h, m).tz_localize(tz, ambiguous="raise", nonexistent="raise").tz_convert("UTC")


def day_start_utc(label: date) -> pd.Timestamp:
    """A NY trading day labelled L runs from 17:00 New York on L-1 to 17:00 New York on L."""
    return local_to_utc(label - timedelta(days=1), "17:00", NY)


def day_end_utc(label: date) -> pd.Timestamp:
    return local_to_utc(label, "17:00", NY)


def labels_of_bar_opens(index: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Vectorised NY trading-day label (as midnight timestamps) of each bar open; wall-clock arithmetic, DST-safe."""
    ny_naive = index.tz_convert(NY).tz_localize(None)
    return (ny_naive + pd.Timedelta(hours=7)).normalize()


def in_weekly_closure(ts: pd.Timestamp) -> bool:
    """Friday 17:00 New York (inclusive) to Sunday 17:00 New York (exclusive)."""
    ny = ts.tz_convert(NY)
    wd, hr = ny.weekday(), ny.hour + ny.minute / 60.0
    return (wd == 4 and hr >= 17) or wd == 5 or (wd == 6 and hr < 17)


def in_holiday_window(ts: pd.Timestamp) -> bool:
    ny = ts.tz_convert(NY)
    md = (ny.month, ny.day)
    return md >= HOLIDAY_WINDOW_START or md <= HOLIDAY_WINDOW_END


def expected_slots(label: date) -> list[pd.Timestamp]:
    """The 24 hourly bar-open slots of the NY trading day `label` (a Monday-Friday date)."""
    s = day_start_utc(label)
    return [s + pd.Timedelta(hours=i) for i in range(24)]


def runs(slots: list[pd.Timestamp]) -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    """Group sorted hourly slots into maximal consecutive runs; returns [(first_slot, last_slot)]."""
    out: list[tuple[pd.Timestamp, pd.Timestamp]] = []
    for s in sorted(slots):
        if out and s - out[-1][1] == pd.Timedelta(hours=1):
            out[-1] = (out[-1][0], s)
        else:
            out.append((s, s))
    return out
