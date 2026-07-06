"""Transaction-cost calculations."""

import pandas as pd


def bps_to_rate(basis_points: float) -> float:
    """Convert basis points to decimal rate."""

    return basis_points / 10_000


def calculate_turnover(weights: pd.DataFrame) -> pd.Series:
    """Calculate one-way turnover from a date-indexed weight matrix."""

    if weights.empty:
        return pd.Series(dtype=float)
    previous = weights.shift(1).fillna(0.0)
    return (weights.fillna(0.0) - previous).abs().sum(axis=1)


def calculate_transaction_costs(turnover: pd.Series, transaction_cost_bps: float) -> pd.Series:
    """Return transaction costs as return drag."""

    return turnover * bps_to_rate(transaction_cost_bps)
