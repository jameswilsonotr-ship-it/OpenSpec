# Output Formatting & Cross-Play Contract Specification

## Purpose

Define a deterministic, zero-hallucination Cross-Play Output Contract across Gemini Spark, Grok, terminal CLI, and email surfaces so every OpenSpec turn emits copy-paste-safe URLs, complete 4-part Google Drive provenance, `< 8 MB` sharded binary payloads without range truncation, a mandatory Turn PDF, and a hard `exit 0` pre-delivery linter gate.

## ADDED Requirements

### Requirement: Default Terminal-Plain Cross-Play Output Mode

Every OpenSpec turn SHALL default to `terminal_plain` output mode using raw, fully expanded URLs with zero hidden Markdown anchor links (`[label](url)`) and zero local container or sandbox filesystem path leaks.

#### Scenario: Clean terminal-plain output passes path and link checks

- **GIVEN** a drafted OpenSpec turn output in `terminal_plain` mode
- **WHEN** `openspec_crossplay_linter.py --mode terminal_plain` inspects the text
- **THEN** the linter SHALL verify zero occurrences of `/working_dir/`, `/tmp/`, `/dev/shm/`, `artifacts/file_generation/`, or `[label](https://...)` markdown links and exit `0`.

#### Scenario: Local container path or hidden markdown link triggers hard failure

- **GIVEN** a drafted OpenSpec turn output containing a sandbox path or `[label](https://...)` link in `terminal_plain` mode
- **WHEN** `openspec_crossplay_linter.py --mode terminal_plain` runs
- **THEN** the linter SHALL emit `ERR_LOCAL_PATH_LEAK` or `ERR_HIDDEN_MARKDOWN_LINK` and exit `1`.

### Requirement: Mandatory 4-Part Validated Google Drive References

Every Google Drive file or folder cited in an OpenSpec turn MUST exist in the turn's verified `drive_manifest.json` and MUST display all four verified fields (`Filename`, `Full Drive Path` rooted at `My Drive`, quoted `Drive ID`, and raw expanded `URL`) within an 800-character window.

#### Scenario: Complete 4-part Drive reference matches verified manifest

- **GIVEN** a Drive artifact recorded in `drive_manifest.json` from a live Drive upload or metadata response
- **WHEN** the artifact is cited with its exact `Filename`, `My Drive / ...` path, quoted `Drive ID`, and expanded Drive URL
- **THEN** the linter SHALL validate all four fields without emitting `ERR_UNVERIFIED_DRIVE_ID` or `ERR_INCOMPLETE_DRIVE_REF`.

### Requirement: Mandatory Turn PDF Capture

Every OpenSpec turn MUST generate a Turn PDF capturing the turn's decisions and verified references, upload it to Google Drive, mark `turn_pdf_id` or `is_turn_pdf: true` in `drive_manifest.json`, and cite its 4-part Drive reference in the turn output unless `--allow-no-turn-pdf` is explicitly invoked for maintenance.

#### Scenario: Missing Turn PDF fails hard linter gate

- **GIVEN** an OpenSpec turn manifest or draft output lacking a verified Turn PDF reference
- **WHEN** `openspec_crossplay_linter.py` runs without `--allow-no-turn-pdf`
- **THEN** the linter SHALL emit `ERR_MISSING_TURN_PDF` and exit `1`.

### Requirement: Deterministic Sub-8MB Sharding With Full Shard Enumeration

Any deliverable exceeding `7.5 MB` (defaulting to `5.5 MB` raw binary chunks for Base64 MCP wire safety, strictly `< 8 MB` per shard) MUST be split via `openspec_drive_packager.py`, uploaded alongside its `.SHARD_MANIFEST.json` and `reassemble_shards.py`, and every single shard (`is_shard: true`) MUST be enumerated individually in the turn output with zero range collapsing.

#### Scenario: Truncated shard range fails linter gate

- **GIVEN** a sharded deliverable with multiple `is_shard: true` entries in `drive_manifest.json`
- **WHEN** any shard filename, Drive ID, or expanded URL is omitted or collapsed into an ellipsis range in the output
- **THEN** the linter SHALL emit `ERR_TRUNCATED_SHARDS` and exit `1`.
