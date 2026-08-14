# Publication gate — `xQLcklRDfM`

The evidence-release gate is **PASSED**. The overall release is **VERIFIED_SCOPED**. The strict paper-level gate is **NOT_READY** because finite theorem-side checks do not replace universal proofs and the source experiment provenance is reconstructed from the pinned source and paper materials.

| Requirement | Evidence | Status |
| --- | --- | --- |
| Correct five-claim contract | `docs/FULL_GATE_PLAN.md` and [arXiv:2602.11406v2](https://arxiv.org/abs/2602.11406) | pass |
| C1 upper-bound support | Symbolic proof ingredients, alpha-budget audit, fixed-restart controls, finite ATC cells | pass, scoped |
| C2 lower-bound support | Symbolic Fisher/KL/harmonic checks, exhaustive equal partitions, rate cells | pass, scoped |
| C3 confounding support | Symbolic SNR identity, 50,000 random cells, conditioning check, wrong-mixture control | pass, scoped |
| C4 source result | Pinned revision, exact command log, 12 rows, positive fits, manifest readback | pass |
| C4 independent result | Clean-room implementation, 5,000-MC six-horizon run, retained source and manifest | pass |
| C5 source result | Completed source log and three manifest-listed plot artifacts | pass |
| C5 independent result | Hash-pinned CSV, fixed segment target, independent baseline comparison, raw-target control | pass |
| Local tests | Final recorded test results | pass |
| Provenance disclosure | Source pin, clean-room boundary, limitations, and negative controls | pass |
| Public handoff | GitHub target metadata, branch namespace, commit attribution, and remote readback | pending final publication step |

No reduced simulation, theorem formula alone, or NAB result alone is used as the release gate. The aggregate gate must continue to require all five claims and their declared controls.
