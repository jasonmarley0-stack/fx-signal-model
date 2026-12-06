"""Total-return series validation, licence ledger and currency conversion. Price-return series are never silently substituted for total returns."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

import numpy as np
import pandas as pd

KINDS = ("TOTAL_RETURN", "PRICE_RETURN", "CASH")


class PriceReturnSubstitutionError(ValueError):
    """A price-return series was supplied where a total-return series is required."""


class SeriesValidationError(ValueError):
    pass


@dataclass(frozen=True)
class LicenceEntry:
    licence_id: str
    source: str
    terms_url: str
    terms_summary: str
    retrieval_date: str
    sha256: str
    personal_use_only: bool
    redistribution_allowed: bool


class LicenceLedger:
    REQUIRED = ("licence_id", "source", "terms_url", "terms_summary", "retrieval_date", "sha256")

    def __init__(self):
        self._e: Dict[str, LicenceEntry] = {}

    def add(self, entry: LicenceEntry) -> None:
        for f in self.REQUIRED:
            if not getattr(entry, f):
                raise SeriesValidationError(f"licence entry missing {f}")
        if entry.licence_id in self._e:
            raise SeriesValidationError("duplicate licence id")
        self._e[entry.licence_id] = entry

    def get(self, licence_id: str) -> LicenceEntry:
        if licence_id not in self._e:
            raise SeriesValidationError(f"series has no licence ledger entry: {licence_id}")
        return self._e[licence_id]


@dataclass
class Series:
    name: str
    kind: str                     # TOTAL_RETURN | PRICE_RETURN | CASH
    currency: str
    returns: pd.Series            # simple monthly returns, PeriodIndex('M')
    licence_id: str
    known_from_days_after_month_end: int = 0     # point-in-time availability lag

    def __post_init__(self):
        if self.kind not in KINDS:
            raise SeriesValidationError(f"bad kind {self.kind}")


def validate(series: Series, ledger: LicenceLedger) -> None:
    ledger.get(series.licence_id)
    r = series.returns
    if not isinstance(r.index, pd.PeriodIndex) or r.index.freqstr != "M":
        raise SeriesValidationError("index must be a monthly PeriodIndex")
    if not r.index.is_monotonic_increasing or r.index.has_duplicates:
        raise SeriesValidationError("index must be sorted and unique")
    if r.isna().any():
        raise SeriesValidationError("missing returns")
    full = pd.period_range(r.index[0], r.index[-1], freq="M")
    if len(full) != len(r):
        raise SeriesValidationError("gaps in monthly index")
    if (r <= -1).any():
        raise SeriesValidationError("return <= -100%")


def require_total_return(series: Series) -> Series:
    if series.kind == "PRICE_RETURN":
        raise PriceReturnSubstitutionError(f"{series.name} is a price-return series; a total-return series (dividends reinvested) is required")
    return series


def to_base_currency(local_returns: pd.Series, fx_return_to_base: pd.Series) -> pd.Series:
    """(1 + r_base) = (1 + r_local)(1 + fx), where fx is the local-currency return against the base currency. Indices must match exactly."""
    if not local_returns.index.equals(fx_return_to_base.index):
        raise SeriesValidationError("currency conversion needs identical monthly indices")
    return (1 + local_returns) * (1 + fx_return_to_base) - 1
