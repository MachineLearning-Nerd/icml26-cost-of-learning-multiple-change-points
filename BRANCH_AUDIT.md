# Branch audit

## Final branch set

| Final branch | Former branch | Purpose | Tip before rename |
| --- | --- | --- | --- |
| `main` | `main` | Canonical publication surface and release metadata | final publication commit |
| `baseline/environment-and-existing-checks` | `orx/baseline` | uv environment, lockfile, and baseline test handling | `d6e1368` |
| `audit/symbolic-theorem-verification` | `orx/symbolic-theorem-verification` | SymPy proof-ingredient verifiers for Claims 1–3 and tests | `f2ce862` |

The two historical branch tips are preserved under readable namespaces because they represent distinct experiment lines. Their old `orx/` names are removed from the final remote namespace.

## Branch responsibilities

- `main` is the only release branch. It contains the claim ledger, source and output manifests, final gate, and links to all evidence.
- `baseline/environment-and-existing-checks` contains the pinned uv environment plus the original finite audit tests.
- `audit/symbolic-theorem-verification` adds the independently reconstructed symbolic checks for Theorems 4.1–4.2 and Lemma 3.1.

The branch names are intentionally descriptive enough that a reader can understand their role without knowing the historical `orx` namespace.
