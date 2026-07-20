#!/usr/bin/env python3
"""Clean-room finite bridge for the Figure-3 ATC scaling claim.

It intentionally imports no upstream module.  The eventual full-scale claim is
anchored by the literal 5,000-rep source job; this program independently checks
the same indexed algorithms and source-model construction on fresh Monte Carlo
draws, with a separate source-equivalence unit test for fixed sequences.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np


HORIZONS = (600, 1200, 2400, 4800, 7000, 9000)


def md_mean(horizon: int) -> np.ndarray:
    breaks = [0, int(.20 * horizon), int(.40 * horizon), int(.40 * horizon) + 10,
              int(.75 * horizon), int(.90 * horizon), horizon]
    means = (0.0, 2.0, .5, 2.5, -1.5, 1.5)
    result = np.empty(horizon, dtype=float)
    for left, right, value in zip(breaks, breaks[1:], means):
        result[left:right] = value
    return result


def alpha_at_restart(restart: int, alpha: float = .05) -> float:
    return 6.0 * alpha / (math.pi**2 * (restart + 1) ** 2)


def threshold(span: int, alpha_r: float, sigma: float = 1.0) -> float:
    return sigma * math.sqrt(
        6.0 * math.log(span) + 2.0 * math.log(1.0 / alpha_r) + 2.0 * math.log(math.pi**2 / 3.0)
    )


def candidates(restart: int, time: int, variant: str) -> np.ndarray:
    if variant == "exact":
        return np.arange(restart + 1, time, dtype=np.int64)
    if variant != "geom_ends":
        raise ValueError(f"unknown variant: {variant}")
    span = time - restart
    if span <= 1:
        return np.empty(0, dtype=np.int64)
    values = {restart + span // 2}
    distance = 1
    while distance < span:
        values.add(restart + distance)
        values.add(time - distance)
        distance = max(distance + 1, math.ceil(2.0 * distance))
    return np.asarray(sorted(value for value in values if restart < value < time), dtype=np.int64)


def run_atc(observations: np.ndarray, variant: str) -> tuple[np.ndarray, list[int]]:
    prefix = np.r_[0.0, np.cumsum(observations)]
    estimates = np.empty(len(observations), dtype=float)
    alarms: list[int] = []
    restart = 0
    alpha_r = alpha_at_restart(restart)
    for time in range(1, len(observations) + 1):
        estimates[time - 1] = (prefix[time] - prefix[restart]) / (time - restart)
        if time < restart + 2:
            continue
        split = candidates(restart, time, variant)
        left = split - restart
        right = time - split
        statistic = np.sqrt(left * right / (time - restart)) * np.abs(
            (prefix[split] - prefix[restart]) / left - (prefix[time] - prefix[split]) / right
        )
        if float(statistic.max()) >= threshold(time - restart, alpha_r):
            alarms.append(time)
            estimates[time - 1] = observations[time - 1]
            restart = time
            alpha_r = alpha_at_restart(restart)
    return estimates, alarms


def summary(*, n_mc: int, seed: int, horizons: tuple[int, ...] = HORIZONS) -> dict[str, object]:
    if n_mc < 2:
        raise ValueError("n_mc must be at least two for a standard error")
    rows: list[dict[str, object]] = []
    for horizon in horizons:
        mean = md_mean(horizon)
        rep_seeds = np.random.default_rng(seed + 17 * horizon).integers(0, 2**32 - 1, size=n_mc, dtype=np.uint32)
        values = {variant: np.empty(n_mc, dtype=float) for variant in ("exact", "geom_ends")}
        for index, rep_seed in enumerate(rep_seeds):
            observation = mean + np.random.default_rng(int(rep_seed)).standard_normal(horizon)
            for variant in values:
                estimate, _ = run_atc(observation, variant)
                values[variant][index] = float(np.square(estimate - mean).sum())
        for variant, regret in values.items():
            rows.append({
                "variant": variant,
                "T": horizon,
                "n_mc": n_mc,
                "mean_regret": float(regret.mean()),
                "se": float(regret.std(ddof=1) / math.sqrt(n_mc)),
            })
    fits = {}
    for variant in ("exact", "geom_ends"):
        sub = sorted((row for row in rows if row["variant"] == variant), key=lambda row: int(row["T"]))
        x = np.log([int(row["T"]) for row in sub])
        y = np.asarray([float(row["mean_regret"]) for row in sub])
        slope, intercept = np.polyfit(x, y, 1)
        residual = float(np.square(y - (slope * x + intercept)).sum())
        total = float(np.square(y - y.mean()).sum())
        r2 = 1.0 if total == 0 else 1.0 - residual / total
        fits[variant] = {"slope": float(slope), "intercept": float(intercept), "r2": r2}
        if slope <= 0 or r2 < .90:
            raise AssertionError(f"independent log-horizon fit failed for {variant}: slope={slope}, r2={r2}")
    return {"scope": "independent finite bridge; not a replacement for the literal 5,000-MC source run", "n_mc": n_mc, "seed": seed, "rows": rows, "fits": fits}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--n-mc", type=int, default=24)
    parser.add_argument("--seed", type=int, default=9_171)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = summary(n_mc=args.n_mc, seed=args.seed)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    print(json.dumps(output, sort_keys=True))


if __name__ == "__main__":
    main()
