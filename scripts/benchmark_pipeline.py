"""Benchmark the sample AlphaForge research pipeline."""

from pathlib import Path
from time import perf_counter

import yaml

from alphaforge.backtest.engine import BacktestConfig, BacktestEngine
from alphaforge.data.loaders import load_sample_data
from alphaforge.factors.registry import default_registry
from alphaforge.research.pipeline import ResearchPipeline
from alphaforge.research.schemas import ResearchConfig


def main() -> None:
    config_path = Path("configs/sample_research.yml")
    with config_path.open("r", encoding="utf-8") as handle:
        config = ResearchConfig.model_validate(yaml.safe_load(handle))

    total_start = perf_counter()
    data = load_sample_data(config.start_date, config.end_date, config.universe, seed=config.seed)
    registry = default_registry()

    factor_start = perf_counter()
    factors = []
    for factor_name in config.factors:
        factors.append(registry.get(factor_name).compute(data))
    factor_frame = __import__("pandas").concat(factors, ignore_index=True)
    factor_seconds = perf_counter() - factor_start

    backtest_start = perf_counter()
    backtest = BacktestEngine().run(
        prices=data,
        signals=factor_frame,
        config=BacktestConfig(
            strategy_type=config.strategy.type,
            top_n=config.strategy.top_n,
            rebalance=config.strategy.rebalance,
            transaction_cost_bps=config.strategy.transaction_cost_bps,
            starting_capital=config.strategy.starting_capital,
        ),
    )
    backtest_seconds = perf_counter() - backtest_start

    pipeline_result = ResearchPipeline().run(config)
    total_seconds = perf_counter() - total_start
    memory_mb = (
        data.memory_usage(deep=True).sum()
        + factor_frame.memory_usage(deep=True).sum()
        + backtest.daily_returns.memory_usage(deep=True).sum()
        + backtest.portfolio_weights.memory_usage(deep=True).sum()
    ) / 1_000_000

    print(f"symbols: {data['symbol'].nunique()}")
    print(f"rows: {len(data)}")
    print(f"factor_computation_seconds: {factor_seconds:.6f}")
    print(f"backtest_seconds: {backtest_seconds:.6f}")
    print(f"total_runtime_seconds: {total_seconds:.6f}")
    print(f"memory_estimate_mb: {memory_mb:.3f}")
    print(f"output_artifact_path: {pipeline_result.artifact_path}")


if __name__ == "__main__":
    main()
