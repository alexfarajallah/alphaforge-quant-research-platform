"""Volume-based factors."""

import pandas as pd

from alphaforge.factors.base import Factor, _format_factor_output, _prepare_prices


class VolumeSurpriseFactor(Factor):
    """Volume relative to recent average volume."""

    def __init__(self, lookback: int = 20) -> None:
        super().__init__(
            name="volume_surprise",
            lookback=lookback,
            description=f"Volume divided by {lookback}-day average volume minus one",
        )

    def compute(self, prices: pd.DataFrame) -> pd.DataFrame:
        working = _prepare_prices(prices)
        average_volume = working.groupby("symbol")["volume"].transform(
            lambda series: series.rolling(self.lookback, min_periods=self.lookback).mean()
        )
        values = working["volume"] / average_volume - 1
        return _format_factor_output(working, values, self.name)
