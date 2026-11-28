"""CLI for LLM Cost Anomaly Circuit Guard."""
import argparse
import json
from .core import CostAnomalyCircuitGuard


def main():
    parser = argparse.ArgumentParser(description="Test EWMA spend-anomaly circuit guard")
    parser.add_argument("--spike", type=float, default=150.0)
    args = parser.parse_args()

    g = CostAnomalyCircuitGuard(hard_window_cap_cents=500.0)
    for i in range(6):
        g.record_spend(2.0 + (i % 2) * 0.2, now=10.0 + i)
    res = g.record_spend(args.spike, now=20.0)
    print(json.dumps(res.__dict__, indent=2))


if __name__ == "__main__":
    main()
