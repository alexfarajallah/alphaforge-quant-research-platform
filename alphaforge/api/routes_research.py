"""Research run routes."""

from pathlib import Path
from typing import Annotated

import pandas as pd
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from alphaforge.api.dependencies import pipeline_dependency, session_dependency, settings_dependency
from alphaforge.backtest.risk import drawdown_series
from alphaforge.config.settings import Settings
from alphaforge.db.models import ResearchRun
from alphaforge.research.artifacts import (
    find_run_folder,
    list_run_artifacts,
    load_run_config,
    load_run_metadata,
    load_run_metrics,
)
from alphaforge.research.pipeline import ResearchPipeline
from alphaforge.research.schemas import ResearchConfig, ResearchRunResponse
from alphaforge.utils.errors import ArtifactNotFoundError

router = APIRouter(prefix="/research", tags=["research"])


@router.post("/runs", response_model=ResearchRunResponse)
def start_research_run(
    config: ResearchConfig,
    pipeline: Annotated[ResearchPipeline, Depends(pipeline_dependency)],
) -> ResearchRunResponse:
    """Run a research pipeline synchronously."""

    result = pipeline.run(config)
    return ResearchRunResponse(
        run_id=result.run_id,
        artifact_path=str(result.artifact_path),
        metrics=result.metrics,
    )


@router.get("/runs")
def list_research_runs(
    session: Annotated[Session, Depends(session_dependency)],
) -> dict[str, object]:
    """Return recent research runs for dashboard history."""

    statement = select(ResearchRun).order_by(ResearchRun.created_at.desc()).limit(100)
    runs = session.execute(statement).scalars().all()
    records: list[dict[str, object]] = []

    for run in runs:
        run_folder = Path(run.artifact_path)
        metadata: dict[str, object] = {}
        metrics: dict[str, float] = {}
        try:
            metadata = load_run_metadata(run_folder)
            metrics = load_run_metrics(run_folder)
        except ArtifactNotFoundError:
            pass

        records.append(
            {
                "run_id": run.run_id,
                "created_at": run.created_at.isoformat(),
                "strategy_type": run.strategy_type,
                "factor_names": run.factor_names.split(",") if run.factor_names else [],
                "universe_size": metadata.get("universe_size"),
                "status": "succeeded",
                "artifact_path": run.artifact_path,
                "metrics": metrics,
            }
        )

    return {"runs": records}


@router.get("/runs/{run_id}")
def get_research_run(
    run_id: str,
    settings: Annotated[Settings, Depends(settings_dependency)],
    session: Annotated[Session, Depends(session_dependency)],
) -> dict[str, object]:
    """Return run metadata and metrics."""

    run_folder = _find_run_folder(run_id, settings.artifact_directory, session)
    return {
        "metadata": load_run_metadata(run_folder),
        "config": load_run_config(run_folder),
        "metrics": load_run_metrics(run_folder),
    }


@router.get("/runs/{run_id}/artifacts")
def get_research_artifacts(
    run_id: str,
    settings: Annotated[Settings, Depends(settings_dependency)],
    session: Annotated[Session, Depends(session_dependency)],
) -> dict[str, object]:
    """Return artifact paths for a research run."""

    run_folder = _find_run_folder(run_id, settings.artifact_directory, session)
    return {"run_id": run_id, "artifacts": list_run_artifacts(run_folder)}


@router.get("/runs/{run_id}/returns")
def get_research_returns(
    run_id: str,
    settings: Annotated[Settings, Depends(settings_dependency)],
    session: Annotated[Session, Depends(session_dependency)],
) -> dict[str, object]:
    """Return daily returns for a research run."""

    run_folder = _find_run_folder(run_id, settings.artifact_directory, session)
    path = run_folder / "daily_returns.csv"
    if not path.exists():
        raise ArtifactNotFoundError(f"Daily returns not found for run {run_id}")
    frame = pd.read_csv(path)
    if "nav" in frame.columns and "drawdown" not in frame.columns:
        frame["drawdown"] = drawdown_series(frame["nav"])
    return {"run_id": run_id, "returns": frame.to_dict("records")}


@router.get("/runs/{run_id}/weights")
def get_research_weights(
    run_id: str,
    settings: Annotated[Settings, Depends(settings_dependency)],
    session: Annotated[Session, Depends(session_dependency)],
    latest: Annotated[bool, Query(description="Return only latest weights")] = False,
) -> dict[str, object]:
    """Return portfolio weights for a research run."""

    run_folder = _find_run_folder(run_id, settings.artifact_directory, session)
    path = run_folder / "portfolio_weights.csv"
    if not path.exists():
        raise ArtifactNotFoundError(f"Portfolio weights not found for run {run_id}")
    frame = pd.read_csv(path)
    if latest and not frame.empty:
        frame = frame[frame["date"] == frame["date"].max()]
    return {"run_id": run_id, "weights": frame.to_dict("records")}


def _find_run_folder(run_id: str, default_directory: Path, session: Session) -> Path:
    statement = select(ResearchRun).where(ResearchRun.run_id == run_id)
    run = session.execute(statement).scalar_one_or_none()
    if run:
        return Path(run.artifact_path)
    return find_run_folder(default_directory, run_id)
