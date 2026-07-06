"""Generate AlphaForge sample market data."""

from pathlib import Path

from alphaforge.data.sample_data import write_sample_csv


def main() -> None:
    output = write_sample_csv(Path("sample_data/market_data.csv"))
    print(f"Wrote sample data to {output}")


if __name__ == "__main__":
    main()
