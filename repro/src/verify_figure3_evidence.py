#!/usr/bin/env python3
"""Fail-closed verifier for the full-scale Figure-3 source log and manifest."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import numpy as np


HORIZONS = {600, 1200, 2400, 4800, 7000, 9000}
ROW = re.compile(
    r"^\[md\]\s+(?P<label>ATC algorithm|Efficient ATC)\s+T=\s*(?P<T>\d+)\s+"
    r"mean=\s*(?P<mean>[-+0-9.eE]+)\s+SE=\s*(?P<se>[-+0-9.eE]+)",
    flags=re.MULTILINE,
)


def source_command_is_full(manifest: dict) -> bool:
    command = manifest.get("commands", {}).get("figure3", "")
    required = ["--n-mc 5000", "--T-list 600 1200 2400 4800 7000 9000", "--algos exact geom_ends"]
    return all(token in command for token in required)


def verify(log_path: Path, manifest_path: Path) -> dict[str, object]:
    manifest = json.loads(manifest_path.read_text())
    if manifest.get("source_revision") != "dec89de28ab566f407b9ead6a4797cee221d5bcc":
        raise AssertionError("unexpected source revision")
    if not source_command_is_full(manifest):
        raise AssertionError("manifest does not describe the literal full Figure-3 command")
    rows = []
    for match in ROW.finditer(log_path.read_text()):
        row = {"label": match.group("label"), "T": int(match.group("T")), "mean": float(match.group("mean")), "se": float(match.group("se"))}
        if row["se"] < 0 or not np.isfinite(row["mean"]):
            raise AssertionError("invalid Figure-3 statistic")
        rows.append(row)
    if len(rows) != 12:
        raise AssertionError(f"expected twelve exact/efficient rows, found {len(rows)}")
    by_label: dict[str, list[dict]] = {"ATC algorithm": [], "Efficient ATC": []}
    for row in rows:
        by_label[row["label"]].append(row)
    fits = {}
    for label, subset in by_label.items():
        if {row["T"] for row in subset} != HORIZONS or len(subset) != 6:
            raise AssertionError(f"missing or duplicate horizons for {label}")
        subset.sort(key=lambda row: row["T"])
        x = np.log([row["T"] for row in subset])
        y = np.asarray([row["mean"] for row in subset])
        slope, intercept = np.polyfit(x, y, 1)
        residual = float(np.square(y - (slope * x + intercept)).sum())
        total = float(np.square(y - y.mean()).sum())
        r2 = 1.0 if total == 0 else 1.0 - residual / total
        fits[label] = {"slope": float(slope), "intercept": float(intercept), "r2": r2, "rows": subset}
        if slope <= 0 or r2 < .90:
            raise AssertionError(f"full-scale log-T fit failed for {label}: slope={slope}, r2={r2}")
    return {"manifest_source_revision": manifest["source_revision"], "fits": fits, "n_rows": len(rows)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--log", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.log, args.manifest)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
