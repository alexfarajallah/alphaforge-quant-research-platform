"""Quick backtest route."""

from typing import Annotated

from fastapi import APIRouter, Depends

from alphaforge.api.dependencies import pipeline_dependency
from alphaforge.research.pipeline import ResearchPipeline
from alphaforge.research.schemas import BacktestRequest, ResearchRunResponse

router = APIRouter(tags=["backtest"])


@router.post("/backtest", response_model=ResearchRunResponse)
def run_backtest(
    request: BacktestRequest,
    pipeline: Annotated[ResearchPipeline, Depends(pipeline_dependency)],
) -> ResearchRunResponse:
    """Run a quick backtest using the same pipeline as research runs."""

    result = pipeline.run(request)
    return ResearchRunResponse(
        run_id=result.run_id,
        artifact_path=str(result.artifact_path),
        metrics=result.metrics,
    )
