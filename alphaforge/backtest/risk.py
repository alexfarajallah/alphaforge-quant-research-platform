"""Risk calculations."""

import pandas as pd


def drawdown_series(nav: pd.Series) -> pd.Series:
    """Return drawdown series from NAV."""

    running_peak = nav.cummax()
    return nav / running_peak - 1


def max_drawdown(nav: pd.Series) -> float:
    """Return maximum drawdown as a negative decimal."""

    if nav.empty:
        return 0.0
    return float(drawdown_series(nav).min())
