# Source audit

## Paper and source

- Paper: [arXiv:2602.11406v2](https://arxiv.org/abs/2602.11406), *The Cost of Learning Under Multiple Change Points*.
- Authors: Tomer Gafni, Garud Iyengar, and Assaf Zeevi.
- Source repository: `https://github.com/gafnito/cost-of-learning-multiple-change-points`.
- Pinned revision: `dec89de28ab566f407b9ead6a4797cee221d5bcc`.
- Public checkout mechanism: the `upstream` Git submodule in `.gitmodules`.

The pinned source revision is used for the literal Figure-3 and NAB source runs. The clean-room Figure-3 implementation in `outputs/independent_full_scale/cleanroom_source.py` imports no upstream module and is retained as a separately hashed bundle.

## Provenance boundary

The experiment commands were reconstructed from the paper, released figures, and the pinned source repository. This audit therefore distinguishes:

- source-anchored evidence, where the retained command log and manifest identify the pinned source revision;
- clean-room corroboration, where an independent implementation reproduces the same protocol and scaling pattern; and
- finite theorem-side evidence, where symbolic and numerical checks cover declared proof ingredients but cannot establish universal theorems on their own.

No author-code equivalence, hidden benchmark score, or unrecorded tuning is claimed.

## Input inventory

| Input | Pin or integrity check | Used by |
| --- | --- | --- |
| ATC source | Git revision `dec89de28ab566f407b9ead6a4797cee221d5bcc` | C4 source bundle, C5 source bundle |
| NAB CSV | SHA-256 `749a15c2e1a4543c21fee9cbf3338cd8a7ed5f5f8a1308b9b099b06c2c66e66b` | C5 independent verifier |
| Clean-room executable | `outputs/independent_full_scale/manifest.json` | C4 corroboration |
| Source bundle | `outputs/source_full_scale/manifest.json` | C4/C5 source readback |

The exact file inventory and hashes are recorded in [SOURCE_MANIFEST.md](../SOURCE_MANIFEST.md).

## Retained negative controls

- A weakened ATC threshold fails the C1 confidence control.
- A wrong effective-mean mixture fails the C3 algebra control.
- A raw-observation NAB target makes `W=1` nearly perfect and reverses the C5 ordering.

These controls remain part of the release because they detect common ways of making the claims appear stronger than the declared protocol supports.
