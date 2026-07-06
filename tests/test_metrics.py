import pandas as pd

from alphaforge.backtest.metrics import calculate_performance_metrics
from alphaforge.backtest.risk import max_drawdown


def test_max_drawdown_calculation() -> None:
    nav = pd.Series([100.0, 120.0, 90.0, 110.0])

    assert max_drawdown(nav) == -0.25


def test_sharpe_ratio_exists() -> None:
    daily_returns = pd.DataFrame(
        {
            "net_return": [0.01, -0.005, 0.002, 0.004],
            "nav": [101000, 100495, 100696, 101099],
            "turnover": [0.0, 0.1, 0.2, 0.0],
            "transaction_cost": [0.0, 0.00005, 0.0001, 0.0],
        }
    )

    metrics = calculate_performance_metrics(daily_returns, starting_capital=100_000)

    assert "sharpe_ratio" in metrics
    assert "maximum_drawdown" in metrics
