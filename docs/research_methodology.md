# Research Methodology

AlphaForge is a research-platform demonstration, not a profitability claim. The methodology is intentionally simple so correctness and reproducibility are easy to inspect.

## Factor Methodology

Implemented factors:

- `momentum_20`: 20-day adjusted-close return.
- `momentum_60`: 60-day adjusted-close return.
- `mean_reversion_5`: negative 5-day adjusted-close return.
- `volatility_20`: 20-day rolling standard deviation of daily adjusted-close returns.
- `volume_surprise`: current volume divided by 20-day average volume minus one.
- `ma_trend_50`: adjusted close divided by 50-day moving average minus one.

When multiple factors are supplied, AlphaForge z-scores each factor cross-sectionally per date and averages factor values by symbol.

## Backtesting Assumptions

- Prices use adjusted close for returns.
- Signals are ranked cross-sectionally on rebalance dates.
- `long_only` selects the top `N` symbols and equal weights them.
- `long_short` selects top `N` and bottom `N`, allocating 50% gross long and 50% gross short.
- Rebalance frequency can be daily, weekly, or monthly.
- Positions are carried forward between rebalance dates.
- Starting capital is converted into a NAV series through compounded net returns.

## Transaction Costs

Transaction costs are modeled as a fixed basis-point cost multiplied by one-way turnover:

```text
cost_return = turnover * transaction_cost_bps / 10000
net_return = gross_return - cost_return
```

This is deliberately transparent. It does not model liquidity, nonlinear market impact, intraday spread variation, short borrow, or tax effects.

## Bias / Leakage Prevention

Rolling calculations are grouped by symbol and use pandas rolling windows that only include current and prior rows. The backtest then shifts weights by one trading date before applying close-to-close returns.

Rules enforced in code and tests:

- A signal computed with data through `T` can trade no earlier than `T+1`.
- Same-day signal/return usage is rejected.
- Any ML-style train/test split must be chronological, with all train dates before test dates.

## Metric Definitions

- Total return: final NAV divided by starting capital minus one.
- CAGR: annualized return using 252 trading days.
- Annualized volatility: daily net-return standard deviation times square root of 252.
- Sharpe ratio: annualized average return divided by annualized volatility.
- Sortino ratio: annualized average return divided by annualized downside volatility.
- Maximum drawdown: minimum percentage drop from running NAV peak.
- Calmar ratio: CAGR divided by absolute maximum drawdown.
- Win rate: percentage of positive net-return days.
- Turnover: sum of absolute daily weight changes.
- Total transaction costs: sum of daily cost return drag.

## Limitations

- Synthetic data is useful for repeatable testing but cannot validate market edge.
- Close-to-close accounting is simpler than production execution simulation.
- Calendar logic uses pandas business dates and available data dates.
- No optimizer, risk model, borrow-cost model, or execution venue simulation is included.
- API research runs are synchronous for clarity and reliability.
