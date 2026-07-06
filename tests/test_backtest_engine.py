import pandas as pd

from alphaforge.backtest.bias_checks import assert_positions_use_prior_signals
from alphaforge.backtest.engine import BacktestConfig, BacktestEngine
from alphaforge.factors.registry import default_registry


def test_backtest_generates_daily_returns(sample_prices: pd.DataFrame) -> None:
    signals = default_registry().get("momentum_20").compute(sample_prices)
    result = BacktestEngine().run(
        prices=sample_prices,
        signals=signals,
        config=BacktestConfig(strategy_type="long_short", top_n=2, rebalance="weekly"),
    )

    assert not result.daily_returns.empty
    assert {"gross_return", "net_return", "nav", "turnover"}.issubset(result.daily_returns.columns)
    assert result.metrics["final_nav"] > 0
    assert_positions_use_prior_signals(result.portfolio_weights)


def test_no_lookahead_bias_signal_shift(sample_prices: pd.DataFrame) -> None:
    signals = default_registry().get("momentum_20").compute(sample_prices)
    result = BacktestEngine().run(
        prices=sample_prices,
        signals=signals,
        config=BacktestConfig(strategy_type="long_only", top_n=2, rebalance="daily"),
    )

    active = result.portfolio_weights[result.portfolio_weights["weight"].abs() > 0]
    assert not active.empty
    assert (pd.to_datetime(active["signal_date"]) < pd.to_datetime(active["date"])).all()
