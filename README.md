# AlphaForge - Quant Research & Backtesting Platform

AlphaForge is a portfolio research-platform project designed to demonstrate Python software engineering, financial data processing, backtesting correctness, API design, testing, and platform reliability.

It is not a stock-price prediction toy, not a live trading bot, and not a claim of profitability. The project focuses on the infrastructure a researcher would need to run repeatable factor experiments on historical market data with transaction costs, bias checks, metrics, artifacts, and an API service layer.

## Why This Project Matters

Research and trading platform teams care about reliable data workflows, correct simulation timing, clear abstractions, observability, and developer productivity. AlphaForge packages those concerns into a compact but complete Python system: deterministic sample data, modular factors, a causal backtest engine, artifact generation, tests, benchmarking, Docker, and CI.

## What This Demonstrates for Research / Trading Platform Roles

- reliable Python components for financial research workflows
- repeatable market-data pipelines
- modular factor computation
- causal backtesting logic
- transaction-cost-aware portfolio simulation
- risk/performance analytics
- API service layer for research workflows
- testing for correctness and leakage prevention
- Docker, CI, benchmarking, and developer productivity

## Architecture Overview

```mermaid
flowchart LR
    A["Synthetic or CSV OHLCV Data"] --> B["Validation and Cleaning"]
    B --> C["SQLAlchemy Repository"]
    C --> D["Factor Registry"]
    D --> E["Causal Backtest Engine"]
    E --> F["Metrics and Risk"]
    F --> G["Research Artifacts"]
    G --> H["FastAPI Service"]
```

Core modules:

- `alphaforge.data`: load, validate, clean, generate, persist, and reload OHLCV data.
- `alphaforge.factors`: reusable factor interface and registry.
- `alphaforge.backtest`: portfolio construction, transaction costs, metrics, risk, and bias checks.
- `alphaforge.research`: config-driven pipeline runner and artifact management.
- `alphaforge.api`: FastAPI endpoints for health, factors, research runs, returns, weights, and quick backtests.
- `alphaforge.db`: SQLAlchemy models for market prices, research runs, metrics, and artifacts.

## Tech Stack

Python 3.12, pandas, NumPy, SQLAlchemy, PostgreSQL, FastAPI, Pydantic, Docker, Docker Compose, pytest, ruff, mypy, and GitHub Actions.

Local runs default to SQLite under `artifacts/` so the project works offline. Docker Compose runs the API against PostgreSQL.

## Features

- Deterministic synthetic OHLCV data for AAPL, MSFT, AMZN, GOOGL, META, NVDA, JPM, XOM, UNH, and SPY.
- CSV loading and conservative market-data validation.
- Duplicate symbol/date detection, positive price checks, missing-value handling, and deterministic sorting.
- SQLAlchemy persistence for market prices and research metadata.
- Factor registry with momentum, mean reversion, volatility, volume surprise, and moving-average trend signals.
- Long-only top-N and long-short top/bottom-N portfolio simulation.
- Daily, weekly, and monthly rebalance schedules.
- Transaction-cost-aware gross/net return accounting.
- Metrics including total return, CAGR, annualized volatility, Sharpe, Sortino, max drawdown, Calmar, win rate, turnover, costs, and final NAV.
- Unique artifact folders with config, metadata, metrics, returns, weights, and factor summaries.
- FastAPI research service with Swagger at `/docs`.
- Tests for data validation, factor computation, backtesting, transaction costs, bias prevention, metrics, artifacts, API health, and pipeline behavior.

## Bias / Leakage Prevention

AlphaForge treats factor values as known only after the close on date `T`. The backtest engine shifts target weights by one trading date before applying close-to-close returns, so signals from `T` can affect returns no earlier than `T+1`.

Explicit checks reject:

- non-lagged positions that use same-day signals and returns
- same-day close-to-close signal/return alignment
- non-chronological train/test splits

## Local Setup

```bash
python -m pip install -e ".[dev]"
python -m alphaforge.research.runner --config configs/sample_research.yml
python scripts/run_research_demo.py
```

## Docker Setup

```bash
docker compose up --build
```

API:

- <http://localhost:8000>
- Swagger: <http://localhost:8000/docs>

## API Endpoints

- `GET /health`
- `GET /ready`
- `GET /metrics`
- `GET /factors`
- `GET /data/sample`
- `POST /research/runs`
- `GET /research/runs/{run_id}`
- `GET /research/runs/{run_id}/returns`
- `GET /research/runs/{run_id}/weights`
- `POST /backtest`

## Frontend Dashboard

The React/TypeScript dashboard allows users to configure research runs, launch backtests, inspect metrics, visualize equity/drawdown curves, review portfolio weights, and access generated artifacts from the FastAPI backend.

Local frontend setup:

```bash
cd frontend
npm install
npm run dev
```

Set the backend URL with:

```bash
VITE_API_BASE_URL=http://localhost:8000
```

Docker Compose starts the frontend at `http://localhost:3000` alongside the API and PostgreSQL.

## Tests, Linting, and Benchmark

```bash
make test
make lint
make typecheck
make benchmark
```

On Windows shells without `make`, use the direct equivalents:

```bash
python -m pytest
python -m ruff check .
python -m mypy alphaforge
python scripts/benchmark_pipeline.py
```

Benchmark output includes symbol count, row count, factor computation time, backtest time, total runtime, memory estimate, and artifact path.

## Artifact Generation

Each run creates a folder like:

```text
artifacts/runs/2026-07-06_153000_momentum_20_a1b2c3d4e5f6/
  config.yml
  metrics.json
  daily_returns.csv
  portfolio_weights.csv
  factor_summary.csv
  run_metadata.json
```

Artifacts are ignored by git to avoid committing generated data.

## Limitations

- Synthetic data is for software verification and demos only.
- The backtest is close-to-close and simplified; it does not model intraday execution, borrow costs, slippage curves, market impact, corporate-action edge cases, or exchange calendars.
- Research runs are synchronous in the API for reliability and simplicity.
- Local default persistence uses SQLite; Docker Compose demonstrates PostgreSQL operation.
- No live trading integration is included.

## Future Improvements

- Background job queue with durable job status.
- Richer execution models and slippage assumptions.
- Calendar-aware rebalance logic.
- Larger columnar data backend for high-volume research.
- Authentication and multi-user run ownership.
- Dashboard for run comparison and factor diagnostics.
