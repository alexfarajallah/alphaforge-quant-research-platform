"""Portfolio construction helpers."""

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class PortfolioConfig:
    """Portfolio construction settings."""

    strategy_type: str = "long_short"
    top_n: int = 3
    rebalance: str = "weekly"


def rebalance_signal_dates(dates: pd.DatetimeIndex, frequency: str) -> pd.DatetimeIndex:
    """Select signal dates on which the strategy rebalances."""

    if dates.empty:
        return dates
    if frequency == "daily":
        return dates
    date_series = pd.Series(dates, index=dates)
    if frequency == "weekly":
        return pd.DatetimeIndex(date_series.groupby(date_series.dt.to_period("W-FRI")).max().values)
    if frequency == "monthly":
        return pd.DatetimeIndex(date_series.groupby(date_series.dt.to_period("M")).max().values)
    raise ValueError("rebalance must be one of daily, weekly, monthly")


def construct_weights_for_scores(scores: pd.Series, config: PortfolioConfig) -> pd.Series:
    """Construct equal-weight long-only or long-short weights from cross-sectional scores."""

    clean_scores = scores.dropna().sort_values(ascending=False)
    weights = pd.Series(0.0, index=scores.index, dtype=float)
    if clean_scores.empty:
        return weights

    top_n = min(config.top_n, len(clean_scores))
    longs = clean_scores.head(top_n).index

    if config.strategy_type == "long_only":
        weights.loc[longs] = 1 / len(longs)
        return weights

    if config.strategy_type == "long_short":
        shorts = clean_scores.tail(top_n).index.difference(longs)
        if shorts.empty:
            weights.loc[longs] = 1 / len(longs)
            return weights
        weights.loc[longs] = 0.5 / len(longs)
        weights.loc[shorts] = -0.5 / len(shorts)
        return weights

    raise ValueError("strategy_type must be one of long_only, long_short")
