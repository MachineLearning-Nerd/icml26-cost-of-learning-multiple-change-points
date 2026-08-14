# Full-gate plan — ATC

The exact live claims and evidence requirements are pinned from the challenge
contract as retrieved on 2026-07-20.

| Claim | Required decisive evidence |
| --- | --- |
| C1: ATC upper bound | Source-faithful finite-process sweeps, alpha-budget check, and independent accounting of regret components; do not infer the theorem merely by evaluating its displayed RHS. |
| C2: minimax lower bound | Independent verification of the equal-partition/proof ingredients and an oracle-regret rate comparison across valid `(T,S)` cells. |
| C3: SNR confounding bound | Simulated missed-detection conditioning event, empirical constant envelope, and a control showing why unconditional samples are invalid. |
| C4: `O(log T)` synthetic scaling | The literal source Figure-3 protocol: `n_mc=5000`, horizons `600,1200,2400,4800,7000,9000`, `S=5`, and both exact/efficient ATC. |
| C5: NAB benchmark | Pinned public AWS CPU CSV; fixed change points `377,420,592,3575`; ATC versus sliding window `30` and discount `.98`. |

The release's `REPRODUCING_EXPERIMENTS.md` says its commands were reconstructed
from the PDF, generated figures, and repository scripts. That provenance caveat
must remain visible. It does not authorize changing any paper protocol.

The remote job executes C4/C5 from the exact source revision and uploads logs,
outputs, and a manifest. After it finishes, a separate verifier must read the
raw artifacts, recompute reported summaries, and run C1--C3 controls before a
publication decision.

## Final execution state

The source and clean-room jobs completed, their manifests and readbacks passed,
and the five-claim evidence gate is recorded as `PASSED` in
`publication_gate.json`. C1--C3 remain explicitly finite proof-structure
audits; C4 and C5 retain both source-anchored and independent evidence.
