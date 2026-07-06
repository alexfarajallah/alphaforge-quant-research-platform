"""Market-data cleaning routines."""

import pandas as pd

from alphaforge.data.validators import (
    PRICE_COLUMNS,
    validate_market_data,
    validate_no_duplicate_symbol_dates,
    validate_positive_prices,
    validate_required_columns,
)
from alphaforge.utils.errors import DataValidationError


def clean_market_data(frame: pd.DataFrame) -> pd.DataFrame:
    """Return sorted, typed, validated OHLCV data.

    The cleaner is intentionally conservative: it forward-fills missing prices per
    symbol only after rejecting duplicate keys, then drops rows that still cannot
    be repaired. This keeps downstream factor math deterministic.
    """

    cleaned = frame.copy()
    validate_required_columns(cleaned)
    cleaned["date"] = pd.to_datetime(cleaned["date"], errors="coerce").dt.normalize()
    if cleaned["date"].isna().any():
        raise DataValidationError("Invalid dates detected")
    cleaned["symbol"] = cleaned["symbol"].astype(str).str.upper().str.strip()
    cleaned = cleaned.sort_values(["symbol", "date"]).reset_index(drop=True)
    validate_no_duplicate_symbol_dates(cleaned)
    cleaned[PRICE_COLUMNS] = cleaned.groupby("symbol", group_keys=False)[PRICE_COLUMNS].ffill()
    cleaned["volume"] = cleaned["volume"].fillna(0).astype("int64")
    if cleaned[["date", "symbol", *PRICE_COLUMNS]].isna().any().any():
        raise DataValidationError("Missing values remain after cleaning")
    validate_positive_prices(cleaned)
    validate_market_data(cleaned)
    return cleaned


def filter_market_data(
    frame: pd.DataFrame,
    universe: list[str] | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
) -> pd.DataFrame:
    """Filter market data by universe and date range."""

    filtered = frame.copy()
    filtered["date"] = pd.to_datetime(filtered["date"]).dt.normalize()
    if universe:
        universe_set = {symbol.upper() for symbol in universe}
        filtered = filtered[filtered["symbol"].str.upper().isin(universe_set)]
    if start_date:
        filtered = filtered[filtered["date"] >= pd.Timestamp(start_date)]
    if end_date:
        filtered = filtered[filtered["date"] <= pd.Timestamp(end_date)]
    return filtered.sort_values(["symbol", "date"]).reset_index(drop=True)
