from alphaforge.research.pipeline import ResearchPipeline
from alphaforge.research.schemas import ResearchConfig


def test_pipeline_runner_creates_artifacts(
    small_research_config: ResearchConfig,
) -> None:
    db_path = small_research_config.output.directory.parent / "pipeline.db"
    db_url = f"sqlite:///{db_path.as_posix()}"
    result = ResearchPipeline(database_url=db_url).run(small_research_config)

    assert result.artifact_path.exists()
    assert (result.artifact_path / "config.yml").exists()
    assert (result.artifact_path / "metrics.json").exists()
    assert (result.artifact_path / "daily_returns.csv").exists()
    assert (result.artifact_path / "portfolio_weights.csv").exists()
    assert (result.artifact_path / "factor_summary.csv").exists()
    assert (result.artifact_path / "run_metadata.json").exists()
