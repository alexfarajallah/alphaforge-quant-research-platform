import pytest
from pydantic import ValidationError

from alphaforge.research.pipeline import ResearchPipeline
from alphaforge.research.schemas import ResearchConfig


def test_research_pipeline_runs(small_research_config: ResearchConfig) -> None:
    db_path = small_research_config.output.directory.parent / "research.db"
    db_url = f"sqlite:///{db_path.as_posix()}"
    result = ResearchPipeline(database_url=db_url).run(small_research_config)

    assert result.run_id
    assert result.metrics["final_nav"] > 0
    assert not result.daily_returns.empty


def test_config_validation_rejects_bad_strategy() -> None:
    with pytest.raises(ValidationError):
        ResearchConfig.model_validate(
            {
                "universe": ["AAPL", "MSFT"],
                "start_date": "2021-01-01",
                "end_date": "2021-06-30",
                "factors": ["momentum_20"],
                "strategy": {"type": "bad_strategy"},
            }
        )
