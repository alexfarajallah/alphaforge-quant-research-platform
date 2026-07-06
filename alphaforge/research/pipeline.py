"""End-to-end research pipeline."""

from dataclasses import dataclass
from pathlib import Path
from time import perf_counter
from typing import Any, cast

import pandas as pd
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from alphaforge.backtest.engine import BacktestConfig, BacktestEngine
from alphaforge.data.cleaning import clean_market_data, filter_market_data
from alphaforge.data.loaders import load_csv, load_sample_data
from alphaforge.data.repository import MarketDataRepository
from alphaforge.db.database import create_db_engine, create_session_factory, init_db
from alphaforge.db.models import ResearchArtifact, ResearchMetric, ResearchRun
from alphaforge.factors.registry import FactorRegistry, default_registry
from alphaforge.research.artifacts import (
    build_run_metadata,
    create_run_folder,
    create_run_id,
    save_run_artifacts,
)
from alphaforge.research.schemas import ResearchConfig
from alphaforge.utils.time import utc_now


@dataclass
class PipelineResult:
    """Result of a completed research pipeline run."""

    run_id: str
    artifact_path: Path
    metrics: dict[str, float]
    daily_returns: pd.DataFrame
    portfolio_weights: pd.DataFrame
    factor_summary: pd.DataFrame


class ResearchPipeline:
    """Orchestrates data loading, factor computation, backtesting, and artifacts."""

    def __init__(
        self,
        database_url: str | None = None,
        engine: Engine | None = None,
        registry: FactorRegistry | None = None,
    ) -> None:
        self.engine = engine or create_db_engine(database_url)
        init_db(self.engine)
        self.session_factory = create_session_factory(self.engine)
        self.market_data_repository = MarketDataRepository(self.engine)
        self.registry = registry or default_registry()
        self.backtest_engine = BacktestEngine()

    def run(self, config: ResearchConfig) -> PipelineResult:
        """Execute a full research run from config."""

        start = perf_counter()
        config_dict = config.model_dump(mode="json")
        run_id = create_run_id()
        run_folder = create_run_folder(config.output.directory, config.factors[0], run_id)

        prices = self._load_prices(config)
        self.market_data_repository.save_prices(prices)
        prices = self.market_data_repository.load_prices(
            symbols=config.universe,
            start_date=config.start_date,
            end_date=config.end_date,
        )
        factors = self._compute_factors(prices, config.factors)
        factor_summary = self._factor_summary(factors)
        backtest_result = self.backtest_engine.run(
            prices=prices,
            signals=factors,
            config=BacktestConfig(
                strategy_type=config.strategy.type,
                top_n=config.strategy.top_n,
                rebalance=config.strategy.rebalance,
                transaction_cost_bps=config.strategy.transaction_cost_bps,
                starting_capital=config.strategy.starting_capital,
            ),
        )

        execution_time = perf_counter() - start
        metadata = build_run_metadata(run_id, config_dict, execution_time)
        paths = save_run_artifacts(
            run_folder=run_folder,
            config=config_dict,
            metrics=backtest_result.metrics,
            daily_returns=backtest_result.daily_returns,
            portfolio_weights=backtest_result.portfolio_weights,
            factor_summary=factor_summary,
            metadata=metadata,
        )
        self._persist_run(metadata, backtest_result.metrics, paths)

        return PipelineResult(
            run_id=run_id,
            artifact_path=run_folder,
            metrics=backtest_result.metrics,
            daily_returns=backtest_result.daily_returns,
            portfolio_weights=backtest_result.portfolio_weights,
            factor_summary=factor_summary,
        )

    def _load_prices(self, config: ResearchConfig) -> pd.DataFrame:
        if config.data_path:
            raw_prices = load_csv(config.data_path)
        else:
            raw_prices = load_sample_data(
                start_date=config.start_date,
                end_date=config.end_date,
                symbols=config.universe,
                seed=config.seed,
            )
        filtered = filter_market_data(
            clean_market_data(raw_prices),
            universe=config.universe,
            start_date=config.start_date,
            end_date=config.end_date,
        )
        return filtered

    def _compute_factors(self, prices: pd.DataFrame, factor_names: list[str]) -> pd.DataFrame:
        frames = [self.registry.get(name).compute(prices) for name in factor_names]
        return pd.concat(frames, ignore_index=True).sort_values(["date", "factor_name", "symbol"])

    def _factor_summary(self, factors: pd.DataFrame) -> pd.DataFrame:
        summary = (
            factors.groupby("factor_name")["factor_value"]
            .agg(["count", "mean", "std", "min", "max"])
            .reset_index()
        )
        return summary

    def _persist_run(
        self,
        metadata: dict[str, object],
        metrics: dict[str, float],
        artifact_paths: dict[str, Path],
    ) -> None:
        with self.session_factory() as session:
            factor_names = cast(list[Any], metadata["factor_names"])
            run = ResearchRun(
                run_id=str(metadata["run_id"]),
                created_at=utc_now(),
                strategy_type=str(metadata["strategy_type"]),
                factor_names=",".join(str(item) for item in factor_names),
                artifact_path=str(artifact_paths["run_metadata"].parent),
            )
            session.add(run)
            for name, value in metrics.items():
                session.add(
                    ResearchMetric(
                        run_id=str(metadata["run_id"]),
                        metric_name=name,
                        metric_value=float(value),
                    )
                )
            for artifact_type, path in artifact_paths.items():
                session.add(
                    ResearchArtifact(
                        run_id=str(metadata["run_id"]),
                        artifact_type=artifact_type,
                        path=str(path),
                    )
                )
            self._commit_or_rollback(session)

    def _commit_or_rollback(self, session: Session) -> None:
        try:
            session.commit()
        except Exception:
            session.rollback()
            raise
