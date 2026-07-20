#!/usr/bin/env -S uv run
# /// script
# dependencies = ["huggingface_hub>=0.30", "numpy", "matplotlib", "pillow"]
# ///
"""Run and retain the literal full-scale source reproduction on HF Jobs."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from huggingface_hub import HfApi


REVISION = "dec89de28ab566f407b9ead6a4797cee221d5bcc"
SOURCE_REPOSITORY = "https://github.com/gafnito/cost-of-learning-multiple-change-points"
EVIDENCE_REPOSITORY = "DineshAI/icml26-repro-xQLcklRDfM-atc-evidence"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def run_logged(name: str, command: list[str], *, cwd: Path | None, logs: Path) -> None:
    started = time.time()
    completed = subprocess.run(
        command,
        cwd=cwd,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        env={**os.environ, "MPLBACKEND": "Agg", "MPLCONFIGDIR": "/tmp/mpl", "PYTHONHASHSEED": "0"},
    )
    text = completed.stdout + f"\n[exit={completed.returncode}; elapsed_seconds={time.time() - started:.6f}]\n"
    (logs / f"{name}.log").write_text(text)
    print(text, flush=True)
    if completed.returncode:
        raise RuntimeError(f"{name} failed with exit {completed.returncode}")


def main() -> None:
    checkout = Path("/tmp/atc")
    output = Path("/tmp/results")
    logs, figure3, nab = output / "logs", output / "fig3", output / "nab"
    for directory in (logs, figure3, nab):
        directory.mkdir(parents=True, exist_ok=True)

    run_logged("clone", ["git", "clone", SOURCE_REPOSITORY, str(checkout)], cwd=None, logs=logs)
    run_logged("checkout", ["git", "checkout", REVISION], cwd=checkout, logs=logs)
    figure_command = [
        sys.executable, "icml/ATC.py", "--algos", "exact", "geom_ends", "--geom-base", "2.0",
        "--n-mc", "5000", "--T-list", "600", "1200", "2400", "4800", "7000", "9000",
        "--scenario", "md", "--seed", "123", "--out-dir", str(figure3),
    ]
    run_logged("figure3_full_source", figure_command, cwd=checkout, logs=logs)
    nab_command = [
        sys.executable, "icml/atc_nab_run.py",
        "--csv-path", "NAB/data/realAWSCloudwatch/ec2_cpu_utilization_ac20cd.csv",
        "--algos", "exact", "sliding", "discount", "--window", "30", "--window-formula", "fixed",
        "--discount", "0.98", "--discount-formula", "fixed", "--cp-list", "377", "420", "592", "3575",
        "--plot-regret", "--plot-cp", "--plot-means", "--out-dir", str(nab), "--no-alarms",
    ]
    run_logged("nab_full_source", nab_command, cwd=checkout, logs=logs)

    files = [
        {"path": str(path.relative_to(output)), "bytes": path.stat().st_size, "sha256": sha256(path)}
        for path in sorted(output.rglob("*")) if path.is_file()
    ]
    manifest = {
        "paper_openreview_id": "xQLcklRDfM",
        "source_repository": SOURCE_REPOSITORY,
        "source_revision": REVISION,
        "python": sys.version,
        "commands": {
            "figure3": "python icml/ATC.py --algos exact geom_ends --geom-base 2.0 --n-mc 5000 --T-list 600 1200 2400 4800 7000 9000 --scenario md --seed 123",
            "nab": "python icml/atc_nab_run.py --csv-path NAB/data/realAWSCloudwatch/ec2_cpu_utilization_ac20cd.csv --algos exact sliding discount --window 30 --window-formula fixed --discount 0.98 --discount-formula fixed --cp-list 377 420 592 3575 --plot-regret --plot-cp --plot-means --no-alarms",
        },
        "files": files,
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    HfApi(token=os.environ["HF_TOKEN"]).upload_folder(
        repo_id=EVIDENCE_REPOSITORY,
        repo_type="dataset",
        folder_path=str(output),
        path_in_repo="source_full_scale",
        commit_message="Upload full-scale ATC source execution evidence",
    )
    print(json.dumps({"evidence_repository": EVIDENCE_REPOSITORY, "uploaded_files": len(files)}, sort_keys=True))


if __name__ == "__main__":
    main()
