# Evidence ledger

This ledger separates finite audit evidence from the universal claims in the paper. Every `VERIFIED_SCOPED` result below identifies its producer, retained artifact, and control.

## C1 — ATC regret upper bound (Theorem 4.1)

`repro/src/symbolic_theorem_proofs.py::verify_claim1_symbolic` reconstructs the appendix ingredients symbolically: sub-Gaussian coefficient accounting, threshold telescoping, the alpha schedule, Basel-series and harmonic bounds, and the integral step. `repro/src/atc_theory_audit.py::c1_audit` independently checks the restart allocation, three fixed-restart null cells at 20,000 samples each, a weakened-threshold negative control, and 48 finite source-model cells.

Recorded evidence in `outputs/theory_audit.json` includes a maximum finite unit-constant ratio of `1.8140989536`. The tested null failure rates are `.00035`, `.00070`, and `0.0`, below their corresponding alpha budgets; the weakened `0.25×` threshold fails with probability `1.0`.

Result: **VERIFIED_SCOPED**. This is a finite and symbolic proof-ingredient audit, not a replacement for the theorem's universal proof.

## C2 — minimax lower bound (Theorem 4.2)

`verify_claim2_symbolic` checks the cosine-prior Fisher information, Gaussian KL expression, harmonic integral, the van Trees parameterization, and log concavity behind equal-partition optimality. `c2_audit` exhaustively enumerates integer partitions for `T=4..16` and up to five segments, evaluates nine Fisher-information cells, and checks finite rate cells.

The minimum recorded rate-cell ratio is `.6970192706`. The symbolic and numerical checks agree with `I(ρ_M)=4π²/M²` within the declared tolerance.

Result: **VERIFIED_SCOPED**. The finite checks do not by themselves prove the minimax theorem for all horizons and segment counts.

## C3 — SNR degradation bound (Lemma 3.1)

`verify_claim3_symbolic` verifies the `1-P` identity, completing-the-square step, and exact equality `B b²P/c = SNR₁` used in Claim A.12. `c3_audit` tests 50,000 random positive segment-length/mean cells, checks 1,000 fixed-restart samples under the two conditioning premises, and applies a wrong-mixture negative control.

The wrong-mixture control fails in 1,369 of 5,000 trials, demonstrating that the mixture weights are material rather than decorative.

Result: **VERIFIED_SCOPED**.

## C4 — synthetic `O(log T)` scaling (Section 5)

The source-bundle verifier reads the pinned source revision, manifest, command log, all six horizons (`600, 1200, 2400, 4800, 7000, 9000`), both ATC variants, and 12 summary rows. It records positive log-horizon fits:

| Bundle | Variant | Slope | `R²` | Replications per horizon |
| --- | --- | ---: | ---: | ---: |
| Pinned source | ATC | `54.6253` | `.9945` | 5,000 |
| Pinned source | Efficient ATC | `65.7079` | `.9981` | 5,000 |
| Clean-room | Exact | `54.3662` | `.9942` | 5,000 |
| Clean-room | Geometric-end | `65.4737` | `.9983` | 5,000 |

The clean-room runner is retained in `outputs/independent_full_scale/cleanroom_source.py` and imports no upstream module. The two bundles are verified separately; the clean-room run corroborates but does not replace pinned-source provenance.

Result: **VERIFIED_SCOPED**.

## C5 — NAB benchmark (Section 5)

The source bundle contains the completed literal NAB command log and three structurally validated plots. `repro/src/verify_nab.py` independently hashes the AWS CPU CSV, reconstructs the fixed segment-mean target at change points `377, 420, 592, 3575`, and compares exact ATC with fixed sliding-window and discounted baselines.

| Algorithm | Cumulative squared error |
| --- | ---: |
| ATC | `9,061.1234` |
| Sliding mean, `W=30` | `64,344.8608` |
| Discounted mean, `ρ=.98` | `157,939.8715` |

The raw-observation target is a negative control: it makes `W=1` nearly perfect and reverses the intended comparison, so the verifier fails closed if the wrong target is substituted.

Result: **VERIFIED_SCOPED**.

## Evidence path

```text
paper/source pin → independent producer → raw JSON or manifest
→ fail-closed verifier → publication gate
```

The source run was reconstructed from the paper, released figures, and source repository. The repository does not claim to be an author implementation.
