"""Pydantic schemas for research configuration and API payloads."""

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from alphaforge.data.sample_data import DEFAULT_UNIVERSE


class StrategyConfig(BaseModel):
    """Portfolio strategy configuration."""

    type: Literal["long_only", "long_short"] = "long_short"
    top_n: int = Field(default=3, ge=1)
    rebalance: Literal["daily", "weekly", "monthly"] = "weekly"
    transaction_cost_bps: float = Field(default=5.0, ge=0)
    starting_capital: float = Field(default=100_000.0, gt=0)


class OutputConfig(BaseModel):
    """Artifact output configuration."""

    directory: Path = Path("artifacts/runs")


class ResearchConfig(BaseModel):
    """End-to-end research run configuration."""

    universe: list[str] = Field(default_factory=lambda: DEFAULT_UNIVERSE.copy())
    start_date: str = "2020-01-01"
    end_date: str = "2024-12-31"
    factors: list[str] = Field(default_factory=lambda: ["momentum_20"])
    strategy: StrategyConfig = Field(default_factory=StrategyConfig)
    output: OutputConfig = Field(default_factory=OutputConfig)
    data_path: Path | None = None
    seed: int = 42

    @field_validator("universe")
    @classmethod
    def validate_universe(cls, value: list[str]) -> list[str]:
        if not value:
            raise ValueError("universe must not be empty")
        return [symbol.upper() for symbol in value]

    @field_validator("factors")
    @classmethod
    def validate_factors(cls, value: list[str]) -> list[str]:
        if not value:
            raise ValueError("at least one factor is required")
        return value


class ResearchRunResponse(BaseModel):
    """API response for a completed research run."""

    run_id: str
    artifact_path: str
    metrics: dict[str, float]


class BacktestRequest(ResearchConfig):
    """API request for quick backtests."""


class HealthResponse(BaseModel):
    """Health response."""

    status: str = "ok"
