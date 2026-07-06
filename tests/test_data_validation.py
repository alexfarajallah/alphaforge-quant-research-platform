import pandas as pd
import pytest

from alphaforge.data.loaders import load_sample_data
from alphaforge.data.validators import DataValidationError, validate_market_data


def test_sample_data_generation() -> None:
    frame = load_sample_data(
        start_date="2021-01-01",
        end_date="2021-01-31",
        symbols=["AAPL", "MSFT"],
        seed=1,
    )

    assert set(frame["symbol"]) == {"AAPL", "MSFT"}
    assert {"date", "symbol", "open", "high", "low", "close", "adjusted_close", "volume"}.issubset(
        frame.columns
    )
    assert len(frame) > 0


def test_data_validation_rejects_missing_columns(sample_prices: pd.DataFrame) -> None:
    broken = sample_prices.drop(columns=["adjusted_close"])

    with pytest.raises(DataValidationError):
        validate_market_data(broken)


def test_data_validation_rejects_duplicate_symbol_date(sample_prices: pd.DataFrame) -> None:
    broken = pd.concat([sample_prices, sample_prices.iloc[[0]]], ignore_index=True)

    with pytest.raises(DataValidationError):
        validate_market_data(broken)
