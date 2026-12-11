# Quickstart — OpenSpec Explore (v2.0.0)

1. Say: `Let's openspec-explore Bay 27` (or switch to voice after Keep seed is pinned).
2. Walk through open trade-offs with zero live mutations.
3. Say: `Crystallize into OpenSpec proposal` to generate, Git-commit, and `--strict` validate with `scripts/openspec_spark_validator.py`.
4. Package outputs (`< 8 MB` shards via `scripts/openspec_drive_packager.py package`), generate the mandatory Turn PDF, and upload all artifacts to Google Drive.
5. Run `scripts/openspec_crossplay_linter.py --output-file <draft.txt> --manifest <drive_manifest.json> --mode terminal_plain` until it exits `0`, then deliver the copy-paste-safe cross-play output with full 4-part validated Drive references.
