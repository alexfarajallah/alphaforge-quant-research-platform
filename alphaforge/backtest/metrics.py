"""Performance metrics."""

import math
from typing import Any

import numpy as np
import pandas as pd

from alphaforge.backtest.risk import max_drawdown

TRADING_DAYS_PER_YEAR = 252


def calculate_performance_metrics(
    daily_returns: pd.DataFrame,
    starting_capital: float,
) -> dict[str, float]:
    """Calculate common risk/performance metrics from backtest output."""

    if daily_returns.empty:
        return {
            "total_return": 0.0,
            "cagr": 0.0,
            "annualized_volatility": 0.0,
            "sharpe_ratio": 0.0,
            "sortino_ratio": 0.0,
            "maximum_drawdown": 0.0,
            "calmar_ratio": 0.0,
            "win_rate": 0.0,
            "average_daily_return": 0.0,
            "best_day": 0.0,
            "worst_day": 0.0,
            "average_turnover": 0.0,
            "total_transaction_costs": 0.0,
            "final_nav": starting_capital,
        }

    net_returns = daily_returns["net_return"].astype(float)
    nav = daily_returns["nav"].astype(float)
    periods = max(len(net_returns), 1)
    total_return = nav.iloc[-1] / starting_capital - 1
    cagr = (1 + total_return) ** (TRADING_DAYS_PER_YEAR / periods) - 1 if total_return > -1 else -1
    volatility = net_returns.std(ddof=0) * math.sqrt(TRADING_DAYS_PER_YEAR)
    sharpe = _safe_ratio(net_returns.mean() * TRADING_DAYS_PER_YEAR, volatility)
    downside = net_returns[net_returns < 0]
    downside_volatility = downside.std(ddof=0) * math.sqrt(TRADING_DAYS_PER_YEAR)
    sortino = _safe_ratio(net_returns.mean() * TRADING_DAYS_PER_YEAR, downside_volatility)
    mdd = max_drawdown(nav)
    calmar = _safe_ratio(cagr, abs(mdd))

    return {
        "total_return": float(total_return),
        "cagr": float(cagr),
        "annualized_volatility": float(volatility),
        "sharpe_ratio": float(sharpe),
        "sortino_ratio": float(sortino),
        "maximum_drawdown": float(mdd),
        "calmar_ratio": float(calmar),
        "win_rate": float((net_returns > 0).mean()),
        "average_daily_return": float(net_returns.mean()),
        "best_day": float(net_returns.max()),
        "worst_day": float(net_returns.min()),
        "average_turnover": float(daily_returns["turnover"].mean()),
        "total_transaction_costs": float(daily_returns["transaction_cost"].sum()),
        "final_nav": float(nav.iloc[-1]),
    }


def sanitize_metrics(metrics: dict[str, Any]) -> dict[str, float]:
    """Replace NaN/inf with JSON-safe finite values."""

    output: dict[str, float] = {}
    for key, value in metrics.items():
        number = float(value)
        output[key] = number if np.isfinite(number) else 0.0
    return output


def _safe_ratio(numerator: float, denominator: float) -> float:
    if denominator == 0 or not np.isfinite(denominator):
        return 0.0
    return numerator / denominator
