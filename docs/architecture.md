# Architecture

AlphaForge is organized as a small research-platform stack. Each layer has one job: data quality, factor computation, portfolio simulation, artifact persistence, or service access.

## Module Overview

- `alphaforge.config`: Pydantic settings sourced from environment variables.
- `alphaforge.data`: CSV loading, deterministic sample data, validation, cleaning, filtering, and SQLAlchemy persistence.
- `alphaforge.factors`: factor base class, concrete factor implementations, and registry.
- `alphaforge.backtest`: portfolio construction, signal lagging, turnover, costs, metrics, and risk.
- `alphaforge.research`: config schemas, pipeline orchestration, CLI runner, and artifacts.
- `alphaforge.api`: FastAPI routes for platform health and research workflows.
- `alphaforge.db`: SQLAlchemy tables for market prices, research runs, metrics, and artifacts.

## Data Flow

```mermaid
flowchart TD
    A["CSV or Synthetic Sample Data"] --> B["Validate Required Columns"]
    B --> C["Clean and Sort by Symbol/Date"]
    C --> D["Save to SQL Database"]
    D --> E["Reload Cleaned Data"]
    E --> F["Compute Registered Factors"]
    F --> G["Rank Assets on Rebalance Dates"]
    G --> H["Shift Weights by One Trading Date"]
    H --> I["Apply Returns and Transaction Costs"]
    I --> J["Calculate Risk/Performance Metrics"]
    J --> K["Write Research Artifacts"]
    K --> L["Expose Through FastAPI"]
```

## API Flow

```mermaid
sequenceDiagram
    participant User
    participant API
    participant Pipeline
    participant DB
    participant Artifacts

    User->>API: POST /research/runs
    API->>Pipeline: Validate ResearchConfig
    Pipeline->>DB: Save and reload cleaned prices
    Pipeline->>Pipeline: Compute factors
    Pipeline->>Pipeline: Run causal backtest
    Pipeline->>Artifacts: Write metrics/returns/weights/metadata
    Pipeline->>DB: Persist run metadata
    API-->>User: run_id, artifact_path, metrics
```

## Database Tables

- `market_prices`: cleaned OHLCV data with a unique `(symbol, date)` constraint and index.
- `research_runs`: run identity, creation time, strategy type, factor names, and artifact path.
- `research_metrics`: scalar metrics by run.
- `research_artifacts`: generated file paths by run.

## Timing Model

Factors are computed using data available through date `T`. The backtest creates target weights on signal date `T`, then shifts them by one trading date. Close-to-close return on date `T+1` is the earliest return that can use the signal from `T`.

## Testing Strategy

Tests are fast and deterministic. They cover:

- data validation failures
- sample-data generation
- factor output shape and registry discovery
- backtest output generation
- transaction-cost accounting
- maximum drawdown and Sharpe metrics
- explicit look-ahead-bias checks
- pipeline artifact creation
- config validation
- API health/readiness/metrics endpoints

## Operational Notes

The local default database URL is SQLite for offline development. Docker Compose sets `ALPHAFORGE_DATABASE_URL` to PostgreSQL, starts Postgres with a health check, and exposes the API on port `8000`.
