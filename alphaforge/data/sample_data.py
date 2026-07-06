"""Deterministic synthetic OHLCV data for offline demos and tests."""

from pathlib import Path

import numpy as np
import pandas as pd

DEFAULT_UNIVERSE = [
    "AAPL",
    "MSFT",
    "AMZN",
    "GOOGL",
    "META",
    "NVDA",
    "JPM",
    "XOM",
    "UNH",
    "SPY",
]


def generate_synthetic_ohlcv(
    symbols: list[str] | None = None,
    start_date: str = "2020-01-01",
    end_date: str = "2024-12-31",
    seed: int = 42,
) -> pd.DataFrame:
    """Generate realistic-enough deterministic OHLCV data.

    The data is synthetic and exists solely for platform testing. It intentionally
    contains no claim about future returns or tradable profitability.
    """

    universe = symbols or DEFAULT_UNIVERSE
    dates = pd.bdate_range(start=start_date, end=end_date)
    rng = np.random.default_rng(seed)
    rows: list[dict[str, object]] = []

    for idx, symbol in enumerate(universe):
        base_price = 75 + idx * 13 + rng.normal(0, 3)
        drift = 0.00015 + (idx % 4) * 0.00004
        volatility = 0.012 + (idx % 5) * 0.002
        overnight_volatility = volatility * 0.35
        volume_base = 4_000_000 + idx * 550_000

        close_prices = [max(base_price, 5.0)]
        for _ in range(1, len(dates)):
            seasonal = 0.0005 * np.sin(len(close_prices) / 35 + idx)
            daily_return = drift + seasonal + rng.normal(0, volatility)
            close_prices.append(max(close_prices[-1] * (1 + daily_return), 1.0))

        close_array = np.asarray(close_prices)
        adjustment = 1 - (idx % 3) * 0.0007
        adjusted_close = close_array * adjustment
        opens = close_array * (1 + rng.normal(0, overnight_volatility, len(dates)))
        intraday_spread = np.abs(rng.normal(0.008, 0.003, len(dates)))
        highs = np.maximum(opens, close_array) * (1 + intraday_spread)
        lows = np.minimum(opens, close_array) * (1 - intraday_spread)
        volumes = np.maximum(
            rng.normal(volume_base, volume_base * 0.18, len(dates)).astype(int),
            100_000,
        )

        for date, open_, high, low, close, adj_close, volume in zip(
            dates,
            opens,
            highs,
            lows,
            close_array,
            adjusted_close,
            volumes,
            strict=True,
        ):
            rows.append(
                {
                    "date": date.date().isoformat(),
                    "symbol": symbol,
                    "open": round(float(open_), 4),
                    "high": round(float(high), 4),
                    "low": round(float(low), 4),
                    "close": round(float(close), 4),
                    "adjusted_close": round(float(adj_close), 4),
                    "volume": int(volume),
                }
            )

    return pd.DataFrame(rows).sort_values(["symbol", "date"]).reset_index(drop=True)


def write_sample_csv(
    path: str | Path,
    symbols: list[str] | None = None,
    start_date: str = "2020-01-01",
    end_date: str = "2024-12-31",
    seed: int = 42,
) -> Path:
    """Generate and write sample data to CSV."""

    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    generate_synthetic_ohlcv(
        symbols=symbols,
        start_date=start_date,
        end_date=end_date,
        seed=seed,
    ).to_csv(output_path, index=False)
    return output_path
