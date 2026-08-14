# Output directory

The JSON files in this directory are retained evidence, not scratch output.

- `theory_audit.json`: finite and symbolic-side audit summary for C1–C3.
- `source_full_bundle_verification.json`: fail-closed readback of the pinned-source C4/C5 bundle.
- `cleanroom_full_verification.json`: readback of the independent 5,000-MC C4 bundle.
- `nab_verification.json`: independent hash-pinned C5 numeric audit and raw-target negative control.
- `publication_gate.json`: release decision and claim statuses.

The two full-scale directories contain manifests, logs, plots, and the retained clean-room executable. Their contents must be read through the corresponding verifiers before being treated as evidence.
