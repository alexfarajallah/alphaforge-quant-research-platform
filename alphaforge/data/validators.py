"""Validation for OHLCV market data."""

from dataclasses import dataclass

import pandas as pd

from alphaforge.utils.errors import DataValidationError

REQUIRED_COLUMNS = {
    "date",
    "symbol",
    "open",
    "high",
    "low",
    "close",
    "adjusted_close",
    "volume",
}

PRICE_COLUMNS = ["open", "high", "low", "close", "adjusted_close"]


@dataclass(frozen=True)
class ValidationReport:
    """Summary of a successful market-data validation."""

    rows: int
    symbols: int
    start_date: pd.Timestamp
    end_date: pd.Timestamp


def validate_required_columns(frame: pd.DataFrame) -> None:
    """Ensure all required market-data columns are present."""

    missing = sorted(REQUIRED_COLUMNS.difference(frame.columns))
    if missing:
        raise DataValidationError(f"Missing required columns: {missing}")


def validate_no_duplicate_symbol_dates(frame: pd.DataFrame) -> None:
    """Reject duplicate symbol/date observations."""

    duplicates = frame.duplicated(subset=["symbol", "date"], keep=False)
    if duplicates.any():
        sample = frame.loc[duplicates, ["symbol", "date"]].head(5).to_dict("records")
        raise DataValidationError(f"Duplicate symbol/date rows detected: {sample}")


def validate_positive_prices(frame: pd.DataFrame) -> None:
    """Reject zero or negative price observations."""

    invalid = (frame[PRICE_COLUMNS] <= 0).any(axis=1)
    if invalid.any():
        sample = frame.loc[invalid, ["symbol", "date", *PRICE_COLUMNS]].head(5).to_dict("records")
        raise DataValidationError(f"Non-positive prices detected: {sample}")


def validate_market_data(frame: pd.DataFrame) -> ValidationReport:
    """Validate OHLCV data and return a compact report."""

    validate_required_columns(frame)
    working = frame.copy()
    working["date"] = pd.to_datetime(working["date"], errors="coerce")
    if working["date"].isna().any():
        raise DataValidationError("Invalid dates detected")
    if working["symbol"].isna().any():
        raise DataValidationError("Missing symbols detected")
    if working[list(REQUIRED_COLUMNS)].isna().any().any():
        raise DataValidationError("Missing values detected in required columns")
    validate_no_duplicate_symbol_dates(working)
    validate_positive_prices(working)
    if (working["volume"] < 0).any():
        raise DataValidationError("Negative volume detected")

    return ValidationReport(
        rows=len(working),
        symbols=working["symbol"].nunique(),
        start_date=working["date"].min(),
        end_date=working["date"].max(),
    )
