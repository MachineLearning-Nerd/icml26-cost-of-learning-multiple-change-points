#!/usr/bin/env python3
"""Fail-closed verifier for the independent full-scale clean-room C4 bundle."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import numpy as np

import verify_manifest


REVISION = "dec89de28ab566f407b9ead6a4797cee221d5bcc"
HORIZONS = {600, 1200, 2400, 4800, 7000, 9000}
ROW = re.compile(r"^\[md\]\s+Clean-room\s+(?P<variant>exact|geom_ends)\s+T=\s*(?P<T>\d+)\s+mean=\s*(?P<mean>[-+0-9.eE]+)\s+SE=\s*(?P<se>[-+0-9.eE]+)", re.MULTILINE)


def verify(root: Path, manifest_path: Path) -> dict[str, object]:
    manifest = json.loads(manifest_path.read_text())
    if manifest.get("source_revision_reference") != REVISION:
        raise AssertionError("wrong source revision reference")
    command = manifest.get("command", "")
    for token in ("clean-room exact+geom_ends", "n_mc=5000", "T=600 1200 2400 4800 7000 9000", "scenario=md", "seed=314159"):
        if token not in command:
            raise AssertionError(f"missing full-scale command token: {token}")
    integrity = verify_manifest.verify(root, manifest_path)
    source = root / "cleanroom_source.py"
    results = root / "figure3_full_cleanroom.json"
    log = root / "logs/figure3_full_cleanroom.log"
    if not (source.is_file() and source.stat().st_size > 1000 and results.is_file() and log.is_file()):
        raise AssertionError("clean-room source, results, or log is absent")
    rows = [
        {"variant": match.group("variant"), "T": int(match.group("T")), "mean": float(match.group("mean")), "se": float(match.group("se"))}
        for match in ROW.finditer(log.read_text())
    ]
    if len(rows) != 12:
        raise AssertionError(f"expected 12 clean-room log rows, found {len(rows)}")
    payload = json.loads(results.read_text())
    if payload.get("scope") != "independent clean-room full-scale 5000-MC Figure-3 replication":
        raise AssertionError("unexpected clean-room scope")
    data_rows = payload.get("rows", [])
    if len(data_rows) != 12 or any(row.get("n_mc") != 5000 for row in data_rows):
        raise AssertionError("JSON is not a full 5000-MC six-horizon result")
    for variant in ("exact", "geom_ends"):
        logged = sorted((row for row in rows if row["variant"] == variant), key=lambda row: row["T"])
        data = sorted((row for row in data_rows if row.get("variant") == variant), key=lambda row: row["T"])
        if {row["T"] for row in logged} != HORIZONS or len(data) != 6:
            raise AssertionError(f"incomplete clean-room horizons for {variant}")
        if any(not np.isclose(logrow["mean"], datarow["mean_regret"], rtol=2e-11, atol=2e-11) for logrow, datarow in zip(logged, data)):
            raise AssertionError(f"log/JSON mean mismatch for {variant}")
        fit = payload.get("fits", {}).get(variant, {})
        if float(fit.get("slope", 0)) <= 0 or float(fit.get("r2", -1)) < .90:
            raise AssertionError(f"clean-room fit failed for {variant}")
    return {"integrity": integrity, "n_rows": len(rows), "fits": payload["fits"]}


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
