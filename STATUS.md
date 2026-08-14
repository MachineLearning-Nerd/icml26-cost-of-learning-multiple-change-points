# Status — The Cost of Learning Under Multiple Change Points

## Current release

- Repository target: `MachineLearning-Nerd/icml26-cost-of-learning-multiple-change-points`
- Paper: *The Cost of Learning Under Multiple Change Points*
- OpenReview: `xQLcklRDfM`
- arXiv: `2602.11406v2`
- Evidence-release gate: **PASSED**
- Overall result: **VERIFIED_SCOPED**
- Strict paper-level gate: **NOT_READY**
- External score claimed: **no**
- Source revision: `gafnito/cost-of-learning-multiple-change-points@dec89de28ab566f407b9ead6a4797cee221d5bcc`

## Claim status

| Claim | Final status | Scope |
| --- | --- | --- |
| C1 | `VERIFIED_SCOPED` | Theorem 4.1 proof ingredients, finite ATC behavior, and alpha-budget controls |
| C2 | `VERIFIED_SCOPED` | Theorem 4.2 Fisher/KL/harmonic/equal-partition ingredients and finite rate cells |
| C3 | `VERIFIED_SCOPED` | Lemma 3.1 algebra, conditioning logic, and negative control |
| C4 | `VERIFIED_SCOPED` | Pinned-source and independent clean-room six-horizon, 5,000-MC Figure-3 protocol |
| C5 | `VERIFIED_SCOPED` | Pinned-source NAB artifacts and independent hash-pinned numeric comparison |

## Evidence boundary

C1–C3 are finite proof-structure audits and symbolic reconstructions. They are not universal theorem proofs. C4 is anchored by the retained pinned-source bundle and corroborated by a clean-room implementation. C5 is anchored by the retained source logs/plots and independently recomputed from the hash-pinned NAB CSV.

The source commands were reconstructed from the paper, released figures, and the pinned source repository. No claim of author-code equivalence is made. The exact source and clean-room artifacts are listed in [SOURCE_MANIFEST.md](SOURCE_MANIFEST.md), and the aggregate release decision is in [publication_gate.json](publication_gate.json).

## Branch hygiene

The final branch set is `main`, `baseline/environment-and-existing-checks`, and `audit/symbolic-theorem-verification`. The former `orx/*` refs are documented in [BRANCH_AUDIT.md](BRANCH_AUDIT.md) and are not part of the final remote branch namespace.
