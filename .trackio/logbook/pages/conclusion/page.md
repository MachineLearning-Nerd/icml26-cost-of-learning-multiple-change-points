# Conclusion


---
<!-- trackio-cell
{"type": "markdown", "id": "cell_7937a09c79af", "created_at": "2026-07-20T10:01:01+00:00", "title": "Status", "pinned": true, "pinned_at": "2026-07-20T10:01:02+00:00"}
-->
FULL FIVE-CLAIM / TEN-POINT LOCAL GATE PASSED. The retained source job
`6a5e0eb9d216bd6f3a2035f7` executed the pinned
`gafnito/cost-of-learning-multiple-change-points@dec89de28ab566f407b9ead6a4797cee221d5bcc`
commands and uploaded a hash-checked eight-file artifact bundle. The literal
Figure-3 result has all 12 rows at `n_mc=5000` and six horizons: exact slope
`54.6253`, `R²=.9945`; efficient slope `65.7079`, `R²=.9981`. The literal NAB
source log completed and its three source plots validate. A separately retained
clean-room full-scale bundle and independent NAB arithmetic corroborate the
result; C1--C3 retain their finite proof-structure checks. The source release
reconstructs commands post hoc; that provenance limitation is disclosed here.

The final local suite is `10 passed`. Public GitHub handoff and canonical queue
enqueue remain the only steps after this conclusion.

FULL_GATE_READY: xQLcklRDfM


---
<!-- trackio-cell
{"type": "code", "id": "cell_5267ba5f39bc", "created_at": "2026-07-20T16:08:34+00:00", "title": "Run: python verify_full_source_bundle.py (exit 0)", "command": ["python", "repro/src/verify_full_source_bundle.py", "--root", "outputs/source_full_scale", "--manifest", "outputs/source_full_scale/manifest.json", "--output", "outputs/source_full_bundle_verification.json"], "exit_code": 0, "duration_s": 0.116}
-->
````bash
$ python repro/src/verify_full_source_bundle.py --root outputs/source_full_scale --manifest outputs/source_full_scale/manifest.json --output outputs/source_full_bundle_verification.json
````

exit 0 · 0.1s


````python title=verify_full_source_bundle.py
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

````


````json title=manifest.json
{
  "commands": {
    "figure3": "python icml/ATC.py --algos exact geom_ends --geom-base 2.0 --n-mc 5000 --T-list 600 1200 2400 4800 7000 9000 --scenario md --seed 123",
    "nab": "python icml/atc_nab_run.py --csv-path NAB/data/realAWSCloudwatch/ec2_cpu_utilization_ac20cd.csv --algos exact sliding discount --window 30 --window-formula fixed --discount 0.98 --discount-formula fixed --cp-list 377 420 592 3575 --plot-regret --plot-cp --plot-means --no-alarms"
  },
  "files": [
    {
      "bytes": 129170,
      "path": "fig3/regret_vs_logT_md.png",
      "sha256": "5a503e5baeaf645b122aac70219d7d007a7347148bdd0822d174ab0c674614fb"
    },
    {
      "bytes": 680,
      "path": "logs/checkout.log",
      "sha256": "9af75d9722acc6c1d96e04c8993deebed2184646e4f4b2a6238859c0bf6b62f1"
    },
    {
      "bytes": 63,
      "path": "logs/clone.log",
      "sha256": "a0df271f3504593df78c426f9bb81fd66e2dfef652fa0f7ba1e102d683ee16d5"
    },
    {
      "bytes": 2520,
      "path": "logs/figure3_full_source.log",
      "sha256": "6a9dcada6d216d13f78bcc694ac3f69b784cde79fabc27e1bd4eda6670221d99"
    },
    {
      "bytes": 321,
      "path": "logs/nab_full_source.log",
      "sha256": "80a9e210bfc011d6c533fee2e55884d2016ab29a50df99741633a96d9a4d5786"
    },
    {
      "bytes": 105279,
      "path": "nab/atc_alarms_ec2_cpu_utilization_ac20cd_exact.png",
      "sha256": "bc3288b8e0c66b49d3e1df1b04414d506e54311445998b13474a2f3525b7d54c"
    },
    {
      "bytes": 78942,
      "path": "nab/regret_ec2_cpu_utilization_ac20cd_exact.png",
      "sha256": "5ea2ac98e76678ffe48cf827be15c4b9bb0e626fbbad259b1c1f29af42784b92"
    },
    {
      "bytes": 165166,
      "path": "nab/stacked_ec2_cpu_utilization_ac20cd_exact.png",
      "sha256": "6c03d33bc22000c4767df148a0f7dbbe2971b0f1adce1c5b942a1326c0e45eb5"
    }
  ],
  "paper_openreview_id": "xQLcklRDfM",
  "python": "3.12.12 (main, Feb  3 2026, 05:51:02) [GCC 12.2.0]",
  "source_repository": "https://github.com/gafnito/cost-of-learning-multiple-change-points",
  "source_revision": "dec89de28ab566f407b9ead6a4797cee221d5bcc"
}

````


````json title=source_full_bundle_verification.json
{
  "figure3": {
    "fits": {
      "ATC algorithm": {
        "intercept": -122.37606402253573,
        "r2": 0.994525936640132,
        "rows": [
          {
            "T": 600,
            "label": "ATC algorithm",
            "mean": 223.884,
            "se": 0.394
          },
          {
            "T": 1200,
            "label": "ATC algorithm",
            "mean": 263.829,
            "se": 0.43
          },
          {
            "T": 2400,
            "label": "ATC algorithm",
            "mean": 309.615,
            "se": 0.465
          },
          {
            "T": 4800,
            "label": "ATC algorithm",
            "mean": 343.859,
            "se": 0.508
          },
          {
            "T": 7000,
            "label": "ATC algorithm",
            "mean": 360.267,
            "se": 0.525
          },
          {
            "T": 9000,
            "label": "ATC algorithm",
            "mean": 370.203,
            "se": 0.528
          }
        ],
        "slope": 54.62529907368536
      },
      "Efficient ATC": {
        "intercept": -172.20433099390846,
        "r2": 0.998092065931911,
        "rows": [
          {
            "T": 600,
            "label": "Efficient ATC",
            "mean": 247.635,
            "se": 0.477
          },
          {
            "T": 1200,
            "label": "Efficient ATC",
            "mean": 291.091,
            "se": 0.501
          },
          {
            "T": 2400,
            "label": "Efficient ATC",
            "mean": 342.55,
            "se": 0.547
          },
          {
            "T": 4800,
            "label": "Efficient ATC",
            "mean": 387.674,
            "se": 0.58
          },
          {
            "T": 7000,
            "label": "Efficient ATC",
            "mean": 410.674,
            "se": 0.607
          },
          {
            "T": 9000,
            "label": "Efficient ATC",
            "mean": 421.762,
            "se": 0.599
          }
        ],
        "slope": 65.70790811991458
      }
    },
    "manifest_source_revision": "dec89de28ab566f407b9ead6a4797cee221d5bcc",
    "n_rows": 12
  },
  "manifest": {
    "verified_files": 8
  },
  "nab_source": {
    "manifest_source_revision": "dec89de28ab566f407b9ead6a4797cee221d5bcc",
    "plots": {
      "nab/atc_alarms_ec2_cpu_utilization_ac20cd_exact.png": {
        "bytes": 105279,
        "dimensions": [
          2000,
          800
        ]
      },
      "nab/regret_ec2_cpu_utilization_ac20cd_exact.png": {
        "bytes": 78942,
        "dimensions": [
          2000,
          800
        ]
      },
      "nab/stacked_ec2_cpu_utilization_ac20cd_exact.png": {
        "bytes": 165166,
        "dimensions": [
          2000,
          1400
        ]
      }
    },
    "required_plot_count": 3,
    "source_log_completed": true
  }
}

````


````output
{"figure3": {"fits": {"ATC algorithm": {"intercept": -122.37606402253573, "r2": 0.994525936640132, "rows": [{"T": 600, "label": "ATC algorithm", "mean": 223.884, "se": 0.394}, {"T": 1200, "label": "ATC algorithm", "mean": 263.829, "se": 0.43}, {"T": 2400, "label": "ATC algorithm", "mean": 309.615, "se": 0.465}, {"T": 4800, "label": "ATC algorithm", "mean": 343.859, "se": 0.508}, {"T": 7000, "label": "ATC algorithm", "mean": 360.267, "se": 0.525}, {"T": 9000, "label": "ATC algorithm", "mean": 370.203, "se": 0.528}], "slope": 54.62529907368536}, "Efficient ATC": {"intercept": -172.20433099390846, "r2": 0.998092065931911, "rows": [{"T": 600, "label": "Efficient ATC", "mean": 247.635, "se": 0.477}, {"T": 1200, "label": "Efficient ATC", "mean": 291.091, "se": 0.501}, {"T": 2400, "label": "Efficient ATC", "mean": 342.55, "se": 0.547}, {"T": 4800, "label": "Efficient ATC", "mean": 387.674, "se": 0.58}, {"T": 7000, "label": "Efficient ATC", "mean": 410.674, "se": 0.607}, {"T": 9000, "label": "Efficient ATC", "mean": 421.762, "se": 0.599}], "slope": 65.70790811991458}}, "manifest_source_revision": "dec89de28ab566f407b9ead6a4797cee221d5bcc", "n_rows": 12}, "manifest": {"verified_files": 8}, "nab_source": {"manifest_source_revision": "dec89de28ab566f407b9ead6a4797cee221d5bcc", "plots": {"nab/atc_alarms_ec2_cpu_utilization_ac20cd_exact.png": {"bytes": 105279, "dimensions": [2000, 800]}, "nab/regret_ec2_cpu_utilization_ac20cd_exact.png": {"bytes": 78942, "dimensions": [2000, 800]}, "nab/stacked_ec2_cpu_utilization_ac20cd_exact.png": {"bytes": 165166, "dimensions": [2000, 1400]}}, "required_plot_count": 3, "source_log_completed": true}}

````
