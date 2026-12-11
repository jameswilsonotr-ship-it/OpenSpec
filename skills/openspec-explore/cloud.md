---
schema: cloud.md/v1
name: openspec-explore
version: 2.0.0
upstream_repo: jameswilsonotr-ship-it/OpenSpec
upstream_commit: 7413e4142d8e1639f03dd718f654b771cc2b874d
archive_preference: zip
default_output_mode: terminal_plain
max_shard_mb: 7.5
mandatory_turn_pdf: true
output_linter: scripts/openspec_crossplay_linter.py
drive_packager: scripts/openspec_drive_packager.py
stylesheet: references/crossplay_output_stylesheet.md
---
# OpenSpec Explore Cloud Envelope (v2.0.0)
Conversational SDD thinking partner + Gemini Live Voice / Keep bridge + Cross-Play Output Stylesheet (`terminal_plain` default, 4-part validated Drive refs, `< 8 MB` sharding packager, mandatory Turn PDF, and hard linter gate).
