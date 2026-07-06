# Interview Notes

## Short Explanation

AlphaForge is a modular Python research-platform project. It lets a researcher generate or load historical OHLCV data, validate and persist it, compute alpha factors, run transaction-cost-aware backtests with causal timing, calculate risk/performance metrics, save artifacts, and access runs through a FastAPI service.

The focus is platform engineering: correctness, reproducibility, testing, API design, Docker, CI, and developer productivity.

## Design Tradeoffs

- I used pandas for clarity and broad familiarity. For larger data, I would add Polars or a columnar storage layer.
- Local development defaults to SQLite so the project runs offline, while Docker Compose uses PostgreSQL to demonstrate production-style persistence.
- API runs are synchronous to avoid adding unreliable queue complexity. A durable queue would be the next step.
- The backtest is rank-based and transparent rather than optimized or ML-heavy, because the project is about infrastructure correctness rather than claiming predictive power.
- Transaction costs are simple basis-point costs on turnover; this makes tests and interpretation straightforward.

## Correctness Points to Emphasize

- Factor values are computed using data through date `T`.
- Weights are shifted one trading date before returns are applied.
- The backtest stores `signal_date` beside each active weight and tests assert that `signal_date < return_date`.
- Transaction costs are subtracted from gross returns and tested so net returns are never above gross returns when costs are positive.
- Data validation rejects duplicate symbol/date keys, missing required columns, and non-positive prices.

## What I Would Improve in Production

- Add durable background jobs with Redis/RQ, Celery, or a database-backed job queue.
- Store artifacts in object storage and metadata in PostgreSQL.
- Add authentication, user/run ownership, and rate limits.
- Add a richer execution simulator with spreads, slippage, market impact, borrow costs, and calendar-aware scheduling.
- Add benchmark datasets, profiling, and larger-scale data partitioning.
- Add run comparison, factor diagnostics, and experiment lineage.

## Strong CV Bullets

- Built AlphaForge, a modular Python research platform for validated market-data pipelines, factor computation, transaction-cost-aware backtesting, and artifact generation.
- Implemented causal backtesting logic with explicit signal lagging and tests for look-ahead-bias prevention.
- Designed FastAPI endpoints for research runs, factor discovery, metrics, readiness checks, and artifact retrieval.
- Added SQLAlchemy persistence for market data and research metadata with PostgreSQL support through Docker Compose.
- Created deterministic tests, ruff linting, mypy configuration, GitHub Actions CI, benchmark scripts, and Dockerized local deployment.

## Honest Limitations

AlphaForge does not trade live, forecast prices, claim profitable strategies, or model full production execution complexity. It is a serious software-engineering portfolio project for financial research workflows.
