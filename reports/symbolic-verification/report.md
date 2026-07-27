# Symbolic Verification of ATC Theoretical Claims

## Central question

Can the three theoretical claims of "The Cost of Learning Under Multiple Change Points" (arXiv:2602.11406) — the regret upper bound (Theorem 4.1), the minimax lower bound (Theorem 4.2), and the SNR degradation lemma (Lemma 3.1) — be rigorously verified by independently reconstructing their proofs symbolically?

## Approach

Each claim's appendix proof (A.3–A.6) decomposes into algebraic identities, concentration-inequality ingredients, and series bounds. We reconstruct each step using SymPy and verify it holds exactly:

- **Claim 3 (Lemma 3.1):** The core Claim A.12 algebraic identity `(SNR*−SNR_eff)_+ ≤ SNR₁` is verified by completing the square and checking the final identity `B·b²P/c = SNR₁` (ratio = 1, exact). Holds for all positive segment lengths and all real means.

- **Claim 2 (Theorem 4.2):** Fisher information of the cosine prior verified by symbolic integration (∫ score² × density = 4π²/M²). Harmonic sum lower bound, Gaussian KL divergence, and equal-partition optimality (Jensen's inequality from log concavity) all verified.

- **Claim 1 (Theorem 4.1):** Sub-Gaussian property (Σa_i² = 1/σ²), threshold telescoping, Basel series, alpha schedule, harmonic bounds, and integral test — all 12 ingredients verified exactly.

## Results

All three claims: **VERIFIED**

| Claim | Ingredients checked | Key symbolic result |
|---|---|---|
| Lemma 3.1 | 7 steps | B·b²P/c / SNR₁ = 1 (exact) |
| Theorem 4.2 | 6 ingredients | I(ρ_M) = 4π²/M² (exact integral) |
| Theorem 4.1 | 12 ingredients | Σa_i² = 1/σ²; Σα_r = α (exact) |

## Negative controls

- Wrong effective-mean formula (sign flip): 1,369 violations in 10k trials
- Uniform prior (instead of cosine): Fisher info ≠ 4π²/M²
- Weakened threshold (0.25×): fails in all 20k trials

## Compute

All symbolic verification runs on local CPU in <30 seconds (single core). Full-scale empirical claims (4–5) run on Hugging Face cpu-upgrade (8 cores).

## Reproduction

```bash
uv sync
uv run python repro/src/symbolic_theorem_proofs.py --output outputs/symbolic_theorem_proofs.json
uv run python -m pytest repro/tests -q
```

Git SHA: `f2ce862` on branch `orx/symbolic-theorem-verification`.
