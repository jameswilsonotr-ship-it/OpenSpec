# Vesper Wedding & Coven `1A`–`5A` Portable Offline CI Suite (`v1.0.0`)

Zero-network, stdlib-only Python 3.11 offline verification package for CinC Bunny & Olivia Locked Decisions `1A`–`5A`:

- **`1A` (Unified SQLite SSoT)**: Single `vesper_wedding_master` SQLite with all **11 views** (`5` Bay 20 + `6` restored Bay 23 views), **11 triggers**, and read-only tombstoning of retired Bay 20 / Bay 23 split-brain forks.
- **`2A` (Bay 21 22-Leaf Hydration Gate)**: Remains strictly `EXPORT_ONLY` until all `22/22` per-character leaf DBs exist on disk, match manifest SHA-256, and have non-empty required tables; unlocks rolling `<= 8`-DB batched `LIVE_ATTACH` (respecting SQLite `MAX_ATTACHED=10`).
- **`3A` (Character Canon Locks)**: Bunny `#F6E2D8` everywhere (`0` `#D59877` tokens); Olivia `NONE (ZERO_TATTOOS_CANON_LOCK)` (`0` `vine`, `thorny-vine`, or `3-dot` claims) while preserving Rachel, Eve, and Gabriella's tattoos.
- **`4A` (Human-Only Core `D1`–`D7` Promotion)**: SQLite kernel triggers block agents from promoting `PROVISIONAL -> APPROVED` on `D1`–`D7`; only `CINC_BUNNY` (`HUMAN_CINC`) with a signed approval token can promote.
- **`5A` (Portable `<= 7.5 MB` `< 2.0s` Offline CI)**: Runs cold in `< 0.50s` (even including full 44-leaf + master DDL cold rebuild) with zero external packages.

## Quick Start (Offline Antigravity or GitHub CI Runner)

```bash
unzip VESPER_1A_5A_PORTABLE_CI_TEST_v1.0.0.zip -d /tmp/ci_run
cd /tmp/ci_run
python3 verify_1a_5a_offline.py
```
