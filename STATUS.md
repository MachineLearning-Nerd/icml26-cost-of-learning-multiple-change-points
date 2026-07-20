# Status — ATC

## Full source readback complete

Replacement job `6a5e0eb9d216bd6f3a2035f7` completed successfully on
`cpu-upgrade` and uploaded its bundle to
`DineshAI/icml26-repro-xQLcklRDfM-atc-evidence/source_full_scale`.
Downloaded local readback with `repro/src/verify_full_source_bundle.py` passed:
the manifest validates eight files, the pinned source revision is
`dec89de28ab566f407b9ead6a4797cee221d5bcc`, all twelve literal Figure-3 rows
are present, and both source fits are strongly positive (exact slope `54.6253`,
`R²=.9945`; efficient slope `65.7079`, `R²=.9981`). The literal NAB source
command completed and its three retained structural plots validate. Visual
inspection of the Figure-3 and NAB regret plots agrees with the verified logs.

The independent full-scale clean-room bundle has also passed its own hash and
row readback. Together with C1--C3's finite proof-structure checks and the
independent NAB numeric check, this clears the five-claim evidence gate. The
remaining work is final logbook/hygiene capture, public GitHub handoff, and
canonical queue enqueue.

## Public handoff complete — pause requested

Public repository: `https://github.com/MachineLearning-Nerd/icml26-repro-xQLcklRDfM-atc`
(final handoff commit `039a9e8d8c53b88f42f246808c29bffd2fe98c32`). The canonical
locked enqueue tool added `xQLcklRDfM` as backlog entry 73. The shared drain,
not this paper session, owns Hugging Face publication. Per the user's latest
instruction, no follow-on paper will be started after this handoff.

## Active full-scale run

- Job: `6a5e0eb9d216bd6f3a2035f7`.
- Hardware: Hugging Face `cpu-upgrade`; timeout: 8 hours.
- Source revision: `gafnito/cost-of-learning-multiple-change-points@dec89de28ab566f407b9ead6a4797cee221d5bcc`.
- Full empirical scope: literal Figure-3 command (`n_mc=5000`, six specified
  horizons, exact and geometric ATC) plus the complete NAB AWS CPU comparison
  against fixed sliding-window and discounted-mean baselines.
- Raw outputs: on successful completion, the job writes figures, complete
  stdout logs, and SHA-256 manifest to dataset
  `DineshAI/icml26-repro-xQLcklRDfM-atc-evidence/source_full_scale`.

Independent full-scale clean-room job `6a5e0f38bee6ee1cf4ed24eb` completed on
`cpu-upgrade`. It used seed `314159`, the same six horizons and `n_mc=5000`,
implemented exact and geometric-end ATC without importing upstream code, and
retained its executable source in a hash-listed `independent_full_scale`
bundle. Local `verify_cleanroom_full_evidence.py` passed: all 12 rows and all
three manifest-listed files validate; exact has slope `54.3662`, `R²=.9942`,
and geometric-end slope `65.4737`, `R²=.9983`. This is corroborating evidence
only: the pinned-source job above remains mandatory for literal provenance.

The clean-room job's live log has completed four full-scale horizons. Across
5,000 replications, `T=600` gives exact ATC `224.418` (SE `.397`) and
geometric-end ATC `248.754` (SE `.478`); `T=1200` gives `263.752` (SE `.428`)
and `291.020` (SE `.508`); and `T=2400` gives `310.653` (SE `.469`) and
`343.595` (SE `.547`); `T=4800` gives `343.031` (SE `.514`) and `387.056`
(SE `.584`); and `T=7000` gives `359.408` (SE `.526`) and `410.173` (SE
`.602`), respectively. This is intentionally recorded only as partial job
progress; no C4 outcome is accepted until all six horizons, the clean-room fit
gate, upload, and local hash readback complete.

The first submission, `6a5df01ebee6ee1cf4ed234e`, failed before cloning because
the remote helper tried to use a not-yet-created checkout as its working
directory. It produced no result artifact and is not evidence. The next source
attempt, `6a5df056d216bd6f3a2032e3`, completed the literal Figure-3 command
(twelve rows) and NAB source command (three plots), but its job-scoped token
was forbidden from creating the evidence dataset at final upload, so its
ephemeral outputs are likewise not evidence. The public dataset was then
created locally as `DineshAI/icml26-repro-xQLcklRDfM-atc-evidence`; current
job `6a5e0eb9d216bd6f3a2035f7` reruns the identical pinned commands and uploads
only into that pre-existing dataset.

The original clean-room job `6a5df869d216bd6f3a20338c` completed all six
numerical horizons (including `T=9000` geometric `422.904` with SE `.603`) but
failed before writing its manifest because an inline runner referenced
`__file__`. Its ephemeral output is not evidence. Replacement
`6a5e0f38bee6ee1cf4ed24eb` fixes retention, uses eight CPU workers, and reruns
the complete independent protocol; no prior partial output is promoted.

## Publication gate

Do not publish a reduced simulation, a formula-only theorem check, or the NAB
result in isolation. The evidence must cover all five live claims and include
independent theorem-side and raw-output verification.

## Completed local theorem-side audit

`repro/src/atc_theory_audit.py` was executed with the paper-local Python 3.12
environment. Its independent finite checks pass, and `pytest -q repro/tests`
reports `10 passed`:

- C1: restart allocations sum below each tested `alpha` budget; three separate
  fixed-restart null cells at 20,000 replications have failure rates
  `.00035`, `.00070`, and `0.0`, all below their source `alpha_r` budgets
  `.03040`, `.03040`, and `.0002512`. A `0.25×` threshold control fails in all
  20,000 trials. The 48 independent finite ATC cells have maximum
  unit-constant structural ratio `1.81410`.
- C2: all exhaustive integer partitions for `T=4..16` and up to five segments
  agree with the equal-partition maximizer; nine numerical cosine-prior
  integrations agree with the stated Fisher information `4π²/M²` within
  `2e-6` relative tolerance, and their sequential harmonic sums exceed the
  source integral lower bound. The larger rate-cell ratio is at least `.69702`.
- C3: 50,000 direct three-block SNR algebra cells pass; a deliberately wrong
  effective-mean formula fails 1,369 cells (recorded in `outputs/theory_audit.json`),
  and 1,000 fixed-restart samples satisfy the required conditioning check.

These are explicitly finite proof-structure checks—not a substitute for the
theorems' universal proofs. The full source job remains the unresolved C4/C5
gate.

## Completed independent NAB check

`repro/src/verify_nab.py` reads the pinning CSV without importing upstream
code. It verifies its SHA-256, reconstructs the paper's fixed segment-mean
reference at change points `377,420,592,3575`, and reimplements exact ATC,
the `W=30` sliding mean, and the `.98` discounted mean. The executed result is:

| algorithm | cumulative squared error |
| --- | ---: |
| ATC | 9,061.1234 |
| sliding (`W=30`) | 64,344.8608 |
| discounted (`rho=.98`) | 157,939.8715 |

ATC is therefore 7.10× lower than sliding and 17.43× lower than discounted in
this independent calculation. The invalid raw-observation reference negative
control makes `W=1` achieve effectively zero loss and reverses the ordering,
so the verifier fails closed if it is accidentally given the wrong target.
`pytest -q repro/tests` now passes `10` tests.

The still-running source job remains necessary for the literal Figure-3 C4
command and source-run provenance; no paper is publishable yet.

## Ready for source-artifact readback

`repro/src/verify_figure3_evidence.py` is prepared to reject anything short of
the literal source command. It requires the pinned revision, exact `n_mc=5000`,
both ATC variants, all six horizons, twelve finite summary rows, and a positive
log-horizon slope with `R² >= .90` for each variant. The expanded local suite
now has ten passing tests. Once job `6a5df056d216bd6f3a2032e3` uploads its
manifest/log, this verifier is the next mandatory step.

`repro/src/verify_figure3_independent.py` is a clean-room Figure-3 bridge: its
exact and geometric implementations match the pinned source on two fixed draws
at `T=600,1200` (the eighth test). On a fresh six-horizon, 24-replication
independent run (`seed=9171`), log-horizon fits have positive slopes `54.25`
and `66.35` with `R²=.964` and `.983`, respectively. This supports the
mechanism independently but is deliberately not represented as the source
claim's required 5,000-replication evidence.

`repro/src/verify_manifest.py` is also ready to check every uploaded file's
path, size, and SHA-256 against the job manifest before any result is read. Its
tamper control is part of the local ten-test suite. The companion
`repro/src/verify_nab_source_evidence.py` will separately require the literal
NAB command, successful source exit log, and three non-empty, structurally valid
source plot artifacts; it does not substitute for the independent numeric NAB
verifier above.

`repro/src/verify_full_source_bundle.py` combines the manifest, Figure-3, and
NAB source-artifact checks into one fail-closed readback. Its synthetic-bundle
test is the ninth passing test, so the final promotion cannot skip one of those
three checks accidentally.

`repro/src/verify_cleanroom_full_evidence.py` is ready for job
`6a5df869d216bd6f3a20338c`: it verifies the separate clean-room manifest,
retained executable source, literal 5,000-MC command, twelve result/log rows,
and positive high-fit scaling. Its synthetic-bundle test is the tenth passing
test.

## Pre-publication hygiene completed so far

The paper-local secret-pattern scan (excluding vendored source and virtual
environment) found no credential-like assignments. `git diff --check` in the
control repository passes, and the current local suite still reports `10
passed`. The final hygiene gate remains pending only the two downloaded remote
artifact bundles and their readbacks.
