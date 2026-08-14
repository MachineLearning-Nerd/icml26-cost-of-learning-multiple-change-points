# Source manifest and citation

## Paper citation

```bibtex
@article{gafni2026cost,
  title={The Cost of Learning Under Multiple Change Points},
  author={Gafni, Tomer and Iyengar, Garud and Zeevi, Assaf},
  journal={arXiv preprint arXiv:2602.11406},
  year={2026},
  note={Accepted at ICML 2026}
}
```

Official paper page: [arXiv:2602.11406v2](https://arxiv.org/abs/2602.11406).

## Pinned source

```text
repository: https://github.com/gafnito/cost-of-learning-multiple-change-points
revision:   dec89de28ab566f407b9ead6a4797cee221d5bcc
submodule:  upstream
```

## Source-run bundle

Manifest: `outputs/source_full_scale/manifest.json`

| Path | SHA-256 |
| --- | --- |
| `fig3/regret_vs_logT_md.png` | `5a503e5baeaf645b122aac70219d7d007a7347148bdd0822d174ab0c674614fb` |
| `logs/checkout.log` | `9af75d9722acc6c1d96e04c8993deebed2184646e4f4b2a6238859c0bf6b62f1` |
| `logs/clone.log` | `a0df271f3504593df78c426f9bb81fd66e2dfef652fa0f7ba1e102d683ee16d5` |
| `logs/figure3_full_source.log` | `6a9dcada6d216d13f78bcc694ac3f69b784cde79fabc27e1bd4eda6670221d99` |
| `logs/nab_full_source.log` | `80a9e210bfc011d6c533fee2e55884d2016ab29a50df99741633a96d9a4d5786` |
| `nab/atc_alarms_ec2_cpu_utilization_ac20cd_exact.png` | `bc3288b8e0c66b49d3e1df1b04414d506e54311445998b13474a2f3525b7d54c` |
| `nab/regret_ec2_cpu_utilization_ac20cd_exact.png` | `5ea2ac98e76678ffe48cf827be15c4b9bb0e626fbbad259b1c1f29af42784b92` |
| `nab/stacked_ec2_cpu_utilization_ac20cd_exact.png` | `6c03d33bc22000c4767df148a0f7dbbe2971b0f1adce1c5b942a1326c0e45eb5` |

## Independent clean-room bundle

Manifest: `outputs/independent_full_scale/manifest.json`

| Path | SHA-256 |
| --- | --- |
| `cleanroom_source.py` | `aecacf8f343ed1057a8c93d6c6bb56b080dd9b19f359751d64634940af7febcb` |
| `figure3_full_cleanroom.json` | `b16e2b7aafef73b550138f59e5cfa8621285b1fd057796bb80e63e3825e85380` |
| `logs/figure3_full_cleanroom.log` | `ba491d444fef8639eb706925615d3680d85f926c1095a71a139abb9509937a69` |

## Data citation

The NAB input is the public Numenta Anomaly Benchmark AWS CPU-utilization series included by the pinned source workflow. Its checked SHA-256 is `749a15c2e1a4543c21fee9cbf3338cd8a7ed5f5f8a1308b9b099b06c2c66e66b`.
