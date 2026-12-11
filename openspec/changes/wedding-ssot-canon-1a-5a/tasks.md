# Tasks: Wedding & Coven `1A`–`5A` SSoT Unification, Canon Purge & Portable CI Suite

## 1. Read-Only Forensic Audit & Schema Reconciliation (`1A` & `2A`)
- [x] 1.1 Inventory `vesper_wedding_master*` versions, broken `/tmp/c10_offload` symlinks, 5 existing views vs. 6 dropped Bay 23 views, 2 existing triggers vs. 4 dropped Bay 23 triggers, and 9 overlapping Bay 20/Bay 23 fork tables in `?mode=ro`
- [x] 1.2 Audit all 22 Bay 21 per-character leaf SQLite DBs (`0/22` in `shared_drive_flush_spool/`, `22/22` in `character_repos_v3/` with `21/22` empty `character_expression_and_mode_packs`, `10/22` empty interpersonal/proclivity tables, `7/22` `NEEDS_RENDER` gaps) and verify SQLite `MAX_ATTACHED=10`
- [x] 1.3 Author unified `sql/unified_vesper_wedding_master_1a_5a_schema.sql` restoring all 11 views, all 11 kernel triggers (`1A`, `3A`, `4A`, Angela/Rook/Bulk), and `ssot_retired_forks_tombstone`

## 2. Canon Drift Inventory & Portable Offline CI Suite (`3A`, `4A` & `5A`)
- [x] 2.1 Catalog exact SQLite, DuckDB, skill file, and OpenSpec doc lines carrying `#D59877` or Olivia tattoo drift (`vine`, `thorny-vine`, `3-dot`) while preserving Rachel/Eve/Gabriella ink and `DEC-06` boundaries
- [x] 2.2 Build deterministic fixture generator `fixtures/seed_fixture_dbs.py` and zero-dependency offline verifier `verify_1a_5a_offline.py` covering `1A`–`5A` positive/negative triggers, `21/22` vs `22/22` batched `ATTACH`, and OpenSpec `--strict` validation
- [x] 2.3 Package `/tmp/openspec_1a_5a_staging/VESPER_1A_5A_PORTABLE_CI_TEST_v1.0.0.zip` (`<= 7.5 MB`) and benchmark clean-room cold execution (`< 2.0s`)

## 3. Post-Audit Production Apply Wave (Gated Behind Seat S10 Read-Only Audit Completion)
- [ ] 3.1 Materialize `vesper_wedding_master_v5.0.0.sqlite` from Drive-sealed `v4.26` (`17MPckrAIPSOoO-4TAUNooHLh3TfWe12-`) + Bay 23 `v3.11` 12 missing tables, apply `1A`/`3A`/`4A` DDL & triggers, replace broken `/tmp/c10_offload` symlinks, and tombstone Bay 20/Bay 23 forks
- [ ] 3.2 Apply `3A` canon purge across `char_01_bunny.sqlite`, `char_02_olivia.sqlite`, DuckDB `v27_02` / `v27_04` (`INK_OLV_THORNY_VINE_I2` retirement), non-DEC-06 skills (`vesper-studio`, `wardrobe-layering-system`, `format-bible`, `blackbox-preflight`, `e2-hawkeye-fleet-monitor`, `zero-library-shader-compiler`), and OpenSpec contracts
- [ ] 3.3 Hydrate remaining 21 Bay 21 leaf DBs (`character_expression_and_mode_packs`, interpersonal edges, proclivities, and `11` `NEEDS_RENDER` gaps) before flipping `federation_mode` from `EXPORT_ONLY` to batched `LIVE_ATTACH`
