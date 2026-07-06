"""Market-data loading helpers."""

from pathlib import Path

import pandas as pd

from alphaforge.data.cleaning import clean_market_data
from alphaforge.data.sample_data import DEFAULT_UNIVERSE, generate_synthetic_ohlcv


def load_csv(path: str | Path, clean: bool = True) -> pd.DataFrame:
    """Load OHLCV data from CSV."""

    frame = pd.read_csv(path)
    return clean_market_data(frame) if clean else frame


def load_sample_data(
    start_date: str = "2020-01-01",
    end_date: str = "2024-12-31",
    symbols: list[str] | None = None,
    seed: int = 42,
) -> pd.DataFrame:
    """Generate deterministic built-in sample market data."""

    return generate_synthetic_ohlcv(
        symbols=symbols or DEFAULT_UNIVERSE,
        start_date=start_date,
        end_date=end_date,
        seed=seed,
    )
