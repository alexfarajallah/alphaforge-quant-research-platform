import pandas as pd

from alphaforge.backtest.engine import BacktestConfig, BacktestEngine
from alphaforge.factors.registry import default_registry


def test_transaction_costs_reduce_net_returns(sample_prices: pd.DataFrame) -> None:
    signals = default_registry().get("momentum_20").compute(sample_prices)
    result = BacktestEngine().run(
        prices=sample_prices,
        signals=signals,
        config=BacktestConfig(transaction_cost_bps=10, top_n=2, rebalance="weekly"),
    )

    assert (
        result.daily_returns["net_return"] <= result.daily_returns["gross_return"] + 1e-12
    ).all()
    assert result.daily_returns["transaction_cost"].sum() > 0
