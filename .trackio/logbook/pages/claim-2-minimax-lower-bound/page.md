# Claim 2 — minimax lower bound


---
<!-- trackio-cell
{"type": "markdown", "id": "cell_420f85dd8578", "created_at": "2026-07-20T10:00:58+00:00", "title": "Evidence standard"}
-->
The proof-side audit exhaustively verifies the equal-partition variational ingredient on small instances and checks the stated harmonic-rate expression over larger source-scale cells. This is evidence for proof structure, not a replacement for the universal minimax proof.


---
<!-- trackio-cell
{"type": "code", "id": "cell_d68acb889ff5", "created_at": "2026-07-20T10:10:08+00:00", "title": "Run: python atc_theory_audit.py (exit 0)", "command": ["python", "repro/src/atc_theory_audit.py", "--output", "outputs/theory_audit.json"], "exit_code": 0, "duration_s": 9.199}
-->
````bash
$ python repro/src/atc_theory_audit.py --output outputs/theory_audit.json
````

exit 0 · 9.2s


````python title=atc_theory_audit.py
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

````


````json title=theory_audit.json
{
  "claim_1": {
    "alpha_allocation": {
      "0.001": {
        "budget": 0.001,
        "partial_sum": 0.0009999993920732021,
        "within_budget": true
      },
      "0.01": {
        "budget": 0.01,
        "partial_sum": 0.00999999392073202,
        "within_budget": true
      },
      "0.05": {
        "budget": 0.05,
        "partial_sum": 0.04999996960366012,
        "within_budget": true
      },
      "0.2": {
        "budget": 0.2,
        "partial_sum": 0.19999987841464048,
        "within_budget": true
      }
    },
    "finite_cells": [
      {
        "T": 120,
        "alarms": 2,
        "regret": 152.0568176371372,
        "seed": 0,
        "unit_constant_ratio": 0.9827207406648019
      },
      {
        "T": 120,
        "alarms": 2,
        "regret": 177.15076187328503,
        "seed": 1,
        "unit_constant_ratio": 1.1448991937532846
      },
      {
        "T": 120,
        "alarms": 3,
        "regret": 132.29104488805046,
        "seed": 2,
        "unit_constant_ratio": 0.8549774724731187
      },
      {
        "T": 120,
        "alarms": 3,
        "regret": 148.67522726217658,
        "seed": 3,
        "unit_constant_ratio": 0.9608660218199255
      },
      {
        "T": 120,
        "alarms": 3,
        "regret": 179.40607256306714,
        "seed": 4,
        "unit_constant_ratio": 1.159474933440149
      },
      {
        "T": 120,
        "alarms": 2,
        "regret": 190.6917811348759,
        "seed": 5,
        "unit_constant_ratio": 1.2324128000807717
      },
      {
        "T": 120,
        "alarms": 3,
        "regret": 160.51904829437854,
        "seed": 6,
        "unit_constant_ratio": 1.0374108868113932
      },
      {
        "T": 120,
        "alarms": 2,
        "regret": 150.1005506953202,
        "seed": 7,
        "unit_constant_ratio": 0.9700776765268416
      },
      {
        "T": 120,
        "alarms": 2,
        "regret": 184.34001697149432,
        "seed": 8,
        "unit_constant_ratio": 1.1913622869886051
      },
      {
        "T": 120,
        "alarms": 3,
        "regret": 128.74362548719012,
        "seed": 9,
        "unit_constant_ratio": 0.8320510251409029
      },
      {
        "T": 120,
        "alarms": 3,
        "regret": 141.2840994735309,
        "seed": 10,
        "unit_constant_ratio": 0.9130982552200797
      },
      {
        "T": 120,
        "alarms": 2,
        "regret": 167.0247198380722,
        "seed": 11,
        "unit_constant_ratio": 1.0794560805573072
      },
      {
        "T": 240,
        "alarms": 3,
        "regret": 167.71206357865321,
        "seed": 0,
        "unit_constant_ratio": 1.0327751169208983
      },
      {
        "T": 240,
        "alarms": 3,
        "regret": 239.85994948333905,
        "seed": 1,
        "unit_constant_ratio": 1.477063617764863
      },
      {
        "T": 240,
        "alarms": 3,
        "regret": 182.07197687555882,
        "seed": 2,
        "unit_constant_ratio": 1.121203825135024
      },
      {
        "T": 240,
        "alarms": 3,
        "regret": 184.56714861419022,
        "seed": 3,
        "unit_constant_ratio": 1.1365691556253632
      },
      {
        "T": 240,
        "alarms": 3,
        "regret": 180.5878081963147,
        "seed": 4,
        "unit_constant_ratio": 1.1120642769801126
      },
      {
        "T": 240,
        "alarms": 3,
        "regret": 197.6525849220391,
        "seed": 5,
        "unit_constant_ratio": 1.2171496024008075
      },
      {
        "T": 240,
        "alarms": 3,
        "regret": 220.88632303642171,
        "seed": 6,
        "unit_constant_ratio": 1.360223547623226
      },
      {
        "T": 240,
        "alarms": 3,
        "regret": 156.4384214727827,
        "seed": 7,
        "unit_constant_ratio": 0.9633517445315029
      },
      {
        "T": 240,
        "alarms": 3,
        "regret": 227.97669094748767,
        "seed": 8,
        "unit_constant_ratio": 1.4038862120261903
      },
      {
        "T": 240,
        "alarms": 3,
        "regret": 187.1494066836014,
        "seed": 9,
        "unit_constant_ratio": 1.1524707659368083
      },
      {
        "T": 240,
        "alarms": 3,
        "regret": 159.641466315437,
        "seed": 10,
        "unit_constant_ratio": 0.9830761754477308
      },
      {
        "T": 240,
        "alarms": 3,
        "regret": 157.82637168619925,
        "seed": 11,
        "unit_constant_ratio": 0.9718987769473877
      },
      {
        "T": 480,
        "alarms": 3,
        "regret": 241.65576050510654,
        "seed": 0,
        "unit_constant_ratio": 1.421094882115974
      },
      {
        "T": 480,
        "alarms": 3,
        "regret": 224.0969791548369,
        "seed": 1,
        "unit_constant_ratio": 1.3178376940360965
      },
      {
        "T": 480,
        "alarms": 3,
        "regret": 154.4060083658751,
        "seed": 2,
        "unit_constant_ratio": 0.9080089288914946
      },
      {
        "T": 480,
        "alarms": 3,
        "regret": 180.62141791548055,
        "seed": 3,
        "unit_constant_ratio": 1.062172786875469
      },
      {
        "T": 480,
        "alarms": 3,
        "regret": 247.17300350627767,
        "seed": 4,
        "unit_constant_ratio": 1.4535399013282877
      },
      {
        "T": 480,
        "alarms": 3,
        "regret": 225.84075007572451,
        "seed": 5,
        "unit_constant_ratio": 1.3280922144583551
      },
      {
        "T": 480,
        "alarms": 3,
        "regret": 238.06012023147957,
        "seed": 6,
        "unit_constant_ratio": 1.3999501513630177
      },
      {
        "T": 480,
        "alarms": 3,
        "regret": 226.52466487647104,
        "seed": 7,
        "unit_constant_ratio": 1.3321140835051049
      },
      {
        "T": 480,
        "alarms": 3,
        "regret": 172.410101025746,
        "seed": 8,
        "unit_constant_ratio": 1.0138848404882457
      },
      {
        "T": 480,
        "alarms": 3,
        "regret": 223.27300839563395,
        "seed": 9,
        "unit_constant_ratio": 1.3129922037963064
      },
      {
        "T": 480,
        "alarms": 3,
        "regret": 254.35535596040484,
        "seed": 10,
        "unit_constant_ratio": 1.495776859771898
      },
      {
        "T": 480,
        "alarms": 3,
        "regret": 214.78324126960575,
        "seed": 11,
        "unit_constant_ratio": 1.2630667867984353
      },
      {
        "T": 960,
        "alarms": 3,
        "regret": 276.3011761965453,
        "seed": 0,
        "unit_constant_ratio": 1.554801978134724
      },
      {
        "T": 960,
        "alarms": 3,
        "regret": 289.4035913686328,
        "seed": 1,
        "unit_constant_ratio": 1.6285318887646114
      },
      {
        "T": 960,
        "alarms": 3,
        "regret": 245.5325032332579,
        "seed": 2,
        "unit_constant_ratio": 1.3816605016979044
      },
      {
        "T": 960,
        "alarms": 3,
        "regret": 235.00065970594306,
        "seed": 3,
        "unit_constant_ratio": 1.322395711822286
      },
      {
        "T": 960,
        "alarms": 3,
        "regret": 286.72997401257817,
        "seed": 4,
        "unit_constant_ratio": 1.6134869091840247
      },
      {
        "T": 960,
        "alarms": 3,
        "regret": 234.85468582643443,
        "seed": 5,
        "unit_constant_ratio": 1.32157428760781
      },
      {
        "T": 960,
        "alarms": 3,
        "regret": 317.1962287525656,
        "seed": 6,
        "unit_constant_ratio": 1.784926617795302
      },
      {
        "T": 960,
        "alarms": 3,
        "regret": 263.4667610790427,
        "seed": 7,
        "unit_constant_ratio": 1.482580157411455
      },
      {
        "T": 960,
        "alarms": 3,
        "regret": 259.4935621257554,
        "seed": 8,
        "unit_constant_ratio": 1.4602221722695474
      },
      {
        "T": 960,
        "alarms": 4,
        "regret": 270.0448150044552,
        "seed": 9,
        "unit_constant_ratio": 1.5195961824472402
      },
      {
        "T": 960,
        "alarms": 3,
        "regret": 322.3803942070981,
        "seed": 10,
        "unit_constant_ratio": 1.8140989536305687
      },
      {
        "T": 960,
        "alarms": 3,
        "regret": 276.61963374465455,
        "seed": 11,
        "unit_constant_ratio": 1.5565940024488005
      }
    ],
    "fixed_restart_confidence_cells": [
      {
        "T": 40,
        "alpha_r": 0.03039635509270134,
        "observed_failure_probability": 0.00035,
        "repetitions": 20000,
        "restart": 0
      },
      {
        "T": 80,
        "alpha_r": 0.03039635509270134,
        "observed_failure_probability": 0.0007,
        "repetitions": 20000,
        "restart": 0
      },
      {
        "T": 80,
        "alpha_r": 0.0002512095462206722,
        "observed_failure_probability": 0.0,
        "repetitions": 20000,
        "restart": 10
      }
    ],
    "max_unit_constant_ratio": 1.8140989536305687,
    "scope": "finite independent source-model audit; does not claim a proof of unspecified universal constants",
    "weakened_threshold_failure_probability": 1.0
  },
  "claim_2": {
    "cosine_prior_fisher_cells": [
      {
        "M": 8.0,
        "analytic_fisher": 0.6168502750680849,
        "horizon": 10,
        "integral_lower_bound": 2.7466457473727663,
        "integrated_fisher": 0.6168502503940738,
        "sequential_sum": 3.7953344604881454
      },
      {
        "M": 8.0,
        "analytic_fisher": 0.6168502750680849,
        "horizon": 100,
        "integral_lower_bound": 5.084460280290856,
        "integrated_fisher": 0.6168502503940738,
        "sequential_sum": 6.087067841471191
      },
      {
        "M": 8.0,
        "analytic_fisher": 0.6168502750680849,
        "horizon": 1000,
        "integral_lower_bound": 7.390501006377575,
        "integrated_fisher": 0.6168502503940738,
        "sequential_sum": 8.388597842114454
      },
      {
        "M": 16.0,
        "analytic_fisher": 0.15421256876702122,
        "horizon": 10,
        "integral_lower_bound": 4.083637475030511,
        "integrated_fisher": 0.15421256259851845,
        "sequential_sum": 9.101069367861966
      },
      {
        "M": 16.0,
        "analytic_fisher": 0.15421256876702122,
        "horizon": 100,
        "integral_lower_bound": 6.4660996525498255,
        "integrated_fisher": 0.15421256259851845,
        "sequential_sum": 11.434939312883843
      },
      {
        "M": 16.0,
        "analytic_fisher": 0.15421256876702122,
        "horizon": 1000,
        "integral_lower_bound": 8.776332445331779,
        "integrated_fisher": 0.15421256259851845,
        "sequential_sum": 13.74063827136274
      },
      {
        "M": 32.0,
        "analytic_fisher": 0.038553142191755305,
        "horizon": 10,
        "integral_lower_bound": 5.457216783732871,
        "integrated_fisher": 0.038553140649629614,
        "sequential_sum": 28.70954704996691
      },
      {
        "M": 32.0,
        "analytic_fisher": 0.038553142191755305,
        "horizon": 100,
        "integral_lower_bound": 7.851226872787557,
        "integrated_fisher": 0.038553140649629614,
        "sequential_sum": 31.054297401247517
      },
      {
        "M": 32.0,
        "analytic_fisher": 0.038553142191755305,
        "horizon": 1000,
        "integral_lower_bound": 10.1625110424186,
        "integrated_fisher": 0.038553140649629614,
        "sequential_sum": 33.36104192537985
      }
    ],
    "exhaustive_partition_cells": [
      {
        "S_plus_1": 1,
        "T": 4,
        "equal_value": 1.6094379124341003,
        "max_value": 1.6094379124341003
      },
      {
        "S_plus_1": 2,
        "T": 4,
        "equal_value": 2.1972245773362196,
        "max_value": 2.1972245773362196
      },
      {
        "S_plus_1": 3,
        "T": 4,
        "equal_value": 2.4849066497880004,
        "max_value": 2.4849066497880004
      },
      {
        "S_plus_1": 4,
        "T": 4,
        "equal_value": 2.772588722239781,
        "max_value": 2.772588722239781
      },
      {
        "S_plus_1": 1,
        "T": 5,
        "equal_value": 1.791759469228055,
        "max_value": 1.791759469228055
      },
      {
        "S_plus_1": 2,
        "T": 5,
        "equal_value": 2.4849066497880004,
        "max_value": 2.4849066497880004
      },
      {
        "S_plus_1": 3,
        "T": 5,
        "equal_value": 2.890371757896165,
        "max_value": 2.890371757896165
      },
      {
        "S_plus_1": 4,
        "T": 5,
        "equal_value": 3.1780538303479458,
        "max_value": 3.1780538303479458
      },
      {
        "S_plus_1": 5,
        "T": 5,
        "equal_value": 3.4657359027997265,
        "max_value": 3.4657359027997265
      },
      {
        "S_plus_1": 1,
        "T": 6,
        "equal_value": 1.9459101490553132,
        "max_value": 1.9459101490553132
      },
      {
        "S_plus_1": 2,
        "T": 6,
        "equal_value": 2.772588722239781,
        "max_value": 2.772588722239781
      },
      {
        "S_plus_1": 3,
        "T": 6,
        "equal_value": 3.295836866004329,
        "max_value": 3.295836866004329
      },
      {
        "S_plus_1": 4,
        "T": 6,
        "equal_value": 3.58351893845611,
        "max_value": 3.58351893845611
      },
      {
        "S_plus_1": 5,
        "T": 6,
        "equal_value": 3.8712010109078907,
        "max_value": 3.8712010109078907
      },
      {
        "S_plus_1": 1,
        "T": 7,
        "equal_value": 2.0794415416798357,
        "max_value": 2.0794415416798357
      },
      {
        "S_plus_1": 2,
        "T": 7,
        "equal_value": 2.995732273553991,
        "max_value": 2.995732273553991
      },
      {
        "S_plus_1": 3,
        "T": 7,
        "equal_value": 3.58351893845611,
        "max_value": 3.58351893845611
      },
      {
        "S_plus_1": 4,
        "T": 7,
        "equal_value": 3.9889840465642745,
        "max_value": 3.9889840465642745
      },
      {
        "S_plus_1": 5,
        "T": 7,
        "equal_value": 4.276666119016055,
        "max_value": 4.276666119016055
      },
      {
        "S_plus_1": 1,
        "T": 8,
        "equal_value": 2.1972245773362196,
        "max_value": 2.1972245773362196
      },
      {
        "S_plus_1": 2,
        "T": 8,
        "equal_value": 3.2188758248682006,
        "max_value": 3.2188758248682006
      },
      {
        "S_plus_1": 3,
        "T": 8,
        "equal_value": 3.8712010109078907,
        "max_value": 3.8712010109078907
      },
      {
        "S_plus_1": 4,
        "T": 8,
        "equal_value": 4.394449154672439,
        "max_value": 4.394449154672439
      },
      {
        "S_plus_1": 5,
        "T": 8,
        "equal_value": 4.68213122712422,
        "max_value": 4.68213122712422
      },
      {
        "S_plus_1": 1,
        "T": 9,
        "equal_value": 2.302585092994046,
        "max_value": 2.302585092994046
      },
      {
        "S_plus_1": 2,
        "T": 9,
        "equal_value": 3.401197381662155,
        "max_value": 3.401197381662155
      },
      {
        "S_plus_1": 3,
        "T": 9,
        "equal_value": 4.1588830833596715,
        "max_value": 4.1588830833596715
      },
      {
        "S_plus_1": 4,
        "T": 9,
        "equal_value": 4.68213122712422,
        "max_value": 4.68213122712422
      },
      {
        "S_plus_1": 5,
        "T": 9,
        "equal_value": 5.0875963352323845,
        "max_value": 5.0875963352323845
      },
      {
        "S_plus_1": 1,
        "T": 10,
        "equal_value": 2.3978952727983707,
        "max_value": 2.3978952727983707
      },
      {
        "S_plus_1": 2,
        "T": 10,
        "equal_value": 3.58351893845611,
        "max_value": 3.58351893845611
      },
      {
        "S_plus_1": 3,
        "T": 10,
        "equal_value": 4.382026634673881,
        "max_value": 4.382026634673881
      },
      {
        "S_plus_1": 4,
        "T": 10,
        "equal_value": 4.969813299576001,
        "max_value": 4.969813299576001
      },
      {
        "S_plus_1": 5,
        "T": 10,
        "equal_value": 5.493061443340549,
        "max_value": 5.493061443340549
      },
      {
        "S_plus_1": 1,
        "T": 11,
        "equal_value": 2.4849066497880004,
        "max_value": 2.4849066497880004
      },
      {
        "S_plus_1": 2,
        "T": 11,
        "equal_value": 3.737669618283368,
        "max_value": 3.737669618283368
      },
      {
        "S_plus_1": 3,
        "T": 11,
        "equal_value": 4.605170185988091,
        "max_value": 4.605170185988091
      },
      {
        "S_plus_1": 4,
        "T": 11,
        "equal_value": 5.2574953720277815,
        "max_value": 5.2574953720277815
      },
      {
        "S_plus_1": 5,
        "T": 11,
        "equal_value": 5.78074351579233,
        "max_value": 5.78074351579233
      },
      {
        "S_plus_1": 1,
        "T": 12,
        "equal_value": 2.5649493574615367,
        "max_value": 2.5649493574615367
      },
      {
        "S_plus_1": 2,
        "T": 12,
        "equal_value": 3.8918202981106265,
        "max_value": 3.8918202981106265
      },
      {
        "S_plus_1": 3,
        "T": 12,
        "equal_value": 4.828313737302301,
        "max_value": 4.828313737302301
      },
      {
        "S_plus_1": 4,
        "T": 12,
        "equal_value": 5.545177444479562,
        "max_value": 5.545177444479562
      },
      {
        "S_plus_1": 5,
        "T": 12,
        "equal_value": 6.068425588244111,
        "max_value": 6.068425588244111
      },
      {
        "S_plus_1": 1,
        "T": 13,
        "equal_value": 2.6390573296152584,
        "max_value": 2.6390573296152584
      },
      {
        "S_plus_1": 2,
        "T": 13,
        "equal_value": 4.025351690735149,
        "max_value": 4.025351690735149
      },
      {
        "S_plus_1": 3,
        "T": 13,
        "equal_value": 5.0106352940962555,
        "max_value": 5.0106352940962555
      },
      {
        "S_plus_1": 4,
        "T": 13,
        "equal_value": 5.768320995793772,
        "max_value": 5.768320995793772
      },
      {
        "S_plus_1": 5,
        "T": 13,
        "equal_value": 6.3561076606958915,
        "max_value": 6.3561076606958915
      },
      {
        "S_plus_1": 1,
        "T": 14,
        "equal_value": 2.70805020110221,
        "max_value": 2.70805020110221
      },
      {
        "S_plus_1": 2,
        "T": 14,
        "equal_value": 4.1588830833596715,
        "max_value": 4.1588830833596715
      },
      {
        "S_plus_1": 3,
        "T": 14,
        "equal_value": 5.19295685089021,
        "max_value": 5.19295685089021
      },
      {
        "S_plus_1": 4,
        "T": 14,
        "equal_value": 5.991464547107982,
        "max_value": 5.991464547107982
      },
      {
        "S_plus_1": 5,
        "T": 14,
        "equal_value": 6.643789733147672,
        "max_value": 6.643789733147672
      },
      {
        "S_plus_1": 1,
        "T": 15,
        "equal_value": 2.772588722239781,
        "max_value": 2.772588722239781
      },
      {
        "S_plus_1": 2,
        "T": 15,
        "equal_value": 4.276666119016055,
        "max_value": 4.276666119016055
      },
      {
        "S_plus_1": 3,
        "T": 15,
        "equal_value": 5.375278407684165,
        "max_value": 5.375278407684165
      },
      {
        "S_plus_1": 4,
        "T": 15,
        "equal_value": 6.214608098422191,
        "max_value": 6.214608098422191
      },
      {
        "S_plus_1": 5,
        "T": 15,
        "equal_value": 6.931471805599453,
        "max_value": 6.931471805599453
      },
      {
        "S_plus_1": 1,
        "T": 16,
        "equal_value": 2.833213344056216,
        "max_value": 2.833213344056216
      },
      {
        "S_plus_1": 2,
        "T": 16,
        "equal_value": 4.394449154672439,
        "max_value": 4.394449154672439
      },
      {
        "S_plus_1": 3,
        "T": 16,
        "equal_value": 5.529429087511423,
        "max_value": 5.529429087511423
      },
      {
        "S_plus_1": 4,
        "T": 16,
        "equal_value": 6.437751649736401,
        "max_value": 6.437751649736401
      },
      {
        "S_plus_1": 5,
        "T": 16,
        "equal_value": 7.154615356913663,
        "max_value": 7.154615356913663
      }
    ],
    "minimum_rate_ratio": 0.6970192706441769,
    "rate_cells": [
      {
        "S_plus_1": 1,
        "T": 120,
        "lower": 4.795790545596741,
        "ratio": 0.8286474968327827,
        "target": 5.787491742782046
      },
      {
        "S_plus_1": 2,
        "T": 120,
        "lower": 8.221747728346623,
        "ratio": 0.8069485316439198,
        "target": 10.1886891244442
      },
      {
        "S_plus_1": 6,
        "T": 120,
        "lower": 18.26713462634054,
        "ratio": 0.7619435510916958,
        "target": 23.974393641323946
      },
      {
        "S_plus_1": 20,
        "T": 120,
        "lower": 38.91820298110626,
        "ratio": 0.6970192706441769,
        "target": 55.8351893845611
      },
      {
        "S_plus_1": 1,
        "T": 600,
        "lower": 6.398594934535208,
        "ratio": 0.8650339036309564,
        "target": 7.396929655216146
      },
      {
        "S_plus_1": 2,
        "T": 600,
        "lower": 11.41422052949775,
        "ratio": 0.8513268869216346,
        "target": 13.407564949312402
      },
      {
        "S_plus_1": 6,
        "T": 600,
        "lower": 27.69072310104756,
        "ratio": 0.8233684908226737,
        "target": 33.63102111592855
      },
      {
        "S_plus_1": 20,
        "T": 600,
        "lower": 68.67974408970292,
        "ratio": 0.7802393091464275,
        "target": 88.02394763324313
      },
      {
        "S_plus_1": 1,
        "T": 1200,
        "lower": 7.0909098220799835,
        "ratio": 0.8764947436249836,
        "target": 8.090076835776092
      },
      {
        "S_plus_1": 2,
        "T": 1200,
        "lower": 12.797189869070415,
        "ratio": 0.8650339036309564,
        "target": 14.793859310432293
      },
      {
        "S_plus_1": 6,
        "T": 1200,
        "lower": 31.819829448354454,
        "ratio": 0.8420193203070833,
        "target": 37.789904199288216
      },
      {
        "S_plus_1": 20,
        "T": 1200,
        "lower": 82.21747728346622,
        "ratio": 0.8069485316439198,
        "target": 101.88689124444201
      },
      {
        "S_plus_1": 1,
        "T": 9000,
        "lower": 9.105090961257085,
        "ratio": 0.9010498873546918,
        "target": 10.104979856318357
      },
      {
        "S_plus_1": 2,
        "T": 9000,
        "lower": 16.824109746585865,
        "ratio": 0.893774375628186,
        "target": 18.823665351516823
      },
      {
        "S_plus_1": 6,
        "T": 9000,
        "lower": 43.88332098980077,
        "ratio": 0.8797898396861082,
        "target": 49.8793223225418
      },
      {
        "S_plus_1": 20,
        "T": 9000,
        "lower": 122.22934679005357,
        "ratio": 0.8596503734543298,
        "target": 142.1849516552873
      }
    ],
    "scope": "checks the source proof's equal-partition and harmonic-rate ingredients; not a universal minimax proof"
  },
  "claim_3": {
    "conditional_fixed_restart_samples": 1000,
    "minimum_slack_not_recorded": "all random cases passed at 1e-11 tolerance",
    "random_algebra_cases": 50000,
    "scope": "direct finite check of the proposition's algebra and required conditioning; not a replacement for its probability proof",
    "wrong_mixture_control_failures": 1369
  }
}

````


````output
{"c1_max_unit_constant_ratio": 1.8140989536305687, "c2_min_rate_ratio": 0.6970192706441769, "c3_conditional_samples": 1000}

````
