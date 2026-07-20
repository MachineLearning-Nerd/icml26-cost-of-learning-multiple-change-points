#!/usr/bin/env python3
"""Verify the SHA-256/size inventory emitted by the full-scale HF job."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def verify(root: Path, manifest_path: Path) -> dict[str, int]:
    manifest = json.loads(manifest_path.read_text())
    entries = manifest.get("files")
    if not isinstance(entries, list) or not entries:
        raise AssertionError("manifest contains no file inventory")
    verified = 0
    for entry in entries:
        relative = Path(entry["path"])
        if relative.is_absolute() or ".." in relative.parts:
            raise AssertionError(f"unsafe manifest path: {relative}")
        candidate = root / relative
        if not candidate.is_file():
            raise AssertionError(f"missing evidence file: {relative}")
        if candidate.stat().st_size != entry["bytes"]:
            raise AssertionError(f"size mismatch: {relative}")
        if sha256(candidate) != entry["sha256"]:
            raise AssertionError(f"sha256 mismatch: {relative}")
        verified += 1
    return {"verified_files": verified}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(verify(args.root, args.manifest), sort_keys=True))


if __name__ == "__main__":
    main()
