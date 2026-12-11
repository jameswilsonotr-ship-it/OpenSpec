## Why

Critical agent output (Drive IDs, keystore passwords, workflow commands, slot names, shard lists) must be copy-pasteable in one gesture. Prose wrapping, local path leaks, truncated shard ranges, and invented Drive IDs have already caused rework.

## What Changes

- Default output mode becomes `terminal_plain`.
- Every Drive reference uses the 4-part validated format (Filename, Full Drive Path, Drive ID, URL).
- Every turn emits a Turn PDF uploaded to Drive and referenced in the output.
- Files > 7.5 MB are sharded under the 8 MB ceiling; every shard is enumerated (no ranges).
- Hard linter gate rejects local path leaks, missing 4-part refs, truncated shards, and missing Turn PDF.

## Specs

See `specs/output-formatting/spec.md`.

## Tasks

- [ ] 1.1 Land Cross-Play stylesheet as the default contract
- [ ] 1.2 Wire Drive packager/sharder and Turn PDF generation
- [ ] 1.3 Enforce linter gate (13/13 tests already green in v2.0.0)
- [ ] 2.1 Document the update path for other seats
