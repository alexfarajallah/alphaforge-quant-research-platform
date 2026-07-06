"""Look-ahead-bias and leakage checks."""

import pandas as pd

from alphaforge.utils.errors import BacktestError


def assert_positions_use_prior_signals(weights: pd.DataFrame) -> None:
    """Ensure every non-zero position uses a strictly earlier signal date.

    For close-to-close returns on date T, positions must be generated from a
    signal date earlier than T. Same-day signal/return alignment is rejected.
    """

    required = {"date", "symbol", "weight", "signal_date"}
    missing = required.difference(weights.columns)
    if missing:
        raise BacktestError(f"Weight frame missing required columns: {sorted(missing)}")
    active = weights[weights["weight"].abs() > 1e-12].copy()
    if active.empty:
        return
    active["date"] = pd.to_datetime(active["date"])
    active["signal_date"] = pd.to_datetime(active["signal_date"])
    violations = active[active["signal_date"] >= active["date"]]
    if not violations.empty:
        sample = violations[["date", "symbol", "signal_date"]].head(5).to_dict("records")
        raise BacktestError(f"Look-ahead bias detected: positions not lagged: {sample}")


def assert_no_same_day_signal_return(signal_dates: pd.Series, return_dates: pd.Series) -> None:
    """Reject same-day close-to-close signal/return usage."""

    signal_dt = pd.to_datetime(signal_dates).reset_index(drop=True)
    return_dt = pd.to_datetime(return_dates).reset_index(drop=True)
    violations = signal_dt >= return_dt
    if violations.any():
        raise BacktestError("Signals must be dated before the returns they are applied to")


def assert_time_based_split(train_dates: pd.Series, test_dates: pd.Series) -> None:
    """Verify that model train/test splits are chronological, not random."""

    train_dt = pd.to_datetime(train_dates)
    test_dt = pd.to_datetime(test_dates)
    if train_dt.empty or test_dt.empty:
        raise BacktestError("Train and test date sets must both be non-empty")
    if train_dt.max() >= test_dt.min():
        raise BacktestError("Train/test split is not time based")
