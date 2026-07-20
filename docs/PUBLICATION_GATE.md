# Publication gate — `xQLcklRDfM`

This paper is **not eligible for GitHub push or queueing** until every item below
is evidenced from current artifacts.

| Requirement | Evidence path / check | Status |
| --- | --- | --- |
| Correct live contract | Five claims in the current challenge contract | pinned |
| Source pin | `gafnito/cost-of-learning-multiple-change-points@dec89de28ab566f407b9ead6a4797cee221d5bcc` | pinned |
| C1 upper-bound support | Alpha budget, 60,000 fixed-restart null samples, weak-threshold rejection, finite ATC audit | complete locally |
| C2 lower-bound support | Exhaustive equal partitions, cosine-prior Fisher integration, harmonic lower-bound audit | complete locally |
| C3 confounding support | 50,000 direct SNR cells, fixed-restart premises, wrong-mixture rejection | complete locally |
| C4 full source result | Figure-3 literal `n_mc=5000` × six horizons × exact/efficient ATC | complete: retained `source_full_scale` bundle, 12 rows, both log-horizon fits `R² > .99` |
| C4 independent full-scale result | Clean-room exact/geometric ATC, six horizons, `n_mc=5000`, seed `314159`, own hash-listed bundle, retained executable and log/JSON consistency verifier | complete: retained `independent_full_scale` bundle passes local readback |
| C4 evidence integrity | One fail-closed downloaded-bundle command: manifest SHA-256/size + twelve-row source-log + NAB source-artifact verification | complete: `verify_full_source_bundle.py` verifies 8 manifest files, all 12 rows, and pinned revision |
| C5 source result | Full pinned NAB command, exit log, and three verified source plots | complete: source exit log plus three valid retained PNGs |
| C5 independent result | Hash-pinned CSV; separate ATC/sliding/discount calculation and reference-target control | complete locally |
| Logbook | Index, 5 claim pages, methods, controls, conclusion; clean relative run captures | final capture pending |
| Hygiene | `pytest` (10 passing), no secret-pattern findings, clean control-repo diff; manifest checks and captured-command review | manifest readbacks and tests complete; final control-repo check pending |
| Public handoff | First public GitHub push, then atomic canonical backlog enqueue | complete: public GitHub and canonical backlog entry 73 |

Remote job `6a5df056d216bd6f3a2032e3` is the only current producer of the C4
literal source evidence. Its predecessor `6a5df01ebee6ee1cf4ed234e` failed
before cloning and is excluded from every check.
