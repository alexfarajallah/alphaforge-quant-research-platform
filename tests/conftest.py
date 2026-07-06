from pathlib import Path
from uuid import uuid4

import pytest

from alphaforge.data.loaders import load_sample_data
from alphaforge.research.schemas import OutputConfig, ResearchConfig, StrategyConfig


def unique_test_dir(name: str) -> Path:
    path = Path("artifacts") / "test-runs" / f"{name}-{uuid4().hex[:12]}"
    path.mkdir(parents=True, exist_ok=False)
    return path


@pytest.fixture
def sample_prices():
    return load_sample_data(
        start_date="2021-01-01",
        end_date="2021-06-30",
        symbols=["AAPL", "MSFT", "AMZN", "GOOGL", "META"],
        seed=7,
    )


@pytest.fixture
def small_research_config() -> ResearchConfig:
    base_dir = unique_test_dir("research-config")
    return ResearchConfig(
        universe=["AAPL", "MSFT", "AMZN", "GOOGL", "META"],
        start_date="2021-01-01",
        end_date="2021-06-30",
        factors=["momentum_20"],
        strategy=StrategyConfig(
            type="long_short",
            top_n=2,
            rebalance="weekly",
            transaction_cost_bps=5,
            starting_capital=100_000,
        ),
        output=OutputConfig(directory=base_dir / "runs"),
    )
