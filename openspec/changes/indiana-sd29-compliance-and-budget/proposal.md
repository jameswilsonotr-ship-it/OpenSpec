# Proposal: Indiana Senate SD-29 Dual-Threshold CFA-1 Compliance, Partitioned Budget Pools, CFA-11 48-Hour Webhook, and On-Demand Shard Reassembly

## Why

Reconnaissance across `Testing_Bay_A_Indiana_Senate_Campaign` (`Hoosier Forward SD-29 Exploratory Committee`) surfaced four architectural tensions: a `$100` vs. `$500` `CFA-1` threshold split between `02_IED_FILING_COMPLIANCE_MATRIX.csv` and statutory review, an undifferentiated `$285,000` budget pool in `03_PRECINCT_BUDGET_MODEL.json` vulnerable to primary-phase burn, manual `CFA-11` 48-hour large-contribution monitoring during pre-election windows (`IC 3-9-5-20.1`), and uncodified access policy for the sharded `10.2 MB` `05_PRECINCT_VOTER_MODEL_ARCHIVE.bin` dataset. Locking CinC Bunny's four `2026-12-11` decisions establishes an unambiguous contract for proof-run execution without premature database bloat or compliance blind spots.

## What Changes

- **Dual-Threshold `CFA-1` Compliance Matrix (`IED-003A` & `IED-003B`)**: Replace single-row `IED-003` ambiguity in `02_IED_FILING_COMPLIANCE_MATRIX.csv` with two side-by-side rows: `IED-003A` (`CFA-1-WARN`) keeping `$100` cumulative receipts/expenditures as the internal early-warning tripwire, and `IED-003B` (`CFA-1-STAT`) enforcing `$500` cumulative receipts/expenditures as the statutory filing gate (`10`-day noon Indiana Election Division deadline under `IC 3-9-1-3` / `IC 3-9-1-4` / `IC 3-9-1-5`).
- **BREAKING — Partitioned Primary & General Budget Pools with Locked Reserve Floor**: Refactor `03_PRECINCT_BUDGET_MODEL.json` (`v1.0.0` to `v2.0.0`) out of a single undifferentiated `$285,000` pool across `SD29-P01` through `SD29-P42` into three segregated ledger partitions: `PRIMARY_POOL` (`$79,800` / `28.0%`), `GENERAL_POOL` (`$182,400` / `64.0%`), and `LOCKED_RESERVE_FLOOR` (`$22,800` / `8.0%`), prohibiting cross-pool draws or Reserve invasion without formal release gates.
- **Automated `CFA-11` 48-Hour Treasurer-Alert Webhook Specification**: Introduce an event-driven HMAC-SHA256 contribution webhook (`POST /webhooks/v1/contributions/ingest` -> outbound `cfa11.treasurer_alert.triggered` webhook) covering `IED-007` (`CFA-11-PP`, 25-day pre-primary window) and `IED-009` (`CFA-11-PE`, 25-day pre-general window). Any single contribution, in-kind receipt, or candidate self-loan (or single-contributor window aggregate) `>= $1,000` triggers an immediate Treasurer alert, occupation-capture check (`IC 3-9-5-14`), `48-hour` statutory countdown (`IC 3-9-5-20.1`), `T+24h`/`T+36h` unacknowledged escalations, and twice-daily ledger reconciliation fail-safe.
- **On-Demand `reassemble_shards.py` Archive Access & Deferred Post-Proof SQLite Index**: Lock proof-run analytics and verification reads of `05_PRECINCT_VOTER_MODEL_ARCHIVE.bin` (`10,695,475` bytes, SHA-256 `4c932464e1a822e23fe47c540939d712df61aa5b2fdd9b5780fc7c40c6e93f9b`) to on-demand SHA-256-verified rehydration via `reassemble_shards.py` across `.part001.shard` (`5,767,168` bytes) and `.part002.shard` (`4,928,307` bytes), while explicitly recording the summary SQLite index (`05_PRECINCT_VOTER_MODEL_SUMMARY.sqlite`) as `DEFERRED_POST_PROOF` (`OPT-POST-PROOF-01`).

## Capabilities

### New Capabilities
- `campaign-compliance-and-budget`: Dual `$100` early-warning / `$500` statutory `CFA-1` compliance gating (`IED-003A`/`IED-003B`), segregated `PRIMARY_POOL` / `GENERAL_POOL` / `LOCKED_RESERVE_FLOOR` `$285,000` budget accounting across `SD29-P01`..`SD29-P42`, automated 48-hour `CFA-11` Treasurer-alert webhook dispatch (`IED-007`/`IED-009`), and on-demand `reassemble_shards.py` shard reassembly with explicit post-proof SQLite index deferral.

### Modified Capabilities
<!-- No pre-existing baseline capabilities exist under openspec/specs/ in this repository. -->

## Impact

- **Compliance Artifacts (`02_IED_FILING_COMPLIANCE_MATRIX.csv`, `01_CAMPAIGN_CHARTER_IN_SD29.md`)**: Splits `IED-003` into side-by-side `IED-003A` (`$100` internal tripwire) and `IED-003B` (`$500` statutory gate) rows and wires `IED-007` (`CFA-11-PP`) and `IED-009` (`CFA-11-PE`) to the automated Treasurer-alert webhook SLA.
- **Budget Model (`03_PRECINCT_BUDGET_MODEL.json`)**: Bumps schema to `2.0.0`, adding `pool_partitions_usd` (`PRIMARY_POOL: 79800`, `GENERAL_POOL: 182400`, `LOCKED_RESERVE_FLOOR: 22800`) and per-precinct `primary_allocation_usd` / `general_allocation_usd` fields across all `42` precincts (`SD29-P01`..`SD29-P42`) while preserving exact `$285,000` category totals.
- **Webhook & Treasurer Ops (`04_FIELD_AND_DIGITAL_OPS_CHECKLIST.md`)**: Defines inbound processor webhook authentication, idempotency, rolling contributor aggregation, outbound Treasurer alert payload, and `campaignfinance.in.gov` manual e-filing confirmation handoff to avoid `$50/day` (`$1,000` max) civil penalties (`IC 3-9-4-16`).
- **Sharded Data Pipeline (`shards/reassemble_shards.py`, `05_PRECINCT_VOTER_MODEL_ARCHIVE.bin.SHARD_MANIFEST.json`)**: Zero new runtime dependencies or `.sqlite` sidecars during the proof run; `OPT-POST-PROOF-01` (`05_PRECINCT_VOTER_MODEL_SUMMARY.sqlite`) is formally parked until proof-run sign-off.
