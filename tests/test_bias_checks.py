import pandas as pd
import pytest

from alphaforge.backtest.bias_checks import (
    assert_no_same_day_signal_return,
    assert_positions_use_prior_signals,
    assert_time_based_split,
)
from alphaforge.utils.errors import BacktestError


def test_bias_check_rejects_unshifted_positions() -> None:
    weights = pd.DataFrame(
        {
            "date": ["2021-01-05"],
            "symbol": ["AAPL"],
            "weight": [1.0],
            "signal_date": ["2021-01-05"],
        }
    )

    with pytest.raises(BacktestError):
        assert_positions_use_prior_signals(weights)


def test_bias_check_rejects_same_day_returns() -> None:
    with pytest.raises(BacktestError):
        assert_no_same_day_signal_return(
            pd.Series(["2021-01-05"]),
            pd.Series(["2021-01-05"]),
        )


def test_bias_check_rejects_random_train_test_split() -> None:
    train_dates = pd.Series(["2021-01-01", "2021-01-10"])
    test_dates = pd.Series(["2021-01-05", "2021-01-15"])

    with pytest.raises(BacktestError):
        assert_time_based_split(train_dates, test_dates)
