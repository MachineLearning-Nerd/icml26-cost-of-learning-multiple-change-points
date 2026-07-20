#!/usr/bin/env python3
"""Fail-closed provenance checker for the source-run NAB artifact set.

This is intentionally distinct from ``verify_nab.py``: the latter recomputes
the benchmark values independently, while this checker establishes that the
pinned released script ran its literal protocol and produced non-empty plots.
"""

from __future__ import annotations

import argparse
import json
import struct
from pathlib import Path


REVISION = "dec89de28ab566f407b9ead6a4797cee221d5bcc"
REQUIRED_COMMAND_TOKENS = (
    "icml/atc_nab_run.py",
    "--csv-path NAB/data/realAWSCloudwatch/ec2_cpu_utilization_ac20cd.csv",
    "--algos exact sliding discount",
    "--window 30",
    "--window-formula fixed",
    "--discount 0.98",
    "--discount-formula fixed",
    "--cp-list 377 420 592 3575",
    "--plot-regret",
    "--plot-cp",
    "--plot-means",
    "--no-alarms",
)
REQUIRED_PLOTS = (
    "nab/atc_alarms_ec2_cpu_utilization_ac20cd_exact.png",
    "nab/regret_ec2_cpu_utilization_ac20cd_exact.png",
    "nab/stacked_ec2_cpu_utilization_ac20cd_exact.png",
)
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def png_dimensions(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if len(data) < 24 or data[:8] != PNG_SIGNATURE or data[12:16] != b"IHDR":
        raise AssertionError(f"not a PNG with an IHDR header: {path}")
    width, height = struct.unpack(">II", data[16:24])
    if width < 100 or height < 100:
        raise AssertionError(f"implausibly small source plot: {path} ({width}x{height})")
    return width, height


def verify(root: Path, manifest_path: Path) -> dict[str, object]:
    manifest = json.loads(manifest_path.read_text())
    if manifest.get("source_revision") != REVISION:
        raise AssertionError("unexpected source revision")
    command = manifest.get("commands", {}).get("nab", "")
    missing = [token for token in REQUIRED_COMMAND_TOKENS if token not in command]
    if missing:
        raise AssertionError(f"NAB command is incomplete: {missing}")

    log = root / "logs/nab_full_source.log"
    if not log.is_file():
        raise AssertionError("source NAB log is missing")
    log_text = log.read_text()
    if "[exit=0; elapsed_seconds=" not in log_text:
        raise AssertionError("source NAB process did not complete successfully")
    plots = {}
    for relative in REQUIRED_PLOTS:
        path = root / relative
        if not path.is_file() or path.stat().st_size == 0:
            raise AssertionError(f"source NAB plot is missing or empty: {relative}")
        plots[relative] = {"bytes": path.stat().st_size, "dimensions": png_dimensions(path)}
    return {
        "manifest_source_revision": manifest["source_revision"],
        "required_plot_count": len(plots),
        "plots": plots,
        "source_log_completed": True,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.root, args.manifest)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
