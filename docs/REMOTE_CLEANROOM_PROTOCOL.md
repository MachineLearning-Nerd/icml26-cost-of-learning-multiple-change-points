# Independent full-scale clean-room protocol

This document records the completed independent Figure-3 execution. The retained executable and SHA-256 manifest are authoritative for the clean-room bundle.

| Field | Value |
| --- | --- |
| Replacement job | `6a5e0f38bee6ee1cf4ed24eb` |
| Hardware | Hugging Face `cpu-upgrade` |
| Replications | 5,000 per horizon |
| Horizons | `600, 1200, 2400, 4800, 7000, 9000` |
| Scenario | `md` |
| Seed | `314159`, with independent per-horizon/per-replication generators |
| Algorithms | clean-room exact ATC and geometric-end ATC, base `2` |
| Upstream imports | none |
| Retained bundle | `outputs/independent_full_scale/` |

The clean-room code mirrors the pinned paper model and Algorithm-1 indexing but is not a substitute for the literal pinned-source execution. `repro/src/verify_cleanroom_full_evidence.py` requires the retained executable, hash inventory, all 12 rows, scope tokens, and positive log-horizon fits with `R² >= .90`.

The earlier clean-room attempt `6a5df869d216bd6f3a20338c` is excluded because it failed before writing a manifest. Only the replacement bundle is used in the publication gate.
