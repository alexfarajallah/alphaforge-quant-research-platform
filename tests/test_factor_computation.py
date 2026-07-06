import pandas as pd

from alphaforge.factors.registry import default_registry


def test_momentum_factor_output_shape(sample_prices: pd.DataFrame) -> None:
    factor = default_registry().get("momentum_20")
    output = factor.compute(sample_prices)

    assert set(output.columns) == {"date", "symbol", "factor_name", "factor_value"}
    assert output["factor_name"].eq("momentum_20").all()
    assert output["symbol"].nunique() == sample_prices["symbol"].nunique()
    assert len(output) > 0


def test_factor_registry_lists_factors() -> None:
    names = default_registry().list_names()

    assert "momentum_20" in names
    assert "momentum_60" in names
    assert "mean_reversion_5" in names
    assert "volume_surprise" in names
    assert "ma_trend_50" in names
