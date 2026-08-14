# Gate readiness

The repository is ready for a public handoff after the final documentation, branch, attribution, and GitHub metadata checks complete.

| Gate | Required evidence | Release state |
| --- | --- | --- |
| C1–C3 theorem-side audit | Symbolic and finite artifacts plus negative controls | pass, scoped |
| C4 source evidence | Pinned source revision, 12 rows, both fits, manifest readback | pass |
| C4 clean-room corroboration | Independent executable, 12 rows, manifest readback | pass |
| C5 source evidence | Completed source log and three structurally valid plots | pass |
| C5 independent evidence | Hash-pinned CSV and target/reference control | pass |
| Local tests | Recorded pytest results | pass: 18 passed, 2 skipped on symbolic branch; 10 passed on final local suite |
| Attribution | Reachable commits use `MachineLearning-Nerd@users.noreply.github.com` | pending final rewrite verification |
| Branch hygiene | Remove `orx/*`; retain descriptive branches | pending final rename |
| GitHub metadata | Clean target name, `main` default, canonical homepage | pending final rename |

The gate is fail-closed about evidence scope. It does not convert a finite audit into a universal proof and does not claim a paper score.
