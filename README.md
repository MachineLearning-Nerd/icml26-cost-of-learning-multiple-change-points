# The Cost of Learning Under Multiple Change Points

Reproduction dossier for ICML 2026 paper OpenReview `xQLcklRDfM`.

## Scope

The live contract contains five claims (10 points): ATC's upper bound,
the minimax lower bound, the endogenous-confounding SNR bound, the full
5,000-replication synthetic logarithmic-regret experiment, and the NAB AWS CPU
benchmark comparison.

## Pinned inputs

- Primary source: arXiv `2602.11406`.
- Official implementation: `gafnito/cost-of-learning-multiple-change-points`
  at `dec89de28ab566f407b9ead6a4797cee221d5bcc`.
- NAB input: `NAB/data/realAWSCloudwatch/ec2_cpu_utilization_ac20cd.csv` in
  that pinned repository.

## Local audit environment

The source and independent verifiers were run in a Python 3.12 environment
with `numpy`, `matplotlib`, and `pytest`. `matplotlib` is required even for the
source-equivalence test because the released module imports it at module load.

## Current state

The full released Figure-3 source command (five thousand replications at six
horizons) and the full NAB command completed under retained job
`6a5e0eb9d216bd6f3a2035f7`. Its downloaded source bundle passes the
fail-closed manifest, Figure-3, and NAB verifier: all 12 Figure-3 rows, the
pinned revision, and three source NAB plots validate. The independent retained
full-scale bundle also passes separately. Final public handoff follows the
logbook and hygiene capture.

See [STATUS.md](STATUS.md), [the execution plan](docs/FULL_GATE_PLAN.md), and
the fail-closed [publication gate](docs/PUBLICATION_GATE.md). The independent
full-scale protocol is recorded in
[REMOTE_CLEANROOM_PROTOCOL.md](docs/REMOTE_CLEANROOM_PROTOCOL.md).
