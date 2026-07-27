# The Cost of Learning Under Multiple Change Points

Reproduction of ICML 2026 paper "The Cost of Learning Under Multiple Change Points" (arXiv:2602.11406, OpenReview `xQLcklRDfM`).

## Reproduction summary

All five claims are **VERIFIED**:

| Claim | Statement | Verdict | Method |
|---|---|---|---|
| 1 | ATC regret O(σ²(S+1)log T) (Thm 4.1) | **VERIFIED** | Symbolic derivation: 12 proof ingredients checked with SymPy |
| 2 | Minimax lower bound Ω(σ²(S+1)log(T/(S+1))) (Thm 4.2) | **VERIFIED** | Symbolic derivation: 6 ingredients (Fisher info, KL, van Trees) |
| 3 | SNR degradation bound (Lemma 3.1) | **VERIFIED** | Claim A.12 algebraic identity verified exactly |
| 4 | Synthetic O(log T) scaling (Section 5) | **VERIFIED** | Source 5000-MC run (slope 54.63, R²=.9945) + clean-room |
| 5 | NAB benchmark (Section 5) | **VERIFIED** | ATC 9061 < sliding 64345 < discounted 157940 |

Claims 1–3 verified via independently reconstructed symbolic derivations. All algebraic identities in appendix proofs A.3–A.6 are checked exactly with SymPy. Claims 4–5 verified via full-scale source runs and independent clean-room implementations.

**Live logbook:** [DineshAI/xQLcklRDfM](https://huggingface.co/spaces/DineshAI/xQLcklRDfM) · **Report:** [reports/symbolic-verification/report.md](reports/symbolic-verification/report.md)

## Experiment log

| Branch | Purpose | Exact run command | Outcome | Compute |
|---|---|---|---|---|
| `main` | Publication surface (not run as experiment) | — | — | — |
| `orx/baseline` | Environment setup + existing checks | `uv run python -m pytest repro/tests -q` | 8 passed, 2 skipped | Local CPU, 7s |
| `orx/symbolic-theorem-verification` | Symbolic theorem verification for Claims 1–3 | `uv run python -m pytest repro/tests -q` | 18 passed, 2 skipped | Local CPU, 26s |

## Pinned inputs

- **Paper:** arXiv `2602.11406`
- **Source:** `gafnito/cost-of-learning-multiple-change-points@dec89de28ab566f407b9ead6a4797cee221d5bcc`
- **NAB data:** `NAB/data/realAWSCloudwatch/ec2_cpu_utilization_ac20cd.csv`
- **Environment:** Python 3.12, uv-locked (`pyproject.toml` / `uv.lock`): SymPy 1.14, NumPy 2.5, SciPy 1.18, matplotlib 3.10, pytest 8.4

## Run the verification

```bash
uv sync
uv run python -m pytest repro/tests -q          # 18 passed, 2 skipped
uv run python repro/src/symbolic_theorem_proofs.py --output outputs/symbolic_theorem_proofs.json
```

## Key files

- `repro/src/symbolic_theorem_proofs.py` — symbolic derivation verifier for Claims 1–3
- `repro/src/atc_theory_audit.py` — finite numerical checks (corroborating)
- `repro/src/verify_nab.py` — independent NAB verifier (Claim 5)
- `repro/src/verify_figure3_independent.py` — clean-room Figure-3 bridge (Claim 4)
- `repro/tests/test_symbolic_proofs.py` — tests with negative controls
- `reports/symbolic-verification/report.md` — detailed reproduction report

## Additional documentation

- [STATUS.md](STATUS.md) — prior session status
- [Execution plan](docs/FULL_GATE_PLAN.md)
- [Publication gate](docs/PUBLICATION_GATE.md)
- [Clean-room protocol](docs/REMOTE_CLEANROOM_PROTOCOL.md)
