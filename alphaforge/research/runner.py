"""CLI entrypoint for research runs."""

import argparse
import json
from pathlib import Path

import yaml

from alphaforge.config.settings import get_settings
from alphaforge.research.pipeline import ResearchPipeline
from alphaforge.research.schemas import ResearchConfig
from alphaforge.utils.logging import configure_logging


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run an AlphaForge research pipeline.")
    parser.add_argument("--config", required=True, type=Path, help="Path to research YAML config")
    parser.add_argument("--database-url", default=None, help="Override SQLAlchemy database URL")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    settings = get_settings()
    configure_logging(settings.log_level)
    with args.config.open("r", encoding="utf-8") as handle:
        raw_config = yaml.safe_load(handle)
    config = ResearchConfig.model_validate(raw_config)
    pipeline = ResearchPipeline(database_url=args.database_url)
    result = pipeline.run(config)
    print(
        json.dumps(
            {
                "run_id": result.run_id,
                "artifact_path": str(result.artifact_path),
                "metrics": result.metrics,
            },
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
