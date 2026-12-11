# Design: Unified `vesper_wedding_master` SSoT, 22-Leaf Hydration Gate & 1A–5A Kernel Enforcement

## Context

During the `2026-12-10` Priority B 15-Set Wedding sprint, `vesper_wedding_master_v4.14.sqlite` was created by copying `coven_individual_d1_d8_registry` from `bay23_v3_11_3vault_plus20.sqlite` into `barbie_d1_d8_and_garments_v4_13_12venues_priced.sqlite`. While that unblocked immediate venue renders through `v4.26` on Drive, local `/working_dir/shared_drive_flush_spool/priority_b_wedding_v414/vesper_wedding_master_v4.14..v4.26.sqlite` entries were replaced by symlinks into container-local `/tmp/c10_offload/priority_b_waves/` (unresolvable from sibling containers), and downstream compilers (`playbarbie_render_compiler_v1_0_0.py`, `coven_db_and_hud_gate.py`, `vesper_studio_router.py`) continued pointing at `bay23_v3_11` or hardcoded dictionaries carrying legacy `#D59877` and Olivia `thorny-vine` / `3-dot` ink.

## Goals / Non-Goals

- **Goals**:
  1. Collapse all Layer-1 relational state into a single material file `vesper_wedding_master.sqlite` (zero `/tmp` symlinks in `shared_drive_flush_spool`, zero active Bay 20 / Bay 23 forks) with all **11 views** (`5` Bay 20 + `6` restored Bay 23) and **11 kernel triggers** (`1A`, `3A`, `4A`, Angela/Rook/Bulk invariants).
  2. Enforce honest `2A` Bay 21 federation state: remain `EXPORT_ONLY` until all `22` per-character leaf SQLite files exist locally, match `federated_leaf_manifest.leaf_sha256`, and contain `> 0` rows in all required tables with `0` `NEEDS_RENDER` core holes; handle SQLite's `MAX_ATTACHED=10` compile limit via deterministic `<= 8`-DB rolling `ATTACH`/`DETACH` batches once `22/22` hydration is achieved.
  3. Enforce `3A` (Bunny `#F6E2D8`, zero `#D59877`; Olivia `NONE (ZERO_TATTOOS_CANON_LOCK)`, zero `vine`/`thorny-vine`/`3-dot`) and `4A` (CinC Bunny human-only `PROVISIONAL -> APPROVED` on `D1`–`D7`) via SQLite `RAISE(ABORT, ...)` triggers plus static text/AST linters.
  4. Ship a zero-dependency stdlib-only `5A` portable CI archive (`<= 7.5 MB`) verifying all scenarios in `< 2.0s`.
- **Non-Goals**:
  - Do not mutate `/working_dir` live databases during Seat S10's active read-only audit (`?mode=ro` / `read_only=True` strictly preserved).
  - Do not violate `DEC-06` isolation (`homegrown-character-assembler*` remains quarantined and documented as legacy DEC-06 boundary).
  - Do not strip legitimate botanical/vine tattoos belonging to `IND-07-RACHEL`, `IND-09-EVE`, or `IND-10-GABRIELLA`.

## Decisions

### Decision 1A: Single SSoT Schema Union, View/Trigger Restoration & Fork Tombstoning
- Merge the 12 Bay 23-exclusive tables (`bay23_agent_resort_profiles`, `bay23_run2_sculpt_facs_and_naturalizer`, `federated_attributes_bitemporal`, `federated_d1_d8_and_render_gaps`, `federated_emoji_jerseys_and_mascots`, `federated_interpersonal_edges`, `federated_leaf_manifest`, `federated_skill_tree_nodes`, `human_mode_duo_wardrobe_renders`, `isolated_modular_assets`, `preflight_duo_d8_isolates_writeback`, `profile_sculpt_version_history`) plus `priority_b_wave_plates` (`v4.26` table #40) and `ssot_retired_forks_tombstone` into `vesper_wedding_master`.
- Reconcile the 9 overlapping fork tables by taking `vesper_wedding_master` (`v4.26` superset) for `environment_venue_baselines` (`42` rows) and `minted_d1_d8_isolate_ledger` (unioning any Bay 23-only preflight rows by `isolate_id`).
- Restore all **6 dropped Bay 23 views** alongside the **5 existing Bay 20 views** (`11` views total).
- Retire `barbie_d1_d8_and_garments_v4*.sqlite` and `bay23_v3_*.sqlite` by recording their SHA-256 digests in `ssot_retired_forks_tombstone` (`status = 'RETIRED_SPLIT_BRAIN_FORK'`) and redirecting all skill readers (`coven_db_and_hud_gate.py`, `playbarbie_render_compiler`, `vesper_studio_router.py`) exclusively to `vesper_wedding_master`.

### Decision 2A: Bay 21 22-Leaf Hydration Gate & Rolling `ATTACH` Window (`MAX_ATTACHED=10`)
- Standard Python `sqlite3` (`3.40.1`) enforces `MAX_ATTACHED=10`, making a single 22-way `ATTACH DATABASE` statement physically impossible on one connection.
- `resolve_bay21_federation_mode(leaf_dir, master_conn)` evaluates three strict preconditions across all 22 `federated_leaf_manifest` slugs (`char-01-bunny` .. `char-17b-rook-m14-k9`):
  1. Every `.sqlite` file exists on disk (`22/22`).
  2. Required core tables (`character_core_identity`, `character_attributes_bitemporal`, `character_d1_d8_isolates_and_gaps`, `character_skill_tree_nodes`, `character_expression_and_mode_packs`) are non-empty (`COUNT(*) > 0`) and `NEEDS_RENDER` count on core baselines is `0`.
  3. Leaf SHA-256 matches `federated_leaf_manifest.leaf_sha256` and `3A` canon checks pass.
- Until all three pass (`currently 0/22 in shared_drive_flush_spool; 1/22 fully non-empty in character_repos_v3`), the engine MUST report `federation_mode = 'EXPORT_ONLY'` and forbid `LIVE_ATTACH`. Once `22/22` pass, federation executes in deterministic `3 x 8` (`8 + 8 + 6`) `ATTACH` / query / `DETACH` windows.

### Decision 3A: Kernel + Static Canon Enforcement (`#F6E2D8` Bunny, `0`-Tattoo Olivia)
- Update `IND-01-BUNNY` across all tables to `skin_or_coat_hex = '#F6E2D8'` and purge every `#D59877` substring (replacing historical prose like `"NEVER #D59877"` in live prompts/configs with `"strictly #F6E2D8 fair porcelain-peach; legacy warm-tan hex forbidden"` so literal `#D59877` never leaks into tokenizer context).
- Update `IND-02-OLIVIA` across `coven_individual_d1_d8_registry`, `wedding_exaggerated_sculpt_locks`, `char_02_olivia.sqlite`, and DuckDB `v27_02`/`v27_04` (`iso37_characters.default_ink_id = NULL`, retire `INK_OLV_THORNY_VINE_I2`) to `d5_ink_chirality_lock = 'NONE (ZERO_TATTOOS_CANON_LOCK)'`, and purge all `vine`, `thorny-vine`, `3-dot`, and `"0 tattoos vs. thorny-vine"` ambiguity across skills and OpenSpec docs.

### Decision 4A: CinC Bunny Human-Only Promotion Gate on Core `D1`–`D7`
- Extend `minted_d1_d8_isolate_ledger` and `federated_d1_d8_and_render_gaps` with `approval_status TEXT NOT NULL DEFAULT 'PROVISIONAL'`, `actor_kind TEXT NOT NULL DEFAULT 'AGENT'`, `approved_by TEXT`, `human_approval_token TEXT`, and `approved_at_utc TEXT`.
- `BEFORE INSERT` and `BEFORE UPDATE` triggers inspect `d_stage`: for any stage matching `D1*` through `D7*`, transitioning to or inserting `approval_status = 'APPROVED'` requires `NEW.actor_kind = 'HUMAN_CINC'`, `NEW.approved_by = 'CINC_BUNNY'`, and `length(trim(COALESCE(NEW.human_approval_token, ''))) >= 8`; otherwise `RAISE(ABORT, 'RULE_4A_VIOLATION: Agents cannot promote core D1-D7 isolates to APPROVED; CinC Bunny human sign-off required')`.

### Decision 5A: Zero-Dependency Portable Offline CI Zip (`<= 7.5 MB`, `< 2.0s`)
- Bundle `verify_1a_5a_offline.py`, `sql/unified_vesper_wedding_master_1a_5a_schema.sql`, `sql/bay21_leaf_v3_2_schema.sql`, `fixtures/seed_fixture_dbs.py`, pre-built deterministic SQLite fixtures, `scripts/openspec_spark_validator.py`, `MANIFEST_SHA256.json`, and `openspec/` inside `VESPER_1A_5A_PORTABLE_CI_TEST_v1.0.0.zip`.
- Verified metrics: archive size `~149 KB` (`< 2%` of the `7.5 MB` ceiling) and cold execution time `~0.14s` (`> 13x` faster than the `< 2.0s` requirement).
