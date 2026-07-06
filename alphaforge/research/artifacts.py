"""Research artifact management."""

import json
import platform
import subprocess
import uuid
from pathlib import Path
from typing import Any, cast

import pandas as pd
import yaml

from alphaforge.utils.errors import ArtifactNotFoundError
from alphaforge.utils.time import utc_now


def create_run_id() -> str:
    """Create a unique run identifier."""

    return uuid.uuid4().hex[:12]


def create_run_folder(base_directory: Path, primary_factor: str, run_id: str) -> Path:
    """Create a timestamped run folder."""

    timestamp = utc_now().strftime("%Y-%m-%d_%H%M%S")
    safe_factor = primary_factor.replace("/", "_")
    run_folder = base_directory / f"{timestamp}_{safe_factor}_{run_id}"
    run_folder.mkdir(parents=True, exist_ok=False)
    return run_folder


def build_run_metadata(
    run_id: str,
    config: dict[str, Any],
    execution_time_seconds: float,
) -> dict[str, Any]:
    """Build metadata saved with every run."""

    return {
        "run_id": run_id,
        "created_at": utc_now().isoformat(),
        "python_version": platform.python_version(),
        "universe_size": len(config["universe"]),
        "date_range": {
            "start_date": config["start_date"],
            "end_date": config["end_date"],
        },
        "factor_names": config["factors"],
        "strategy_type": config["strategy"]["type"],
        "git_commit_hash": _git_commit_hash(),
        "execution_time_seconds": round(execution_time_seconds, 6),
    }


def save_run_artifacts(
    run_folder: Path,
    config: dict[str, Any],
    metrics: dict[str, float],
    daily_returns: pd.DataFrame,
    portfolio_weights: pd.DataFrame,
    factor_summary: pd.DataFrame,
    metadata: dict[str, Any],
) -> dict[str, Path]:
    """Write all research artifacts to a run folder."""

    paths = {
        "config": run_folder / "config.yml",
        "metrics": run_folder / "metrics.json",
        "daily_returns": run_folder / "daily_returns.csv",
        "portfolio_weights": run_folder / "portfolio_weights.csv",
        "factor_summary": run_folder / "factor_summary.csv",
        "run_metadata": run_folder / "run_metadata.json",
    }
    with paths["config"].open("w", encoding="utf-8") as handle:
        yaml.safe_dump(_json_safe(config), handle, sort_keys=False)
    with paths["metrics"].open("w", encoding="utf-8") as handle:
        json.dump(metrics, handle, indent=2, sort_keys=True)
    daily_returns.to_csv(paths["daily_returns"], index=False)
    portfolio_weights.to_csv(paths["portfolio_weights"], index=False)
    factor_summary.to_csv(paths["factor_summary"], index=False)
    with paths["run_metadata"].open("w", encoding="utf-8") as handle:
        json.dump(metadata, handle, indent=2, sort_keys=True)
    return paths


def load_run_metadata(run_folder: Path) -> dict[str, Any]:
    """Load run metadata."""

    path = run_folder / "run_metadata.json"
    if not path.exists():
        raise ArtifactNotFoundError(f"No run metadata found at {path}")
    return cast(dict[str, Any], json.loads(path.read_text(encoding="utf-8")))


def load_run_metrics(run_folder: Path) -> dict[str, float]:
    """Load run metrics."""

    path = run_folder / "metrics.json"
    if not path.exists():
        raise ArtifactNotFoundError(f"No metrics found at {path}")
    return cast(dict[str, float], json.loads(path.read_text(encoding="utf-8")))


def load_run_config(run_folder: Path) -> dict[str, Any]:
    """Load the saved research config."""

    path = run_folder / "config.yml"
    if not path.exists():
        raise ArtifactNotFoundError(f"No config found at {path}")
    return cast(dict[str, Any], yaml.safe_load(path.read_text(encoding="utf-8")))


def list_run_artifacts(run_folder: Path) -> list[dict[str, str]]:
    """Return artifact names and filesystem paths for a run."""

    artifact_names = [
        "metrics.json",
        "daily_returns.csv",
        "portfolio_weights.csv",
        "factor_summary.csv",
        "run_metadata.json",
        "config.yml",
    ]
    return [
        {"name": name, "path": str(run_folder / name)}
        for name in artifact_names
        if (run_folder / name).exists()
    ]


def find_run_folder(base_directory: Path, run_id: str) -> Path:
    """Find a run folder by run id."""

    if not base_directory.exists():
        raise ArtifactNotFoundError(f"Artifact directory does not exist: {base_directory}")
    matches = sorted(base_directory.glob(f"*_{run_id}"))
    if not matches:
        raise ArtifactNotFoundError(f"Run '{run_id}' not found under {base_directory}")
    return matches[-1]


def _git_commit_hash() -> str:
    try:
        completed = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        )
        return completed.stdout.strip()
    except Exception:
        return "unavailable"


def _json_safe(value: Any) -> Any:
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, dict):
        return {key: _json_safe(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_json_safe(item) for item in value]
    return value
