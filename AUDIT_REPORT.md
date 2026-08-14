# Reproduction audit report

## Executive result

The release contains evidence for all five declared claims. The aggregate evidence gate is `PASSED`, with overall status `VERIFIED_SCOPED`. The strict paper-level gate is `NOT_READY`: C1–C3 are finite proof-structure checks rather than universal proofs, and the empirical protocol is source-anchored/reconstructed rather than author-code equivalent.

## Claim-to-evidence matrix

| Claim | Producer | Primary artifact | Independent control | Final status |
| --- | --- | --- | --- | --- |
| C1 | `symbolic_theorem_proofs.py`, `atc_theory_audit.py` | `outputs/theory_audit.json` | Weakened-threshold failure and symbolic identities | `VERIFIED_SCOPED` |
| C2 | `symbolic_theorem_proofs.py`, `atc_theory_audit.py` | `outputs/theory_audit.json` | Exhaustive partitions and numerical Fisher cells | `VERIFIED_SCOPED` |
| C3 | `symbolic_theorem_proofs.py`, `atc_theory_audit.py` | `outputs/theory_audit.json` | Wrong-mixture control and conditioned samples | `VERIFIED_SCOPED` |
| C4 | source runner and clean-room runner | `outputs/source_full_bundle_verification.json` | `outputs/cleanroom_full_verification.json` | `VERIFIED_SCOPED` |
| C5 | source runner and `verify_nab.py` | source-bundle readback | Hash-pinned independent numeric verifier | `VERIFIED_SCOPED` |

## Reproduction boundaries

The source bundle is evidence only after manifest, command-log, row-count, plot-structure, and source-revision checks pass. The clean-room bundle is evidence only after its executable, JSON, log, and manifest hashes pass. The finite theorem audits explicitly record their scope and do not infer a universal theorem from sampled cells.

## Retained controls

The release retains a weakened-threshold failure, a wrong-mixture failure, and a raw-observation NAB-target failure. These controls make the evidence path auditable and help detect accidental protocol substitutions.
