# OpenSpec Explore Help (v2.0.0)

- Trigger conversational Explore Mode: `@openspec-explore <topic or bay>`
- Seed Google Keep before switching to Gemini Live Voice: ask to seed Keep for voice exploration.
- Harvest after voice call: ask to harvest Keep + voice activity into formal OpenSpec artifacts and validate with `scripts/openspec_spark_validator.py <project_root> --strict`.
- Package & shard artifacts `> 7.5 MB` (`< 8 MB` per shard) for Drive upload:
  `python3 -B scripts/openspec_drive_packager.py package --source-dir <dir> --staging-dir <dir> --bay-path "My Drive / ..."`
- Reassemble downloaded shards with SHA-256 verification:
  `python3 -B scripts/openspec_drive_packager.py reassemble --manifest <file>.SHARD_MANIFEST.json --shards-dir <dir> --output-dir <dir>`
- Enforce the Cross-Play Output Stylesheet (`references/crossplay_output_stylesheet.md`, default `terminal_plain`, 4-part validated Drive refs, mandatory Turn PDF, zero shard truncation) before delivery:
  `python3 -B scripts/openspec_crossplay_linter.py --output-file <draft.txt> --manifest <drive_manifest.json> --mode terminal_plain --json`
