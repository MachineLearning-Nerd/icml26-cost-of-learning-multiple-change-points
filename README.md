# ICML 2026 — The Cost of Learning Under Multiple Change Points

This repository contains a source-anchored and clean-room reproduction audit for [*The Cost of Learning Under Multiple Change Points*](https://arxiv.org/abs/2602.11406) by Tomer Gafni, Garud Iyengar, and Assaf Zeevi.

## Release status

The evidence-release gate **PASSED**. All five claims have `VERIFIED_SCOPED` status. The strict paper-level gate remains **NOT_READY** because the finite theorem-side checks do not replace universal proofs, and the empirical command provenance is reconstructed from the pinned source, paper, and released figures rather than an author-provided reproduction package.

`VERIFIED_SCOPED` means that the declared audit contract and its recorded controls pass. It does not claim that a finite simulation proves a universal theorem or that this repository is the authors' implementation.

| Claim | Paper statement | Status | Claim producer and evidence |
| --- | --- | --- | --- |
| C1 | ATC regret upper bound, Theorem 4.1 | **VERIFIED_SCOPED** | `repro/src/symbolic_theorem_proofs.py::verify_claim1_symbolic` and `repro/src/atc_theory_audit.py::c1_audit`; symbolic proof ingredients, alpha-budget checks, fixed-restart controls, and finite ATC cells in `outputs/theory_audit.json` |
| C2 | Minimax lower bound, Theorem 4.2 | **VERIFIED_SCOPED** | `repro/src/symbolic_theorem_proofs.py::verify_claim2_symbolic` and `repro/src/atc_theory_audit.py::c2_audit`; Fisher-information, KL, harmonic, equal-partition, and rate-cell checks in `outputs/theory_audit.json` |
| C3 | SNR degradation bound, Lemma 3.1 | **VERIFIED_SCOPED** | `repro/src/symbolic_theorem_proofs.py::verify_claim3_symbolic` and `repro/src/atc_theory_audit.py::c3_audit`; exact completing-the-square algebra, 50,000 random cells, conditioning checks, and a wrong-mixture negative control |
| C4 | Synthetic `O(log T)` scaling, Section 5 | **VERIFIED_SCOPED** | Pinned-source bundle plus clean-room runner; six horizons, 5,000 Monte Carlo replications per horizon, exact and geometric-end ATC, and positive log-horizon fits in `outputs/source_full_bundle_verification.json` and `outputs/cleanroom_full_verification.json` |
| C5 | NAB benchmark, Section 5 | **VERIFIED_SCOPED** | Pinned-source logs/plots plus `repro/src/verify_nab.py`; fixed change points, hash-pinned AWS CPU data, independent ATC/sliding/discounted comparison, and raw-observation negative control in `outputs/nab_verification.json` |

## What the claims produce

The evidence path is:

```text
paper + pinned source revision
  → independent theorem/protocol implementations
  → symbolic, finite, source-bundle, and clean-room checks
  → JSON artifacts + SHA-256 manifests
  → fail-closed publication gate
```

The decisive recorded values are:

- C1: maximum finite unit-constant ratio `1.81410`; fixed-restart failure rates `.00035`, `.00070`, and `0.0` remain below their tested `alpha_r` budgets; a weakened `0.25×` threshold fails as a negative control.
- C2: exhaustive integer partitions for `T=4..16` and up to five segments agree with the equal-partition maximizer; the minimum recorded rate-cell ratio is `.69702`.
- C3: 50,000 random SNR cells pass; the wrong-mixture control fails in 1,369 cells; 1,000 fixed-restart samples satisfy the recorded conditioning check.
- C4: the literal source bundle contains 12 rows and fits `R²=.9945` for ATC and `.9981` for Efficient ATC. The independent 5,000-replication clean-room bundle gives `R²=.9942` and `.9983`.
- C5: the independent audit records ATC cumulative squared error `9,061.1234`, compared with `64,344.8608` for sliding-window `W=30` and `157,939.8715` for discounted mean `ρ=.98`.

## Branch map

The final repository keeps the historical experiment lines but removes the `orx/` namespace:

| Final branch | Former branch | Purpose | Recorded tip |
| --- | --- | --- | --- |
| `main` | `main` | Canonical publication surface, evidence bundle, and release metadata | final handoff |
| `baseline/environment-and-existing-checks` | `orx/baseline` | uv environment and the original finite checks; 8 tests passed and 2 upstream-dependent tests skipped | `d6e1368` |
| `audit/symbolic-theorem-verification` | `orx/symbolic-theorem-verification` | SymPy reconstruction of Claims 1–3 and associated tests; 18 tests passed and 2 upstream-dependent tests skipped | `f2ce862` |

The branch audit records the exact ref mapping and final branch list in [BRANCH_AUDIT.md](BRANCH_AUDIT.md).

## Pinned inputs and provenance

- Paper: [arXiv:2602.11406v2](https://arxiv.org/abs/2602.11406); OpenReview identifier `xQLcklRDfM`.
- Source repository: `https://github.com/gafnito/cost-of-learning-multiple-change-points`.
- Pinned source revision: `dec89de28ab566f407b9ead6a4797cee221d5bcc`, tracked as the `upstream` submodule.
- NAB input: `NAB/data/realAWSCloudwatch/ec2_cpu_utilization_ac20cd.csv`, SHA-256 `749a15c2e1a4543c21fee9cbf3338cd8a7ed5f5f8a1308b9b099b06c2c66e66b`.
- Environment: Python 3.12, `uv.lock`, NumPy, SciPy, SymPy, matplotlib, and pytest.

The source-run commands were reconstructed from the paper, released figures, and the pinned source repository. The source evidence is retained with file hashes and logs; the clean-room implementation imports no upstream module. See [SOURCE_MANIFEST.md](SOURCE_MANIFEST.md) and [docs/SOURCE_AUDIT.md](docs/SOURCE_AUDIT.md).

## Reproduce or inspect the audit

To run the local theorem-side checks:

```bash
git clone --recurse-submodules https://github.com/MachineLearning-Nerd/icml26-cost-of-learning-multiple-change-points.git
cd icml26-cost-of-learning-multiple-change-points
uv sync
uv run python -m pytest repro/tests -q
uv run python repro/src/symbolic_theorem_proofs.py --output /tmp/symbolic_theorem_proofs.json
uv run python repro/src/atc_theory_audit.py --output /tmp/theory_audit.json
```

To verify the retained source and clean-room bundles without rerunning the expensive jobs:

```bash
uv run python repro/src/verify_full_source_bundle.py \
  --root outputs/source_full_scale \
  --manifest outputs/source_full_scale/manifest.json \
  --output /tmp/source_full_bundle_verification.json
uv run python repro/src/verify_cleanroom_full_evidence.py \
  --root outputs/independent_full_scale \
  --manifest outputs/independent_full_scale/manifest.json \
  --output /tmp/cleanroom_full_verification.json
uv run python repro/src/verify_nab.py \
  --csv /path/to/NAB/data/realAWSCloudwatch/ec2_cpu_utilization_ac20cd.csv \
  --output /tmp/nab_verification.json
```

The expensive source and clean-room jobs are not silently replaced by the small local bridge. Their complete summaries, logs, plots, retained executable, and manifests are the release evidence.

## Documentation

- [Evidence ledger](docs/EVIDENCE.md)
- [Source audit](docs/SOURCE_AUDIT.md)
- [Source manifest and citation](SOURCE_MANIFEST.md)
- [Audit report](AUDIT_REPORT.md)
- [Branch audit](BRANCH_AUDIT.md)
- [Publication gate](publication_gate.json)
- [Reproduction protocol](docs/REMOTE_CLEANROOM_PROTOCOL.md)

## Citation

```bibtex
@article{gafni2026cost,
  title={The Cost of Learning Under Multiple Change Points},
  author={Gafni, Tomer and Iyengar, Garud and Zeevi, Assaf},
  journal={arXiv preprint arXiv:2602.11406},
  year={2026},
  note={Accepted at ICML 2026}
}
```

Paper page: [arXiv:2602.11406v2](https://arxiv.org/abs/2602.11406).

## Thank you

Thank you to Tomer Gafni, Garud Iyengar, and Assaf Zeevi for developing a clear framework for learning with multiple change points and for publishing the source material and experimental protocol that made an independent audit possible. This repository keeps the source pin, clean-room implementation, negative controls, and provenance limitations visible.

Maintained by [MachineLearning-Nerd](https://github.com/MachineLearning-Nerd).
