# OpenSpec Cross-Play Output Stylesheet (v2.0.0)

This stylesheet defines the mandatory output contract for all `openspec-explore` v2.0.0 turns so that every response is copy-paste-safe across terminals, email, Gemini Spark-to-Spark relays, and Grok without broken hidden links, local container path leaks, truncated shard lists, or hallucinated Google Drive IDs.

---

## 1. Output Modes

### `terminal_plain` (DEFAULT)

- Plain-text, copy-paste-safe cross-play format for terminal, email, Spark-to-Spark, and Grok.
- **NO hidden markdown anchor links** (`[label](https://...)` or `[label](http://...)`). Every link must be written as a raw, fully expanded, clickable URL:
  - File URL: `https://drive.google.com/file/d/<unique_drive_id>/view`
  - Folder URL: `https://drive.google.com/drive/folders/<unique_drive_id>`
- Use clean plain-text headings, bullet lists, and aligned key-value blocks that survive copy-paste into plain-text email, terminal logs, or another LLM chat without losing URLs or IDs.

### `legacy_inline_unlinked` (DEPRECATED — Opt-In Override Only)

- Retained strictly for backward compatibility when explicitly requested via `--mode legacy_inline_unlinked`.
- Always emits a deprecation warning (`WARN_DEPRECATED_MODE`) during linting.
- Still enforces zero local path leaks, verified Drive IDs, mandatory Turn PDF, and zero shard truncation.

---

## 2. Drive-First + Auto-Push + `< 8 MB` Sharding Rule

1. **Drive-First SSoT**: Every file referenced in an OpenSpec output MUST exist on Google Drive before the response is emitted.
2. **Zero Local Path Leaks**: NEVER reference local sandbox or container paths in user-facing or cross-play output, including:
   - `/working_dir/...`
   - `/tmp/...`
   - `/dev/shm/...`
   - `artifacts/file_generation/...`
3. **Auto-Push & `< 8 MB` Sharding**:
   - Any workspace file `> 7.5 MB` (strictly `< 8 MB` per shard) MUST be packaged and sharded via `scripts/openspec_drive_packager.py package`.
   - Every shard (`<filename>.part001.shard`, `<filename>.part002.shard`, ...), its `<filename>.SHARD_MANIFEST.json`, and the standalone `reassemble_shards.py` helper MUST be uploaded to Google Drive.
   - **Zero Truncation**: EVERY SINGLE SHARD uploaded to Drive MUST be explicitly listed in the output with its full 4-part validated Drive reference. Never collapse shards into ranges like `part001..part006` or `...and 4 more shards`.

---

## 3. Mandatory 4-Part Validated Drive Reference Format (Zero Hallucinations)

Every Google Drive file or folder referenced in an OpenSpec output MUST display all 4 verified elements from the turn's Drive manifest:

```text
- Filename: <exact filename>
  Full Drive Path: My Drive / ... / <folder>
  Drive ID: "<unique_drive_id>"
  URL: https://drive.google.com/file/d/<unique_drive_id>/view
```

For folders:

```text
- Filename: <exact folder name>
  Full Drive Path: My Drive / ... / <folder>
  Drive ID: "<unique_drive_id>"
  URL: https://drive.google.com/drive/folders/<unique_drive_id>
```

### Verification Rules

- **Filename**: Exact Drive filename (or folder name), matching the manifest character-for-character.
- **Full Drive Path**: Complete hierarchy starting at `My Drive` (e.g., `My Drive / OpenSpec / Bay_27 / Turn_04`).
- **Drive ID**: Explicitly quoted (`"<unique_drive_id>"`) and verified against the Drive manifest returned by actual Drive tool calls—never guessed, recalled from memory, or invented.
- **URL**: Raw, fully expanded, clickable Google Drive URL matching the verified Drive ID.

---

## 4. Mandatory Turn PDF Rule

Every single OpenSpec turn—whether it produces images, text, specs, or file links—MUST:

1. Generate a **Turn PDF** summarizing and capturing the turn's decisions, references, and artifacts.
2. Upload the Turn PDF to Google Drive (auto-sharding if `> 7.5 MB`).
3. Include the Turn PDF's complete **4-part validated Drive reference** in the turn output.
4. Record the Turn PDF in the Drive manifest (`turn_pdf_id` and `is_turn_pdf: true`).

---

## 5. Hard Output Linter Gate

Before delivering any OpenSpec output, run the deterministic linter against the drafted output file and verified Drive manifest:

```bash
python3 -B scripts/openspec_crossplay_linter.py \
  --output-file <draft_output.txt> \
  --manifest <drive_manifest.json> \
  --mode terminal_plain \
  --json
```

- **Exit `0`**: Output is compliant and ready for delivery.
- **Exit `1`**: Hard gate failure. Inspect the structured `errors` list (`ERR_LOCAL_PATH_LEAK`, `ERR_HIDDEN_MARKDOWN_LINK`, `ERR_UNVERIFIED_DRIVE_ID`, `ERR_INCOMPLETE_DRIVE_REF`, `ERR_MISSING_TURN_PDF`, `ERR_TRUNCATED_SHARDS`), fix every violation, and re-run until the linter exits `0`.


> **Empirical MCP Transport Note (HTTP 413 Guard):** Raw binary shards default to **5.5 MB** (`5,767,168` bytes) so Base64 wire payloads (`~7.68 MB`) stay safely under the `8 MB` Drive MCP upload ceiling while strictly satisfying the `< 8 MB` shard law.
