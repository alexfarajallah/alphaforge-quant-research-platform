"""Base interface for alpha factors."""

from abc import ABC, abstractmethod
from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class Factor(ABC):
    """Base factor interface.

    Factor values may use information through date T. The backtest engine shifts
    these values before trading so T signals affect returns no earlier than T+1.
    """

    name: str
    lookback: int
    description: str

    @abstractmethod
    def compute(self, prices: pd.DataFrame) -> pd.DataFrame:
        """Compute factor values with columns date, symbol, factor_name, factor_value."""


def _prepare_prices(prices: pd.DataFrame) -> pd.DataFrame:
    working = prices.copy()
    working["date"] = pd.to_datetime(working["date"]).dt.normalize()
    working = working.sort_values(["symbol", "date"]).reset_index(drop=True)
    return working


def _format_factor_output(
    prices: pd.DataFrame,
    values: pd.Series,
    factor_name: str,
) -> pd.DataFrame:
    output = prices.loc[:, ["date", "symbol"]].copy()
    output["factor_name"] = factor_name
    output["factor_value"] = values.astype(float)
    return output.dropna(subset=["factor_value"]).reset_index(drop=True)
