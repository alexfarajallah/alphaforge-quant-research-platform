"""Mean-reversion factors."""

import pandas as pd

from alphaforge.factors.base import Factor, _format_factor_output, _prepare_prices


class MeanReversionFactor(Factor):
    """Short-term reversal signal.

    The factor is the negative recent return: assets with weaker short-term
    performance receive higher scores.
    """

    def __init__(self, lookback: int = 5) -> None:
        super().__init__(
            name=f"mean_reversion_{lookback}",
            lookback=lookback,
            description=f"Negative {lookback}-day adjusted-close return",
        )

    def compute(self, prices: pd.DataFrame) -> pd.DataFrame:
        working = _prepare_prices(prices)
        recent_return = working.groupby("symbol")["adjusted_close"].pct_change(self.lookback)
        return _format_factor_output(working, -recent_return, self.name)
