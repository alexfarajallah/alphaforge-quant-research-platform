"""Momentum factors."""

import pandas as pd

from alphaforge.factors.base import Factor, _format_factor_output, _prepare_prices


class MomentumFactor(Factor):
    """Close-to-close momentum over a fixed lookback window."""

    def __init__(self, lookback: int) -> None:
        super().__init__(
            name=f"momentum_{lookback}",
            lookback=lookback,
            description=f"{lookback}-day adjusted-close momentum",
        )

    def compute(self, prices: pd.DataFrame) -> pd.DataFrame:
        working = _prepare_prices(prices)
        values = working.groupby("symbol")["adjusted_close"].pct_change(self.lookback)
        return _format_factor_output(working, values, self.name)


class MovingAverageTrendFactor(Factor):
    """Trend signal based on price relative to its moving average."""

    def __init__(self, lookback: int = 50) -> None:
        super().__init__(
            name=f"ma_trend_{lookback}",
            lookback=lookback,
            description=f"Adjusted close relative to {lookback}-day moving average",
        )

    def compute(self, prices: pd.DataFrame) -> pd.DataFrame:
        working = _prepare_prices(prices)
        rolling_mean = working.groupby("symbol")["adjusted_close"].transform(
            lambda series: series.rolling(self.lookback, min_periods=self.lookback).mean()
        )
        values = working["adjusted_close"] / rolling_mean - 1
        return _format_factor_output(working, values, self.name)
