"""Transaction-cost-aware backtesting engine."""

from dataclasses import dataclass

import pandas as pd

from alphaforge.backtest.bias_checks import assert_positions_use_prior_signals
from alphaforge.backtest.costs import calculate_transaction_costs, calculate_turnover
from alphaforge.backtest.metrics import calculate_performance_metrics, sanitize_metrics
from alphaforge.backtest.portfolio import (
    PortfolioConfig,
    construct_weights_for_scores,
    rebalance_signal_dates,
)
from alphaforge.utils.errors import BacktestError


@dataclass(frozen=True)
class BacktestConfig:
    """Backtest settings."""

    strategy_type: str = "long_short"
    top_n: int = 3
    rebalance: str = "weekly"
    transaction_cost_bps: float = 5.0
    starting_capital: float = 100_000.0


@dataclass
class BacktestResult:
    """Backtest outputs."""

    daily_returns: pd.DataFrame
    portfolio_weights: pd.DataFrame
    metrics: dict[str, float]


class BacktestEngine:
    """Rank-based factor backtesting engine with explicit signal lagging."""

    def run(
        self,
        prices: pd.DataFrame,
        signals: pd.DataFrame,
        config: BacktestConfig,
    ) -> BacktestResult:
        """Run a causal factor backtest.

        Factor values are produced at close T. The engine shifts target weights
        by one trading date before multiplying by close-to-close returns, so no
        return on date T can use a signal from date T.
        """

        price_matrix = self._price_matrix(prices)
        returns = price_matrix.pct_change().fillna(0.0)
        score_matrix = self._score_matrix(signals, price_matrix.index, price_matrix.columns)
        target_weights, target_signal_dates = self._target_weights(score_matrix, config)

        # This is the critical anti-lookahead step: T signals become active on
        # the next market date, then remain in force until the next rebalance.
        effective_weights = target_weights.shift(1).fillna(0.0)
        effective_signal_dates = target_signal_dates.shift(1)

        turnover = calculate_turnover(effective_weights)
        gross_returns = (effective_weights * returns).sum(axis=1)
        transaction_cost = calculate_transaction_costs(turnover, config.transaction_cost_bps)
        net_returns = gross_returns - transaction_cost
        nav = config.starting_capital * (1 + net_returns).cumprod()

        daily_returns = pd.DataFrame(
            {
                "date": returns.index,
                "gross_return": gross_returns.values,
                "transaction_cost": transaction_cost.values,
                "net_return": net_returns.values,
                "nav": nav.values,
                "turnover": turnover.values,
            }
        )
        portfolio_weights = self._weights_long_frame(effective_weights, effective_signal_dates)
        assert_positions_use_prior_signals(portfolio_weights)
        metrics = sanitize_metrics(
            calculate_performance_metrics(daily_returns, config.starting_capital)
        )
        return BacktestResult(
            daily_returns=daily_returns.reset_index(drop=True),
            portfolio_weights=portfolio_weights.reset_index(drop=True),
            metrics=metrics,
        )

    def _price_matrix(self, prices: pd.DataFrame) -> pd.DataFrame:
        required = {"date", "symbol", "adjusted_close"}
        missing = required.difference(prices.columns)
        if missing:
            raise BacktestError(f"Price data missing required columns: {sorted(missing)}")
        working = prices.copy()
        working["date"] = pd.to_datetime(working["date"]).dt.normalize()
        matrix = working.pivot(index="date", columns="symbol", values="adjusted_close").sort_index()
        matrix = matrix.ffill().dropna(how="all")
        if matrix.empty:
            raise BacktestError("No price data available for backtest")
        return matrix

    def _score_matrix(
        self,
        signals: pd.DataFrame,
        dates: pd.DatetimeIndex,
        symbols: pd.Index,
    ) -> pd.DataFrame:
        required = {"date", "symbol", "factor_value"}
        missing = required.difference(signals.columns)
        if missing:
            raise BacktestError(f"Signal data missing required columns: {sorted(missing)}")
        working = signals.copy()
        working["date"] = pd.to_datetime(working["date"]).dt.normalize()
        if "factor_name" in working.columns:
            working["factor_value"] = working.groupby(["date", "factor_name"])[
                "factor_value"
            ].transform(_zscore)
        scores = working.groupby(["date", "symbol"], as_index=False)["factor_value"].mean()
        matrix = scores.pivot(index="date", columns="symbol", values="factor_value")
        return matrix.reindex(index=dates, columns=symbols)

    def _target_weights(
        self,
        score_matrix: pd.DataFrame,
        config: BacktestConfig,
    ) -> tuple[pd.DataFrame, pd.DataFrame]:
        portfolio_config = PortfolioConfig(
            strategy_type=config.strategy_type,
            top_n=config.top_n,
            rebalance=config.rebalance,
        )
        weights = pd.DataFrame(0.0, index=score_matrix.index, columns=score_matrix.columns)
        signal_dates = pd.DataFrame(pd.NaT, index=score_matrix.index, columns=score_matrix.columns)
        rebalance_dates = set(rebalance_signal_dates(score_matrix.index, config.rebalance))
        current_weights = pd.Series(0.0, index=score_matrix.columns, dtype=float)
        current_signal_date = pd.Series(pd.NaT, index=score_matrix.columns, dtype="datetime64[ns]")

        for date in score_matrix.index:
            if date in rebalance_dates:
                current_weights = construct_weights_for_scores(
                    score_matrix.loc[date],
                    portfolio_config,
                )
                active_symbols = current_weights[current_weights.abs() > 1e-12].index
                current_signal_date = pd.Series(
                    pd.NaT,
                    index=score_matrix.columns,
                    dtype="datetime64[ns]",
                )
                current_signal_date.loc[active_symbols] = date
            weights.loc[date] = current_weights
            signal_dates.loc[date] = current_signal_date
        return weights, signal_dates

    def _weights_long_frame(
        self,
        weights: pd.DataFrame,
        signal_dates: pd.DataFrame,
    ) -> pd.DataFrame:
        rows: list[dict[str, object]] = []
        for date in weights.index:
            day_weights = weights.loc[date]
            for symbol, weight in day_weights.items():
                if abs(float(weight)) <= 1e-12:
                    continue
                rows.append(
                    {
                        "date": date,
                        "symbol": symbol,
                        "weight": float(weight),
                        "signal_date": signal_dates.loc[date, symbol],
                    }
                )
        return pd.DataFrame(rows, columns=["date", "symbol", "weight", "signal_date"])


def _zscore(series: pd.Series) -> pd.Series:
    std = series.std(ddof=0)
    if std == 0 or pd.isna(std):
        return series * 0
    return (series - series.mean()) / std
