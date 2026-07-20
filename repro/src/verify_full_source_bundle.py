#!/usr/bin/env python3
"""Atomically verify every required artifact from the full pinned source job."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import verify_figure3_evidence
import verify_manifest
import verify_nab_source_evidence


def verify(root: Path, manifest: Path) -> dict[str, object]:
    return {
        "manifest": verify_manifest.verify(root, manifest),
        "figure3": verify_figure3_evidence.verify(root / "logs/figure3_full_source.log", manifest),
        "nab_source": verify_nab_source_evidence.verify(root, manifest),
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
