# Independent full-scale clean-room protocol

This document records the exact scope of the independent Figure-3 execution
while it is running. Its eventual retained executable and SHA-256 manifest in
the evidence dataset are authoritative for byte-level provenance.

| field | value |
| --- | --- |
| Remote job | `6a5df869d216bd6f3a20338c` |
| Hardware | Hugging Face `cpu-upgrade` |
| Timeout | 8 hours |
| Replications | 5,000 per horizon |
| Horizons | 600, 1200, 2400, 4800, 7000, 9000 |
| Scenario | `md` |
| Seed | 314159, with independent per-horizon/per-replication generators |
| Algorithms | clean-room exact ATC and geometric-end ATC (`base=2`) |
| Upstream imports | none |
| Result target | `DineshAI/icml26-repro-xQLcklRDfM-atc-evidence/independent_full_scale` |

The clean-room code mirrors the pinned paper model and Algorithm-1 indexing,
but is not a substitute for the literal pinned-source execution. It is checked
after download by `repro/src/verify_cleanroom_full_evidence.py`, which requires
the retained executable, hash inventory, all 12 rows, literal scope tokens, and
positive log-horizon fits with R-squared at least .90.
