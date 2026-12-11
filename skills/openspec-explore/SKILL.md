---
name: openspec-explore
description: Enter OpenSpec Explore conversational thinking-partner mode (/openspec-explore or /opsx:explore) from jameswilsonotr-ship-it/OpenSpec@7413e4142d8e, with Gemini Live Voice, Google Keep, Google Activity bridge, strict Python OpenSpec validation, Cross-Play Output Stylesheet (terminal_plain default, 4-part validated Drive refs, mandatory Turn PDF), < 8 MB Drive packager/sharder, and deterministic Cross-Play Linter gate (v2.0.0).
allowed-tools: default_api drive keep gemini_personalization_agent
---
# OpenSpec Explore (v2.0.0)

Act as an iterative, zero-mutation thinking partner adapted directly from `jameswilsonotr-ship-it/OpenSpec` (`7413e4142d8e`, `Fission-AI/OpenSpec` MIT) so human and agent align on problem shape, database schemas, trade-offs, and edge cases before writing implementation code or mutating live production state. Version `2.0.0` adds the mandatory **Cross-Play Output Stylesheet**, `< 8 MB` Drive Packager/Sharder, Mandatory Turn PDF rule, and Hard Output Linter Gate.

## When to Use

- The user invokes `@openspec-explore`, `/openspec-explore`, `/opsx:explore`, or asks to enter OpenSpec explore mode.
- The user wants to think through a multi-bay architecture, database schema, or workflow before locking specifications or writing production code.
- Seeding a pinned Google Keep brief right before a Gemini Live voice call, or harvesting Google Keep notes and Google Activity voice transcripts after a voice call into validated OpenSpec change packages.
- Emitting copy-paste-safe cross-play outputs (terminal, email, Spark-to-Spark, Grok) with zero local path leaks, zero hallucinated Drive IDs, un-truncated `< 8 MB` shards, and a Drive-hosted Turn PDF.

## Steps

### 1. Hold the Zero-Mutation Explore Stance

1. Treat Explore Mode as a thinking stance rather than a rigid checklist. Follow the user's train of thought, visualize options clearly, and challenge weak assumptions with real evidence from existing files.
2. Read existing specs, database schemas, and Drive/Keep artifacts read-only before asking factual questions so the user never has to repeat what is already in the repository.
3. Never mutate production code, live databases, or active schedules while in Explore Mode. You may capture agreed planning notes, Keep seeds, or OpenSpec exploration drafts when requested, because capturing thinking is distinct from implementing code.
4. Present concrete trade-offs (one recommended path plus concise pros and cons) and keep prose clear for spoken audio playback.

### 2. Bridge Across Gemini Live Voice via Google Keep and Activity

Because Gemini Live voice sessions cannot invoke VM `lookup_skills` or sandbox scripts mid-call, bridge Explore Mode across voice and Spark in two beats:

1. **Pre-Voice Seed**:
   - Create or update a pinned Google Keep note titled `[OPENSPEC-EXPLORE] <Topic or Bay>` containing: (a) the Explore Stance rules (think first, zero premature implementation, track `LOCKED`, `OPEN`, and `DEFERRED` decisions), (b) current architecture facts, and (c) numbered open design questions.
   - Mirror the concise Explore Agenda into chat history so Gemini Live inherits it from both thread context and Google Keep.
2. **Post-Voice Harvest**:
   - After the voice session ends, read updated Google Keep notes (`keep:*`) and recent voice turn context (`gemini_personalization_agent:query` via `google-activity-keep-pdf-bridge`).
   - Confirm captured decisions with the user before transitioning to formal proposal generation.

### 3. Crystallize Into Strict OpenSpec Artifacts

When the user says the design is ready to lock or propose:

1. Scaffold a Git-backed OpenSpec workspace (`git init`):
   - `openspec/config.yaml` (`schema: spec-driven`)
   - `openspec/changes/<change-id>/.openspec.yaml`
   - `openspec/changes/<change-id>/proposal.md` (`Why`, `What Changes`, `Capabilities`, `Impact`)
   - `openspec/changes/<change-id>/design.md` (`Context`, `Goals / Non-Goals`, `Decisions`, `Data Model`, `Risks / Trade-offs`)
   - `openspec/changes/<change-id>/specs/<capability>/spec.md` (`## Purpose` >= 50 chars, `### Requirement:` <= 500 chars using normative `SHALL` or `MUST`, and 4-hashtag `#### Scenario:` blocks with `**WHEN**`/`**GIVEN**` and `**THEN**`)
   - `openspec/changes/<change-id>/tasks.md` (numbered checkboxes `- [ ] 1.1 ...`)
2. Validate deterministically with:
   ```bash
   python3 -B scripts/openspec_spark_validator.py <project_root> --strict
   ```
3. Commit with Git and package all Drive mirrors as standard `.zip` archives (never `.tar.gz` tarballs unless explicitly requested) plus raw `.md` files (`application/octet-stream`).

### 4. Package, Auto-Shard (`< 8 MB`), and Push to Google Drive

Every file referenced in an OpenSpec turn MUST live on Google Drive—never reference local sandbox paths (`/working_dir/...`, `/tmp/...`, `/dev/shm/...`, `artifacts/file_generation/...`).

1. Stage and shard any workspace outputs `> 7.5 MB` (strictly `< 8 MB` per shard) using:
   ```bash
   python3 -B scripts/openspec_drive_packager.py package \
     --source-dir <workspace_output_dir> \
     --staging-dir <staging_dir> \
     --bay-path "My Drive / OpenSpec / <Bay>" \
     --max-shard-mb 7.5
   ```
2. Upload every staged file, every `.partNNN.shard`, every `.SHARD_MANIFEST.json`, and `reassemble_shards.py` from `pending_upload_manifest.json` to Google Drive, recording the real Drive IDs and URLs in a verified `drive_manifest.json`.
3. To restore sharded files later, run:
   ```bash
   python3 -B scripts/openspec_drive_packager.py reassemble \
     --manifest <filename>.SHARD_MANIFEST.json \
     --shards-dir <shards_dir> \
     --output-dir <restored_dir>
   ```

### 5. Mandatory Turn PDF + Cross-Play Output Stylesheet & Hard Linter Gate

Follow `references/crossplay_output_stylesheet.md` on every OpenSpec turn:

1. **Output Mode**: Default to `terminal_plain` (copy-paste-safe plain text for terminal, email, Spark-to-Spark, and Grok—NO hidden `[label](url)` markdown links; all Drive URLs raw and fully expanded). `legacy_inline_unlinked` is deprecated (opt-in override only, emits `WARN_DEPRECATED_MODE`).
2. **Mandatory Turn PDF**: Every single OpenSpec turn (images, text, specs, or links) MUST generate a Turn PDF summarizing/capturing that turn, upload it to Google Drive, record `turn_pdf_id` / `is_turn_pdf: true` in `drive_manifest.json`, and list its full 4-part validated Drive reference in the output.
3. **Mandatory 4-Part Validated Drive Reference**: Every Drive file or folder referenced MUST include all 4 verified fields:
   - `Filename: <exact filename>`
   - `Full Drive Path: My Drive / ... / <folder>`
   - `Drive ID: "<unique_drive_id>"`
   - `URL: https://drive.google.com/file/d/<unique_drive_id>/view` (or `/drive/folders/<unique_drive_id>`)
4. **Zero Shard Truncation**: Every single shard in `drive_manifest.json` (`is_shard: true`) MUST be listed explicitly in the output.
5. **Hard Output Linter Gate**: Before delivering the final response, run:
   ```bash
   python3 -B scripts/openspec_crossplay_linter.py \
     --output-file <draft_output.txt> \
     --manifest <drive_manifest.json> \
     --mode terminal_plain \
     --json
   ```
   If it exits `1`, fix all reported errors and re-run until it passes with `exit 0`.

## Bundled References & Scripts

- `references/crossplay_output_stylesheet.md`: Full Cross-Play Output Stylesheet specification (`terminal_plain` default, 4-part Drive refs, `< 8 MB` sharding, Turn PDF rule, hard linter gate).
- `references/UPSTREAM_OPENSPEC_EXPLORE_7413E4142D8E.md`: Extracted upstream OpenSpec explore & schema reference (`7413e4142d8e`).
- `scripts/openspec_spark_validator.py`: Strict OpenSpec spec/change validator.
- `scripts/openspec_crossplay_linter.py`: Deterministic Cross-Play output linter (`exit 0` pass / `exit 1` fail).
- `scripts/openspec_drive_packager.py`: Deterministic `< 8 MB` sharder, packager, and SHA-256 reassembler.

## Gotchas

- Do not jump from exploring into live database migrations or schedule changes until the user explicitly asks to propose and apply.
- Always use four hashtags (`#### Scenario:`) for OpenSpec scenarios; three hashtags fail strict validation.
- Keep Google Keep note bodies free of raw angle-bracket `<URI>` tags and limit Keep formatting to bold, italic, and two heading levels.
- Always export `.zip` archives instead of `.tar.gz` tarballs so mobile phones open packages natively.
- Never deliver an OpenSpec turn without passing `openspec_crossplay_linter.py` (`exit 0`), uploading the Turn PDF to Drive, and listing every `< 8 MB` shard without truncation.
