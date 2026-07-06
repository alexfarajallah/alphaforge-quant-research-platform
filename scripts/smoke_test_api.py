"""Smoke-test a running AlphaForge API service."""

import argparse

import requests


def main() -> None:
    parser = argparse.ArgumentParser(description="Smoke-test AlphaForge API")
    parser.add_argument("--base-url", default="http://localhost:8000")
    args = parser.parse_args()
    base_url = args.base_url.rstrip("/")

    for endpoint in ["/health", "/factors", "/metrics"]:
        response = requests.get(f"{base_url}{endpoint}", timeout=10)
        response.raise_for_status()
        print(f"GET {endpoint}: {response.status_code}")

    payload = {
        "universe": ["AAPL", "MSFT", "AMZN", "GOOGL", "META"],
        "start_date": "2022-01-01",
        "end_date": "2022-06-30",
        "factors": ["momentum_20"],
        "strategy": {
            "type": "long_short",
            "top_n": 2,
            "rebalance": "weekly",
            "transaction_cost_bps": 5,
            "starting_capital": 100000,
        },
        "output": {"directory": "artifacts/runs"},
    }
    response = requests.post(f"{base_url}/research/runs", json=payload, timeout=60)
    response.raise_for_status()
    run_id = response.json()["run_id"]
    print(f"POST /research/runs: {response.status_code} run_id={run_id}")

    response = requests.get(f"{base_url}/research/runs/{run_id}", timeout=10)
    response.raise_for_status()
    print(f"GET /research/runs/{run_id}: {response.status_code}")


if __name__ == "__main__":
    main()
