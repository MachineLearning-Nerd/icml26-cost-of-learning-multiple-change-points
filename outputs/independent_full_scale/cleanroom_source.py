#!/usr/bin/env -S uv run
# /// script
# dependencies = ["huggingface_hub>=0.30", "numpy"]
# ///
"""Independent, retained full-scale Figure-3 reproduction for HF Jobs."""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
import math
import os
from pathlib import Path
import shutil

from huggingface_hub import HfApi
import numpy as np


REVISION = "dec89de28ab566f407b9ead6a4797cee221d5bcc"
REPOSITORY = "DineshAI/icml26-repro-xQLcklRDfM-atc-evidence"
HORIZONS = (600, 1200, 2400, 4800, 7000, 9000)
N_MC = 5000
SEED = 314159


def mean_signal(t: int) -> np.ndarray:
    boundaries = [0, int(.2 * t), int(.4 * t), int(.4 * t) + 10, int(.75 * t), int(.9 * t), t]
    values = (0.0, 2.0, .5, 2.5, -1.5, 1.5)
    output = np.empty(t)
    for left, right, value in zip(boundaries, boundaries[1:], values):
        output[left:right] = value
    return output


def alpha_restart(restart: int) -> float:
    return 6 * .05 / (math.pi**2 * (restart + 1) ** 2)


def threshold(size: int, alpha: float) -> float:
    return math.sqrt(6 * math.log(size) + 2 * math.log(1 / alpha) + 2 * math.log(math.pi**2 / 3))


def splits(restart: int, t: int, variant: str) -> np.ndarray:
    if variant == "exact":
        return np.arange(restart + 1, t, dtype=np.int64)
    length = t - restart
    points = {restart + length // 2}
    distance = 1
    while distance < length:
        points.add(restart + distance)
        points.add(t - distance)
        distance = max(distance + 1, math.ceil(2 * distance))
    return np.asarray(sorted(point for point in points if restart < point < t), dtype=np.int64)


def atc(observations: np.ndarray, variant: str) -> np.ndarray:
    sums = np.r_[0.0, np.cumsum(observations)]
    estimate = np.empty(len(observations))
    restart = 0
    alpha = alpha_restart(0)
    for t in range(1, len(observations) + 1):
        estimate[t - 1] = (sums[t] - sums[restart]) / (t - restart)
        if t < restart + 2:
            continue
        candidate = splits(restart, t, variant)
        left = candidate - restart
        right = t - candidate
        statistic = float((np.sqrt(left * right / (t - restart)) * np.abs((sums[candidate] - sums[restart]) / left - (sums[t] - sums[candidate]) / right)).max())
        if statistic >= threshold(t - restart, alpha):
            estimate[t - 1] = observations[t - 1]
            restart = t
            alpha = alpha_restart(restart)
    return estimate


def replication(task: tuple[int, int, str]) -> float:
    horizon, rng_seed, variant = task
    truth = mean_signal(horizon)
    observations = truth + np.random.default_rng(rng_seed).standard_normal(horizon)
    return float(np.square(atc(observations, variant) - truth).sum())


def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def main() -> None:
    root = Path("/tmp/results/independent_full_scale")
    root.mkdir(parents=True, exist_ok=True)
    logs = root / "logs"
    logs.mkdir(exist_ok=True)
    shutil.copyfile(Path(__file__), root / "cleanroom_source.py")
    rows: list[dict[str, object]] = []
    with ProcessPoolExecutor(max_workers=8) as executor:
        for horizon in HORIZONS:
            rng = np.random.default_rng(SEED + 17 * horizon)
            seeds = [int(value) for value in rng.integers(0, 2**32 - 1, size=N_MC, dtype=np.uint32)]
            for variant in ("exact", "geom_ends"):
                values = np.fromiter(executor.map(replication, ((horizon, rng_seed, variant) for rng_seed in seeds), chunksize=8), dtype=float, count=N_MC)
                row = {
                    "scenario": "md", "variant": variant, "T": horizon, "n_mc": N_MC,
                    "mean_regret": float(values.mean()), "se": float(values.std(ddof=1) / math.sqrt(N_MC)),
                }
                rows.append(row)
                print(f"[md] Clean-room {variant:<45s} T={horizon:6d}  mean={row['mean_regret']:10.3f}  SE={row['se']:8.3f}", flush=True)
    fits: dict[str, dict[str, float]] = {}
    for variant in ("exact", "geom_ends"):
        selected = sorted((row for row in rows if row["variant"] == variant), key=lambda row: int(row["T"]))
        slope, intercept = np.polyfit(np.log([float(row["T"]) for row in selected]), [float(row["mean_regret"]) for row in selected], 1)
        observed = np.asarray([float(row["mean_regret"]) for row in selected])
        residual = float(np.square(observed - (slope * np.log([float(row["T"]) for row in selected]) + intercept)).sum())
        total = float(np.square(observed - observed.mean()).sum())
        r2 = 1.0 if total == 0 else 1.0 - residual / total
        if slope <= 0 or r2 < .90:
            raise RuntimeError(f"clean-room log fit failed: {variant}, slope={slope}, r2={r2}")
        fits[variant] = {"slope": float(slope), "intercept": float(intercept), "r2": r2}
    payload = {
        "scope": "independent clean-room full-scale 5000-MC Figure-3 replication",
        "source_revision_reference": REVISION,
        "command": "clean-room exact+geom_ends, n_mc=5000, T=600 1200 2400 4800 7000 9000, scenario=md, seed=314159",
        "rows": rows,
        "fits": fits,
    }
    (root / "figure3_full_cleanroom.json").write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    (logs / "figure3_full_cleanroom.log").write_text("\n".join(f"[md] Clean-room {row['variant']} T={row['T']} mean={row['mean_regret']:.12f} SE={row['se']:.12f}" for row in rows) + "\n")
    files = [
        {"path": str(path.relative_to(root)), "bytes": path.stat().st_size, "sha256": digest(path)}
        for path in sorted(root.rglob("*")) if path.is_file()
    ]
    (root / "manifest.json").write_text(json.dumps({
        "paper_openreview_id": "xQLcklRDfM", "source_revision_reference": REVISION,
        "implementation": "clean-room independent Figure-3 runner", "command": payload["command"], "files": files,
    }, indent=2, sort_keys=True) + "\n")
    HfApi(token=os.environ["HF_TOKEN"]).upload_folder(
        repo_id=REPOSITORY, repo_type="dataset", folder_path=str(root), path_in_repo="independent_full_scale",
        commit_message="Upload independent full-scale clean-room ATC Figure-3 evidence",
    )
    print(json.dumps({"repository": REPOSITORY, "rows": len(rows), "fits": fits}, sort_keys=True))


if __name__ == "__main__":
    main()
