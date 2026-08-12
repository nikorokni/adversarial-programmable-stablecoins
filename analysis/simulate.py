"""Reproducible network experiment for policy leakage through DeFi composition."""
from __future__ import annotations

import argparse
import csv
import random
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Scenario:
    venues: int
    composability: float
    detection: float
    bridge_access: float


def run(s: Scenario, trials: int, seed: int) -> tuple[float, float]:
    rng = random.Random(seed)
    escaped, hops = 0, 0
    for _ in range(trials):
        position_open = True
        for hop in range(1, s.venues + 1):
            if not position_open:
                break
            route = rng.random() < s.composability
            bridge = rng.random() < s.bridge_access
            caught = rng.random() < s.detection
            if route and bridge and not caught:
                escaped += 1
                hops += hop
                position_open = False
        if position_open:
            hops += s.venues
    return escaped / trials, hops / trials


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--trials", type=int, default=20_000)
    parser.add_argument("--seed", type=int, default=20260812)
    parser.add_argument("--output", type=Path, default=Path("results/simulation.csv"))
    args = parser.parse_args()
    scenarios = [
        Scenario(v, c, d, b)
        for v in (2, 5, 10, 20)
        for c in (0.2, 0.5, 0.8)
        for d in (0.1, 0.5, 0.9)
        for b in (0.2, 0.8)
    ]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["venues", "composability", "detection", "bridge_access", "escape_rate", "mean_hops"])
        for i, scenario in enumerate(scenarios):
            escape, mean_hops = run(scenario, args.trials, args.seed + i)
            writer.writerow([scenario.venues, scenario.composability, scenario.detection,
                             scenario.bridge_access, f"{escape:.6f}", f"{mean_hops:.4f}"])


if __name__ == "__main__":
    main()

