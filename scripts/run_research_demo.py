"""Run a full AlphaForge research demo on synthetic data."""

from pathlib import Path

import yaml

from alphaforge.research.pipeline import ResearchPipeline
from alphaforge.research.schemas import ResearchConfig


def main() -> None:
    config_path = Path("configs/sample_research.yml")
    with config_path.open("r", encoding="utf-8") as handle:
        config = ResearchConfig.model_validate(yaml.safe_load(handle))
    result = ResearchPipeline().run(config)
    print(f"run_id={result.run_id}")
    print(f"artifact_path={result.artifact_path}")
    print(f"final_nav={result.metrics['final_nav']:.2f}")
    print(f"sharpe_ratio={result.metrics['sharpe_ratio']:.4f}")
    print(f"maximum_drawdown={result.metrics['maximum_drawdown']:.4f}")


if __name__ == "__main__":
    main()
