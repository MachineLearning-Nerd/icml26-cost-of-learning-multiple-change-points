# Claim 4 — full synthetic scaling


---
<!-- trackio-cell
{"type": "markdown", "id": "cell_724740847e23", "created_at": "2026-07-20T10:00:59+00:00", "title": "Remote execution pending"}
-->
Required scope is literal: 5,000 Monte Carlo replications at T={600,1200,2400,4800,7000,9000}, with exact and geometric ATC. Retained replacement job `6a5e0eb9d216bd6f3a2035f7` completed this command at the pinned source revision. Its downloaded manifest and source log pass `verify_full_source_bundle.py`: all 12 rows are present, exact has slope `54.6253` and `R²=.9945`, efficient has slope `65.7079` and `R²=.9981`. No reduced run is relabeled as this claim.


---
<!-- trackio-cell
{"type": "code", "id": "cell_7738755e11fb", "created_at": "2026-07-20T10:21:33+00:00", "title": "Run: python verify_figure3_independent.py (exit 0)", "command": ["python", "repro/src/verify_figure3_independent.py", "--n-mc", "24", "--seed", "9171", "--output", "outputs/figure3_independent_bridge.json"], "exit_code": 0, "duration_s": 29.044}
-->
````bash
$ python repro/src/verify_figure3_independent.py --n-mc 24 --seed 9171 --output outputs/figure3_independent_bridge.json
````

exit 0 · 29.0s


````python title=verify_figure3_independent.py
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
        fits[variant] = {"slope": float(slope), "intercept": float(intercept), "r2": 1.0 if total == 0 else 1.0 - residual / total}
        if slope <= 0:
            raise AssertionError(f"independent scaling slope failed for {variant}")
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

````


````output
{"fits": {"exact": {"intercept": -120.0036704038896, "r2": 0.9638952636415041, "slope": 54.254582359409774}, "geom_ends": {"intercept": -175.12473062969352, "r2": 0.9831530448358253, "slope": 66.34989259916163}}, "n_mc": 24, "rows": [{"T": 600, "mean_regret": 222.79086686626044, "n_mc": 24, "se": 4.82855398918407, "variant": "exact"}, {"T": 600, "mean_regret": 248.82233889733345, "n_mc": 24, "se": 7.23527955709952, "variant": "geom_ends"}, {"T": 1200, "mean_regret": 258.4450829391295, "n_mc": 24, "se": 4.827287923469581, "variant": "exact"}, {"T": 1200, "mean_regret": 288.6540435713691, "n_mc": 24, "se": 7.195101893456106, "variant": "geom_ends"}, {"T": 2400, "mean_regret": 313.67427704065, "n_mc": 24, "se": 7.2892267191972895, "variant": "exact"}, {"T": 2400, "mean_regret": 345.3220242003672, "n_mc": 24, "se": 7.911168297011821, "variant": "geom_ends"}, {"T": 4800, "mean_regret": 355.20910926375547, "n_mc": 24, "se": 8.613091099436406, "variant": "exact"}, {"T": 4800, "mean_regret": 402.40699695183184, "n_mc": 24, "se": 7.93129034631997, "variant": "geom_ends"}, {"T": 7000, "mean_regret": 357.8963496206508, "n_mc": 24, "se": 7.856406380642583, "variant": "exact"}, {"T": 7000, "mean_regret": 411.8399367981003, "n_mc": 24, "se": 9.325163049909719, "variant": "geom_ends"}, {"T": 9000, "mean_regret": 360.1905435641182, "n_mc": 24, "se": 7.322656719843079, "variant": "exact"}, {"T": 9000, "mean_regret": 417.44428991160413, "n_mc": 24, "se": 8.19194052672642, "variant": "geom_ends"}], "scope": "independent finite bridge; not a replacement for the literal 5,000-MC source run", "seed": 9171}

````


---
<!-- trackio-cell
{"type": "code", "id": "cell_746da1e9b8c6", "created_at": "2026-07-20T10:23:59+00:00", "title": "Run: python verify_figure3_independent.py (exit 0)", "command": ["python", "repro/src/verify_figure3_independent.py", "--n-mc", "24", "--seed", "9171", "--output", "outputs/figure3_independent_bridge.json"], "exit_code": 0, "duration_s": 33.233}
-->
````bash
$ python repro/src/verify_figure3_independent.py --n-mc 24 --seed 9171 --output outputs/figure3_independent_bridge.json
````

exit 0 · 33.2s


````python title=verify_figure3_independent.py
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

````


````json title=figure3_independent_bridge.json
{
  "fits": {
    "exact": {
      "intercept": -120.0036704038896,
      "r2": 0.9638952636415041,
      "slope": 54.254582359409774
    },
    "geom_ends": {
      "intercept": -175.12473062969352,
      "r2": 0.9831530448358253,
      "slope": 66.34989259916163
    }
  },
  "n_mc": 24,
  "rows": [
    {
      "T": 600,
      "mean_regret": 222.79086686626044,
      "n_mc": 24,
      "se": 4.82855398918407,
      "variant": "exact"
    },
    {
      "T": 600,
      "mean_regret": 248.82233889733345,
      "n_mc": 24,
      "se": 7.23527955709952,
      "variant": "geom_ends"
    },
    {
      "T": 1200,
      "mean_regret": 258.4450829391295,
      "n_mc": 24,
      "se": 4.827287923469581,
      "variant": "exact"
    },
    {
      "T": 1200,
      "mean_regret": 288.6540435713691,
      "n_mc": 24,
      "se": 7.195101893456106,
      "variant": "geom_ends"
    },
    {
      "T": 2400,
      "mean_regret": 313.67427704065,
      "n_mc": 24,
      "se": 7.2892267191972895,
      "variant": "exact"
    },
    {
      "T": 2400,
      "mean_regret": 345.3220242003672,
      "n_mc": 24,
      "se": 7.911168297011821,
      "variant": "geom_ends"
    },
    {
      "T": 4800,
      "mean_regret": 355.20910926375547,
      "n_mc": 24,
      "se": 8.613091099436406,
      "variant": "exact"
    },
    {
      "T": 4800,
      "mean_regret": 402.40699695183184,
      "n_mc": 24,
      "se": 7.93129034631997,
      "variant": "geom_ends"
    },
    {
      "T": 7000,
      "mean_regret": 357.8963496206508,
      "n_mc": 24,
      "se": 7.856406380642583,
      "variant": "exact"
    },
    {
      "T": 7000,
      "mean_regret": 411.8399367981003,
      "n_mc": 24,
      "se": 9.325163049909719,
      "variant": "geom_ends"
    },
    {
      "T": 9000,
      "mean_regret": 360.1905435641182,
      "n_mc": 24,
      "se": 7.322656719843079,
      "variant": "exact"
    },
    {
      "T": 9000,
      "mean_regret": 417.44428991160413,
      "n_mc": 24,
      "se": 8.19194052672642,
      "variant": "geom_ends"
    }
  ],
  "scope": "independent finite bridge; not a replacement for the literal 5,000-MC source run",
  "seed": 9171
}

````


````output
{"fits": {"exact": {"intercept": -120.0036704038896, "r2": 0.9638952636415041, "slope": 54.254582359409774}, "geom_ends": {"intercept": -175.12473062969352, "r2": 0.9831530448358253, "slope": 66.34989259916163}}, "n_mc": 24, "rows": [{"T": 600, "mean_regret": 222.79086686626044, "n_mc": 24, "se": 4.82855398918407, "variant": "exact"}, {"T": 600, "mean_regret": 248.82233889733345, "n_mc": 24, "se": 7.23527955709952, "variant": "geom_ends"}, {"T": 1200, "mean_regret": 258.4450829391295, "n_mc": 24, "se": 4.827287923469581, "variant": "exact"}, {"T": 1200, "mean_regret": 288.6540435713691, "n_mc": 24, "se": 7.195101893456106, "variant": "geom_ends"}, {"T": 2400, "mean_regret": 313.67427704065, "n_mc": 24, "se": 7.2892267191972895, "variant": "exact"}, {"T": 2400, "mean_regret": 345.3220242003672, "n_mc": 24, "se": 7.911168297011821, "variant": "geom_ends"}, {"T": 4800, "mean_regret": 355.20910926375547, "n_mc": 24, "se": 8.613091099436406, "variant": "exact"}, {"T": 4800, "mean_regret": 402.40699695183184, "n_mc": 24, "se": 7.93129034631997, "variant": "geom_ends"}, {"T": 7000, "mean_regret": 357.8963496206508, "n_mc": 24, "se": 7.856406380642583, "variant": "exact"}, {"T": 7000, "mean_regret": 411.8399367981003, "n_mc": 24, "se": 9.325163049909719, "variant": "geom_ends"}, {"T": 9000, "mean_regret": 360.1905435641182, "n_mc": 24, "se": 7.322656719843079, "variant": "exact"}, {"T": 9000, "mean_regret": 417.44428991160413, "n_mc": 24, "se": 8.19194052672642, "variant": "geom_ends"}], "scope": "independent finite bridge; not a replacement for the literal 5,000-MC source run", "seed": 9171}

````
