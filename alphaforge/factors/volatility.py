"""Volatility factors."""

import pandas as pd

from alphaforge.factors.base import Factor, _format_factor_output, _prepare_prices


class VolatilityFactor(Factor):
    """Rolling realized volatility from adjusted-close returns."""

    def __init__(self, lookback: int = 20) -> None:
        super().__init__(
            name=f"volatility_{lookback}",
            lookback=lookback,
            description=f"{lookback}-day realized volatility",
        )

    def compute(self, prices: pd.DataFrame) -> pd.DataFrame:
        working = _prepare_prices(prices)
        returns = working.groupby("symbol")["adjusted_close"].pct_change()
        values = returns.groupby(working["symbol"]).transform(
            lambda series: series.rolling(self.lookback, min_periods=self.lookback).std()
        )
        return _format_factor_output(working, values, self.name)
