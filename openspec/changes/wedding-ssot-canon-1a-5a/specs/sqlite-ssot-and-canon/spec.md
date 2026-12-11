# Specification: SQLite SSoT Topology, Bay 21 Hydration Gate, 3A/4A Canon Locks, and 5A Offline CI

## Purpose

Define the deterministic database topology, Bay 21 per-character leaf federation hydration gate, Bunny `#F6E2D8` and Olivia zero-tattoo canon invariants, human-only CinC Bunny `PROVISIONAL -> APPROVED` promotion lock for core `D1`–`D7` isolates, and portable `<= 7.5 MB` `< 2.0s` offline CI verification suite locked by CinC Bunny and Olivia (`Decisions 1A–5A`).

## ADDED Requirements

### Requirement: 1A Unified Vesper Wedding Master SQLite SSoT and Fork Retirement
`vesper_wedding_master` SHALL serve as the sole canonical Layer-1 SQLite SSoT containing all unified garment, venue, and 22-character Coven tables, all 11 views (5 Bay 20 views plus 6 restored Bay 23 views), and all restored invariant triggers, while retiring Bay 20 and Bay 23 SQLite forks as read-only tombstones.

#### Scenario: Querying restored Bay 23 and Bay 20 views on unified SSoT
- **GIVEN** a unified `vesper_wedding_master` SQLite database initialized with the 1A schema
- **WHEN** the verification suite queries all 11 canonical views and executes `PRAGMA foreign_key_check` and `PRAGMA integrity_check`
- **THEN** all 11 views execute with zero missing-table errors, `foreign_key_check` returns `0` rows, and `integrity_check` returns `ok`

#### Scenario: Rejecting split-brain write attempts against retired Bay 20 or Bay 23 forks
- **GIVEN** Bay 20 (`barbie_d1_d8_and_garments_v4*`) and Bay 23 (`bay23_v3_*`) registered in `ssot_retired_forks_tombstone` as `RETIRED_SPLIT_BRAIN_FORK`
- **WHEN** an agent or script attempts to register an active write target against a retired Bay 20 or Bay 23 fork filename
- **THEN** the SSoT guard MUST abort with `RULE_1A_SPLIT_BRAIN_FORK_RETIRED`

### Requirement: 2A Bay 21 Per-Character Leaf Hydration Gate Before Live ATTACH Federation
The federation router MUST keep `EXPORT_ONLY` mode active and forbid `LIVE_ATTACH` federation until all 22 Bay 21 per-character leaf SQLite databases exist on disk, match manifest SHA-256 digests, and contain non-empty required tables with zero `NEEDS_RENDER` core baseline holes.

#### Scenario: Falling back to EXPORT_ONLY when leaves are missing or partially empty
- **GIVEN** a Bay 21 leaf directory where fewer than 22 leaf databases exist or any leaf has `0` rows in `character_expression_and_mode_packs`
- **WHEN** the federation resolver evaluates `resolve_bay21_federation_mode`
- **THEN** it MUST return `EXPORT_ONLY`, record the exact un-hydrated leaf slugs, and refuse `LIVE_ATTACH` mode

#### Scenario: Unlocking batched LIVE_ATTACH once all 22 leaves are fully hydrated
- **GIVEN** all 22 Bay 21 leaf databases present on disk with all required tables populated, `0` `NEEDS_RENDER` core gaps, and `3A` canon compliance
- **WHEN** the federation resolver runs across standard SQLite (`MAX_ATTACHED=10`)
- **THEN** it SHALL transition to `LIVE_ATTACH` and federate all 22 leaves via rolling `<= 8`-DB `ATTACH`/`DETACH` batches with zero attachment overflow errors

### Requirement: 3A Bunny F6E2D8 Skin Lock and Olivia Zero-Tattoo Canon Purge
All database rows, triggers, skill prompts, and OpenSpec contracts MUST enforce `#F6E2D8` everywhere for `IND-01-BUNNY` (purging `#D59877`) and `NONE (ZERO_TATTOOS_CANON_LOCK)` for `IND-02-OLIVIA` (purging `vine`, `thorny-vine`, `3-dot`, and conflicting tattoo claims) without altering Rachel, Eve, or Gabriella's tattoos.

#### Scenario: Blocking legacy D59877 skin hex on Bunny insert or update
- **GIVEN** `IND-01-BUNNY` locked to `#F6E2D8` in `coven_individual_d1_d8_registry`
- **WHEN** a statement attempts to insert or update `IND-01-BUNNY` with `#D59877` or `#F6E2D8 / #D59877`
- **THEN** the SQLite trigger MUST abort the transaction with `CANON_3A_VIOLATION_BUNNY_D59877_PURGED`

#### Scenario: Blocking thorny-vine or 3-dot tattoo drift on Olivia while preserving sisters
- **GIVEN** `IND-02-OLIVIA` locked to `NONE (ZERO_TATTOOS_CANON_LOCK)`
- **WHEN** a statement attempts to write `thorny-vine`, `vine`, or `3-dot` into Olivia's ink or hardware columns while `IND-07-RACHEL` retains her collarbone briar-vine blackwork
- **THEN** Olivia's mutation MUST abort with `CANON_3A_VIOLATION_OLIVIA_ZERO_TATTOOS` while Rachel's legitimate tattoo row remains valid

### Requirement: 4A Human-Only CinC Bunny Promotion for Core D1-D7 Baselines
Core `D1`–`D7` isolate records SHALL default to `PROVISIONAL` and MUST NOT transition to `APPROVED` (or `CANON_VERIFIED`) unless `actor_kind = 'HUMAN_CINC'`, `approved_by = 'CINC_BUNNY'`, and a valid `human_approval_token` is supplied.

#### Scenario: Agent blocked from promoting core D1-D7 isolate to APPROVED
- **GIVEN** a core `D4` or `D6` isolate row in `minted_d1_d8_isolate_ledger` with `approval_status = 'PROVISIONAL'`
- **WHEN** an automated agent (`actor_kind = 'AGENT'` or `'SUBAGENT'`) attempts to insert or update `approval_status = 'APPROVED'`
- **THEN** the SQLite kernel trigger MUST abort with `RULE_4A_VIOLATION`

#### Scenario: CinC Bunny human sign-off promotes core D1-D7 isolate to APPROVED
- **GIVEN** a `PROVISIONAL` core `D3A` or `D4` isolate row reviewed by CinC Bunny
- **WHEN** promoted with `actor_kind = 'HUMAN_CINC'`, `approved_by = 'CINC_BUNNY'`, and `human_approval_token = 'BUNNY-SIG-20261211-01'`
- **THEN** the promotion SHALL commit `approval_status = 'APPROVED'` with immutable timestamp provenance

### Requirement: 5A Portable Offline CI Verification Zip Under 7.5 MB and 2.0 Seconds
The portable verification package MUST be `<= 7.5 MB`, require zero network access or third-party `pip` packages, validate OpenSpec `--strict` rules, and execute all `1A`–`5A` positive and negative test suites in `< 2.0 seconds`.

#### Scenario: Cold clean-room execution on an offline CI runner
- **GIVEN** `VESPER_1A_5A_PORTABLE_CI_TEST_v1.0.0.zip` unpacked into an isolated temporary directory with zero network access
- **WHEN** `python3 verify_1a_5a_offline.py` is executed
- **THEN** all `1A`–`5A` assertions and OpenSpec `--strict` checks MUST pass with exit code `0`, archive size `<= 7,500,000` bytes, and elapsed wall time `< 2.0` seconds
