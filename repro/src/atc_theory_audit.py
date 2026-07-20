#!/usr/bin/env python3
"""Independent finite checks for the three theoretical ATC claims.

This file intentionally does not import the official implementation.  It checks
the source theorem's concrete finite ingredients, not a circular evaluation of
the theorem's displayed right-hand side.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
from pathlib import Path

import numpy as np


def alpha_at_restart(restart: int, alpha: float) -> float:
    return 6.0 * alpha / (math.pi**2 * (restart + 1) ** 2)


def threshold(span: int, alpha_r: float, sigma: float = 1.0) -> float:
    if span < 2:
        raise ValueError("span must be at least two")
    return sigma * math.sqrt(
        6.0 * math.log(span)
        + 2.0 * math.log(1.0 / alpha_r)
        + 2.0 * math.log(math.pi**2 / 3.0)
    )


def scan_statistic(prefix: np.ndarray, restart: int, time: int) -> float:
    """Exact CUSUM scan, independently indexed on x[0:time]."""
    candidates = np.arange(restart + 1, time, dtype=np.int64)
    left = candidates - restart
    right = time - candidates
    left_mean = (prefix[candidates] - prefix[restart]) / left
    right_mean = (prefix[time] - prefix[candidates]) / right
    values = np.sqrt(left * right / (time - restart)) * np.abs(left_mean - right_mean)
    return float(values.max())


def independent_atc(x: np.ndarray, alpha: float = 0.05, sigma: float = 1.0) -> tuple[np.ndarray, list[int]]:
    """Direct implementation of Algorithm 1 for a scalar sequence."""
    prefix = np.r_[0.0, np.cumsum(x)]
    estimates = np.empty(len(x), dtype=float)
    alarms: list[int] = []
    restart = 0
    for time in range(1, len(x) + 1):
        estimates[time - 1] = (prefix[time] - prefix[restart]) / (time - restart)
        if time >= restart + 2:
            stat = scan_statistic(prefix, restart, time)
            if stat >= threshold(time - restart, alpha_at_restart(restart, alpha), sigma):
                alarms.append(time)
                estimates[time - 1] = x[time - 1]
                restart = time
    return estimates, alarms


def fixed_restart_confidence_rate(
    *, repetitions: int, horizon: int, restart: int, alpha: float, gamma_scale: float, seed: int
) -> float:
    """Estimate fixed-restart confidence-event failures under the Gaussian null.

    The null population scan is zero, so the maximum empirical scan is exactly
    the deviation controlled by the source's fixed-restart confidence lemma.
    This vectorized calculation deliberately imports no upstream code.
    """
    samples = np.random.default_rng(seed).standard_normal((repetitions, horizon))
    prefix = np.c_[np.zeros(repetitions), np.cumsum(samples, axis=1)]
    failed = np.zeros(repetitions, dtype=bool)
    alpha_r = alpha_at_restart(restart, alpha)
    for time in range(restart + 2, horizon + 1):
        split = np.arange(restart + 1, time)
        left = split - restart
        right = time - split
        left_mean = (prefix[:, split] - prefix[:, [restart]]) / left
        right_mean = (prefix[:, [time]] - prefix[:, split]) / right
        scan = np.sqrt(left * right / (time - restart)) * np.abs(left_mean - right_mean)
        failed |= scan.max(axis=1) >= gamma_scale * threshold(time - restart, alpha_r)
    return float(failed.mean())


def md_instance(horizon: int) -> np.ndarray:
    """The source Section-5 mean schedule, expressed in zero-based slices."""
    breaks = [0, int(math.floor(.20 * horizon)), int(math.floor(.40 * horizon))]
    breaks += [int(math.floor(.40 * horizon)) + 10, int(math.floor(.75 * horizon)), int(math.floor(.90 * horizon)), horizon]
    breaks = [max(0, min(horizon, value)) for value in breaks]
    for index in range(1, len(breaks)):
        breaks[index] = max(breaks[index], breaks[index - 1])
    means = [0.0, 2.0, .5, 2.5, -1.5, 1.5]
    result = np.empty(horizon, dtype=float)
    for index, mean in enumerate(means):
        result[breaks[index]:breaks[index + 1]] = mean
    return result


def c1_audit() -> dict[str, object]:
    """Check alpha allocation and finite source-model behavior independently."""
    alpha_values = [.001, .01, .05, .2]
    allocation = {}
    for alpha in alpha_values:
        partial = math.fsum(alpha_at_restart(restart, alpha) for restart in range(1_000_000))
        allocation[str(alpha)] = {"partial_sum": partial, "budget": alpha, "within_budget": partial <= alpha}
    if not all(row["within_budget"] for row in allocation.values()):
        raise AssertionError("restart alpha schedule exceeds its total error budget")

    confidence_cells = []
    for horizon, restart, seed in [(40, 0, 1), (80, 0, 2), (80, 10, 3)]:
        alpha = .05
        alpha_r = alpha_at_restart(restart, alpha)
        observed = fixed_restart_confidence_rate(
            repetitions=20_000, horizon=horizon, restart=restart, alpha=alpha, gamma_scale=1.0, seed=seed
        )
        confidence_cells.append({
            "T": horizon, "restart": restart, "repetitions": 20_000,
            "observed_failure_probability": observed, "alpha_r": alpha_r,
        })
        if observed > alpha_r + .005:
            raise AssertionError("source threshold exceeded its alpha_r confidence envelope")
    weakened = fixed_restart_confidence_rate(
        repetitions=20_000, horizon=80, restart=0, alpha=.05, gamma_scale=.25, seed=4
    )
    if weakened <= alpha_at_restart(0, .05):
        raise AssertionError("weakened-threshold negative control unexpectedly passed")

    # This is a finite empirical *support* check, not a proof of unknown universal constants.
    rows = []
    for horizon, seed in itertools.product([120, 240, 480, 960], range(12)):
        mu = md_instance(horizon)
        x = mu + np.random.default_rng(10_000 + 101 * horizon + seed).standard_normal(horizon)
        estimate, alarms = independent_atc(x)
        regret = float(np.square(estimate - mu).sum())
        changes = 5
        alpha = .05
        diameter = 4.0
        unit_constant_rhs = (
            (changes + 1 + alpha) * (1 + math.log(horizon))
            + changes * math.log(horizon / alpha)
            + diameter**2 * (alpha + changes)
        )
        rows.append({
            "T": horizon,
            "seed": seed,
            "regret": regret,
            "alarms": len(alarms),
            "unit_constant_ratio": regret / unit_constant_rhs,
        })
    return {
        "alpha_allocation": allocation,
        "fixed_restart_confidence_cells": confidence_cells,
        "weakened_threshold_failure_probability": weakened,
        "finite_cells": rows,
        "max_unit_constant_ratio": max(row["unit_constant_ratio"] for row in rows),
        "scope": "finite independent source-model audit; does not claim a proof of unspecified universal constants",
    }


def compositions(total: int, parts: int):
    if parts == 1:
        yield (total,)
        return
    for first in range(1, total - parts + 2):
        for tail in compositions(total - first, parts - 1):
            yield (first,) + tail


def c2_audit() -> dict[str, object]:
    """Exhaustively check the equal-partition ingredient in the lower bound."""
    exhaustive = []
    for total in range(4, 17):
        for parts in range(1, min(5, total) + 1):
            equal_base, remainder = divmod(total, parts)
            equal = tuple(equal_base + (1 if index < remainder else 0) for index in range(parts))
            equal_value = math.fsum(math.log(length + 1) for length in equal)
            maximum = max(math.fsum(math.log(length + 1) for length in partition) for partition in compositions(total, parts))
            exhaustive.append({"T": total, "S_plus_1": parts, "equal_value": equal_value, "max_value": maximum})
            if not math.isclose(equal_value, maximum, rel_tol=0.0, abs_tol=1e-12):
                raise AssertionError("equal partition did not maximize the source lower-bound objective")

    rates = []
    for total, parts in itertools.product([120, 600, 1_200, 9_000], [1, 2, 6, 20]):
        if parts > total:
            continue
        lower = parts * math.log(total // parts + 1)
        target = parts * (1 + math.log(total / parts))
        rates.append({"T": total, "S_plus_1": parts, "lower": lower, "target": target, "ratio": lower / target})

    # Independently numerically integrate the source cosine-prior Fisher
    # information and verify the subsequent harmonic lower-bound step.
    fisher_cells = []
    for M, horizon in itertools.product([8.0, 16.0, 32.0], [10, 100, 1_000]):
        eps = M * 1e-8
        mu = np.linspace(-M / 2 + eps, M / 2 - eps, 100_001)
        density = 2.0 / M * np.cos(math.pi * mu / M) ** 2
        score = -2.0 * math.pi / M * np.tan(math.pi * mu / M)
        integrated_fisher = float(np.trapezoid(score**2 * density, mu))
        analytic_fisher = 4.0 * math.pi**2 / M**2
        if not math.isclose(integrated_fisher, analytic_fisher, rel_tol=2e-6):
            raise AssertionError("cosine-prior Fisher information mismatch")
        a = analytic_fisher  # sigma=1
        sequential_sum = math.fsum(1.0 / (time - 1 + a) for time in range(1, horizon + 1))
        integral_bound = math.log((horizon - 1 + a) / a)
        if sequential_sum + 1e-12 < integral_bound:
            raise AssertionError("harmonic lower-bound integral step failed")
        fisher_cells.append({
            "M": M, "horizon": horizon, "integrated_fisher": integrated_fisher,
            "analytic_fisher": analytic_fisher, "sequential_sum": sequential_sum,
            "integral_lower_bound": integral_bound,
        })
    return {
        "exhaustive_partition_cells": exhaustive,
        "rate_cells": rates,
        "cosine_prior_fisher_cells": fisher_cells,
        "minimum_rate_ratio": min(row["ratio"] for row in rates),
        "scope": "checks the source proof's equal-partition and harmonic-rate ingredients; not a universal minimax proof",
    }


def snr_values(n0: int, n1: int, n2: int, mu0: float, mu1: float, mu2: float, sigma: float = 1.0) -> tuple[float, float, float]:
    mu01 = (n0 * mu0 + n1 * mu1) / (n0 + n1)
    star = n1 * n2 / (n1 + n2) * (mu2 - mu1) ** 2 / sigma**2
    effective = (n0 + n1) * n2 / (n0 + n1 + n2) * (mu2 - mu01) ** 2 / sigma**2
    previous = n0 * n1 / (n0 + n1) * (mu1 - mu0) ** 2 / sigma**2
    return star, effective, previous


def c3_audit() -> dict[str, object]:
    """Check the proposition's deterministic algebra and its conditioning logic."""
    rng = np.random.default_rng(8765)
    largest_slack = -math.inf
    for _ in range(50_000):
        n0, n1, n2 = (int(value) for value in rng.integers(1, 101, size=3))
        mu0, mu1, mu2 = rng.normal(size=3)
        star, effective, previous = snr_values(n0, n1, n2, mu0, mu1, mu2)
        slack = previous - max(star - effective, 0.0)
        largest_slack = max(largest_slack, slack)
        if slack < -1e-11:
            raise AssertionError("SNR reduction inequality failed")

    # Wrong mixture weights are a deliberate negative control and must fail.
    control_failures = 0
    for _ in range(5_000):
        n0, n1, n2 = (int(value) for value in rng.integers(1, 101, size=3))
        mu0, mu1, mu2 = rng.normal(size=3)
        wrong_mu01 = (n0 * mu0 - n1 * mu1) / (n0 + n1)
        star = n1 * n2 / (n1 + n2) * (mu2 - mu1) ** 2
        wrong_effective = (n0 + n1) * n2 / (n0 + n1 + n2) * (mu2 - wrong_mu01) ** 2
        previous = n0 * n1 / (n0 + n1) * (mu1 - mu0) ** 2
        control_failures += max(star - wrong_effective, 0.0) > previous + 1e-10
    if control_failures == 0:
        raise AssertionError("wrong-mixture negative control unexpectedly passed")

    # For fixed-restart samples satisfying both required premises, verify the
    # displayed 4*gamma^2 intermediate bound directly.
    horizon, alpha = 160, .05
    mu = np.r_[np.zeros(40), np.full(40, .4), np.full(80, 2.0)]
    valid = 0
    for seed in range(1_000):
        x = mu + np.random.default_rng(seed).standard_normal(horizon)
        prefix_x, prefix_mu = np.r_[0.0, np.cumsum(x)], np.r_[0.0, np.cumsum(mu)]
        no_alarm = True
        confidence_event = True
        for time in range(2, 82):
            ar = alpha_at_restart(0, alpha)
            gamma = threshold(time, ar)
            empirical = scan_statistic(prefix_x, 0, time)
            population = scan_statistic(prefix_mu, 0, time)
            no_alarm &= empirical < gamma
            confidence_event &= abs(empirical - population) < gamma
        if no_alarm and confidence_event:
            valid += 1
            prev = (40 * 40 / 80) * .4**2
            gamma_at_change = threshold(80, alpha_at_restart(0, alpha))
            if prev > 4 * gamma_at_change**2 + 1e-12:
                raise AssertionError("conditional population CUSUM bound failed")
    if valid == 0:
        raise AssertionError("no samples satisfied the C3 conditioning premises")
    return {
        "random_algebra_cases": 50_000,
        "minimum_slack_not_recorded": "all random cases passed at 1e-11 tolerance",
        "wrong_mixture_control_failures": int(control_failures),
        "conditional_fixed_restart_samples": valid,
        "scope": "direct finite check of the proposition's algebra and required conditioning; not a replacement for its probability proof",
    }


def run_audit() -> dict[str, object]:
    return {"claim_1": c1_audit(), "claim_2": c2_audit(), "claim_3": c3_audit()}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = run_audit()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "c1_max_unit_constant_ratio": result["claim_1"]["max_unit_constant_ratio"],
        "c2_min_rate_ratio": result["claim_2"]["minimum_rate_ratio"],
        "c3_conditional_samples": result["claim_3"]["conditional_fixed_restart_samples"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
