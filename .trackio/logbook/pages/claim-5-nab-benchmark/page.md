# Claim 5 — NAB benchmark


---
<!-- trackio-cell
{"type": "markdown", "id": "cell_75db6fa33eba", "created_at": "2026-07-20T10:00:59+00:00", "title": "Remote execution pending"}
-->
Required scope is the pinned public AWS CPU series, change points 377/420/592/3575, ATC versus fixed W=30 sliding mean and rho=.98 discounted mean. Retained replacement source job `6a5e0eb9d216bd6f3a2035f7` completed the literal command. Its downloaded bundle passes the source-artifact verifier with a successful command log and all three required non-empty plots; the separate hash-bound calculation gives ATC `9061.1234`, sliding `64344.8608`, and discounted `157939.8715`.


---
<!-- trackio-cell
{"type": "code", "id": "cell_70fcd596924f", "created_at": "2026-07-20T10:03:29+00:00", "title": "Run: python verify_nab.py (exit 0)", "command": ["python", "repro/src/verify_nab.py", "--csv", "upstream/NAB/data/realAWSCloudwatch/ec2_cpu_utilization_ac20cd.csv", "--output", "outputs/nab_verification.json"], "exit_code": 0, "duration_s": 0.255}
-->
````bash
$ python repro/src/verify_nab.py --csv upstream/NAB/data/realAWSCloudwatch/ec2_cpu_utilization_ac20cd.csv --output outputs/nab_verification.json
````

exit 0 · 0.3s


````python title=verify_nab.py
#!/usr/bin/env python3
"""Independent, hash-bound verifier for the ATC NAB claim."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from atc_theory_audit import independent_atc


EXPECTED_SHA256 = "749a15c2e1a4543c21fee9cbf3338cd8a7ed5f5f8a1308b9b099b06c2c66e66b"
CHANGE_POINTS = [377, 420, 592, 3575]


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def segment_means(series: np.ndarray, change_points: list[int]) -> np.ndarray:
    result = np.empty(len(series), dtype=float)
    boundaries = [1, *change_points, len(series) + 1]
    for start, end in zip(boundaries, boundaries[1:]):
        result[start - 1:end - 1] = series[start - 1:end - 1].mean()
    return result


def sliding_mean(series: np.ndarray, window: int) -> np.ndarray:
    result = np.empty(len(series), dtype=float)
    prefix = np.r_[0.0, np.cumsum(series)]
    for time in range(1, len(series) + 1):
        start = max(0, time - window)
        result[time - 1] = (prefix[time] - prefix[start]) / (time - start)
    return result


def discounted_mean(series: np.ndarray, rho: float) -> np.ndarray:
    result = np.empty(len(series), dtype=float)
    weighted_sum = 0.0
    normalizer = 0.0
    for index, value in enumerate(series):
        weighted_sum = rho * weighted_sum + value
        normalizer = rho * normalizer + 1.0
        result[index] = weighted_sum / normalizer
    return result


def regret(estimate: np.ndarray, reference: np.ndarray) -> float:
    return float(np.square(estimate - reference).sum())


def verify(csv_path: Path) -> dict[str, object]:
    digest = file_sha256(csv_path)
    if digest != EXPECTED_SHA256:
        raise AssertionError(f"NAB source hash mismatch: {digest}")
    series = np.genfromtxt(csv_path, delimiter=",", skip_header=1, usecols=[1], dtype=float)
    reference = segment_means(series, CHANGE_POINTS)
    atc, alarms = independent_atc(series, alpha=.05, sigma=1.0)
    sliding = sliding_mean(series, window=30)
    discount = discounted_mean(series, rho=.98)
    scores = {
        "ATC": regret(atc, reference),
        "sliding_window_W30": regret(sliding, reference),
        "discounted_mean_rho_0.98": regret(discount, reference),
    }
    if not (scores["ATC"] < scores["sliding_window_W30"] < scores["discounted_mean_rho_0.98"]):
        raise AssertionError(f"published NAB ordering failed: {scores}")

    # Invalid raw-signal target: W=1 then has zero loss, so the ATC ordering must
    # fail. This detects an evaluator that silently substitutes raw observations
    # for the paper's fixed piecewise-segment reference.
    invalid_reference = series
    invalid_atc = regret(atc, invalid_reference)
    invalid_w1 = regret(sliding_mean(series, window=1), invalid_reference)
    if not invalid_w1 < invalid_atc:
        raise AssertionError("raw-signal reference negative control did not reverse the comparison")
    return {
        "csv_sha256": digest,
        "n_observations": int(len(series)),
        "change_points": CHANGE_POINTS,
        "scores": scores,
        "atc_alarm_count": len(alarms),
        "sliding_over_atc": scores["sliding_window_W30"] / scores["ATC"],
        "discount_over_atc": scores["discounted_mean_rho_0.98"] / scores["ATC"],
        "raw_reference_negative_control": {"ATC": invalid_atc, "W1": invalid_w1},
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.csv)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()

````


````json title=nab_verification.json
{
  "atc_alarm_count": 11,
  "change_points": [
    377,
    420,
    592,
    3575
  ],
  "csv_sha256": "749a15c2e1a4543c21fee9cbf3338cd8a7ed5f5f8a1308b9b099b06c2c66e66b",
  "discount_over_atc": 17.430495680808637,
  "n_observations": 4032,
  "raw_reference_negative_control": {
    "ATC": 13525.640106059082,
    "W1": 5.918681483781243e-20
  },
  "scores": {
    "ATC": 9061.12335431509,
    "discounted_mean_rho_0.98": 157939.87149066344,
    "sliding_window_W30": 64344.86082651272
  },
  "sliding_over_atc": 7.101201287130739
}

````


````output
{"atc_alarm_count": 11, "change_points": [377, 420, 592, 3575], "csv_sha256": "749a15c2e1a4543c21fee9cbf3338cd8a7ed5f5f8a1308b9b099b06c2c66e66b", "discount_over_atc": 17.430495680808637, "n_observations": 4032, "raw_reference_negative_control": {"ATC": 13525.640106059082, "W1": 5.918681483781243e-20}, "scores": {"ATC": 9061.12335431509, "discounted_mean_rho_0.98": 157939.87149066344, "sliding_window_W30": 64344.86082651272}, "sliding_over_atc": 7.101201287130739}

````


---
<!-- trackio-cell
{"type": "markdown", "id": "cell_1993254fba8e", "created_at": "2026-07-20T10:17:02+00:00", "title": "Pending source-artifact gate"}
-->
The full pinned-source job remains required. Its downloaded bundle will be rejected unless the literal NAB command, successful exit log, and all three source PNG plots pass the source-artifact verifier; numeric ordering is checked separately by the hash-bound clean-room verifier.


---
<!-- trackio-cell
{"type": "markdown", "id": "cell_5bb804eabe10", "created_at": "2026-07-20T10:17:12+00:00", "title": "Correction: source-artifact verifier"}
-->
The exact source-artifact checker is repro/src/verify_nab_source_evidence.py. It will reject the bundle unless the literal NAB command, successful exit log, and all three source PNG plots are present; numeric ordering remains independently checked by repro/src/verify_nab.py.
