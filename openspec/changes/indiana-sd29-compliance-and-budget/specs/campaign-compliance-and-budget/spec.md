# Specification: Campaign Compliance and Budget (Indiana Senate SD-29)

## Purpose

Enforce CinC-locked Indiana State Senate District 29 (`Testing_Bay_A_Indiana_Senate_Campaign` / `Hoosier Forward SD-29 Exploratory Committee`) compliance, budget, webhook alerting, and sharded voter-archive access rules across `02_IED_FILING_COMPLIANCE_MATRIX.csv`, `03_PRECINCT_BUDGET_MODEL.json`, `CFA-11` reporting windows, and `05_PRECINCT_VOTER_MODEL_ARCHIVE.bin`.

## ADDED Requirements

### Requirement: Side-by-Side CFA-1 Early-Warning Tripwire and Statutory Filing Gate
The compliance matrix (`02_IED_FILING_COMPLIANCE_MATRIX.csv`) MUST maintain both a `$100.00` internal early-warning tripwire (`IED-003A` / `CFA-1-WARN`) and a `$500.00` enforced statutory filing gate (`IED-003B` / `CFA-1-STAT`) side-by-side, triggering internal readiness alerts above `$100.00` and starting a mandatory `10`-day noon Indiana Election Division filing clock with overdue disbursement locks above `$500.00`.

#### Scenario: Cumulative exploratory activity crosses the 100 USD internal early-warning tripwire
- **GIVEN** `Hoosier Forward SD-29 Exploratory Committee` has `$0.00` prior activity and both `IED-003A` (`$100.00` tripwire) and `IED-003B` (`$500.00` statutory gate) are active side-by-side in `02_IED_FILING_COMPLIANCE_MATRIX.csv`
- **WHEN** the ledger records `$150.00` in cumulative contributions or expenditures while remaining at or below `$500.00`
- **THEN** `IED-003A` MUST transition to `TRIPWIRE_ALERTED` and emit an internal Treasurer `CFA-1` readiness alert while `IED-003B` remains below statutory activation without locking disbursements

#### Scenario: Cumulative activity crosses the 500 USD statutory CFA-1 filing gate
- **GIVEN** `IED-003A` and `IED-003B` are tracked side-by-side in `02_IED_FILING_COMPLIANCE_MATRIX.csv`
- **WHEN** cumulative committee contributions or expenditures exceed `$500.00` (or formal `CAN-2` candidacy is declared)
- **THEN** `IED-003B` MUST activate a mandatory `10`-calendar-day `12:00 PM` noon Indianapolis statutory filing deadline for State Form 4604 (`CFA-1`) under `IC 3-9-1-3` and `IC 3-9-1-5`

#### Scenario: Unfiled CFA-1 passes the 10-day statutory deadline after crossing 500 USD
- **GIVEN** `IED-003B` (`CFA-1-STAT`) crossed `$500.00` more than `10` calendar days ago past `12:00 PM` noon Indianapolis time and no `cfa1_ied_receipt_id` is recorded
- **WHEN** a user or workflow attempts to authorize a new non-compliance expenditure
- **THEN** the compliance gate MUST reject the disbursement with `DISBURSEMENT_LOCKED` until verified `CFA-1` filing confirmation is logged

### Requirement: Partitioned Primary and General Budget Pools with Locked Reserve Floor
The `$285,000` campaign budget (`03_PRECINCT_BUDGET_MODEL.json`) SHALL partition funds into separate `PRIMARY_POOL` (`$79,800`), `GENERAL_POOL` (`$182,400`), and `LOCKED_RESERVE_FLOOR` (`$22,800`) pools across precincts `SD29-P01` through `SD29-P42`, MUST NOT operate as a single undifferentiated pool, and MUST block cross-pool draws or Reserve floor spend without authorized Phase 4 dual-signature release.

#### Scenario: Primary-phase expenditure attempts to draw from General Pool or undifferentiated balance
- **GIVEN** `03_PRECINCT_BUDGET_MODEL.json` (`v2.0.0`) partitions `$285,000` into `PRIMARY_POOL` (`$79,800`), `GENERAL_POOL` (`$182,400`), and `LOCKED_RESERVE_FLOOR` (`$22,800`)
- **WHEN** a `PHASE_3` primary canvassing or mail requisition exceeds the remaining `PRIMARY_POOL` category balance or omits an explicit `pool_id`
- **THEN** the budget engine MUST reject the requisition rather than drawing from `GENERAL_POOL` or treating `$285,000` as a single undifferentiated pool

#### Scenario: Routine requisition attempts to invade the 22800 USD Locked Reserve Floor
- **GIVEN** `LOCKED_RESERVE_FLOOR` holds `$22,800` (`8.0%` of `$285,000`) in locked status
- **WHEN** a spending request targets `LOCKED_RESERVE_FLOOR` outside the final `14`-day `PHASE_4` rapid-response window or lacks dual `Campaign Manager` and `Treasurer` sign-off
- **THEN** the ledger MUST reject the draw with `ERR_RESERVE_FLOOR_LOCKED` and preserve the full `$22,800` Reserve balance

#### Scenario: Authorized final-14-day Phase 4 rapid-response unlock on Locked Reserve Floor
- **GIVEN** the campaign is within the final `14` days of `PHASE_4` General Election persuasion/turnout across `SD29-P01`..`SD29-P42` and closeout solvency is verified
- **WHEN** both `Campaign Manager` and `Treasurer` submit signed Reserve release approvals for a rapid-response drop
- **THEN** the ledger SHALL unlock only the approved tranche from `LOCKED_RESERVE_FLOOR` and record an immutable dual-signature audit entry

### Requirement: Automated CFA-11 48-Hour Large-Contribution Treasurer-Alert Webhook
During the `25`-day pre-primary (`IED-007` / `CFA-11-PP`) and `25`-day pre-general (`IED-009` / `CFA-11-PE`) windows ending `48` hours before election day, the compliance system MUST verify HMAC-signed contribution events and dispatch an automated Treasurer-alert webhook within `60` seconds whenever a single or cumulative window contribution, in-kind receipt, or candidate loan from one contributor reaches `>= $1,000.00` (`IC 3-9-5-20.1`).

#### Scenario: Single 1000 USD or greater contribution arrives inside the 25-day pre-election window
- **GIVEN** the current timestamp falls within the active `25`-day-to-`48`-hour `IED-007` (`CFA-11-PP`) or `IED-009` (`CFA-11-PE`) statutory window
- **WHEN** an HMAC-verified contribution, in-kind receipt, or candidate self-loan of `$1,250.00` is accepted
- **THEN** the system MUST emit a signed `cfa11.treasurer_alert.triggered` webhook within `60` seconds setting `filing_deadline_utc = accepted_at_utc + 48h`, verifying contributor occupation (`IC 3-9-5-14`), and staging an electronic `CFA-11` filing packet for `campaignfinance.in.gov`

#### Scenario: Multiple sub-1000 USD contributions from one donor aggregate to 1000 USD in window
- **GIVEN** contributor `donor_in_00419` previously contributed `$600.00` earlier inside the same `25`-day `IED-009` (`CFA-11-PE`) pre-general window
- **WHEN** an additional `$450.00` contribution from `donor_in_00419` is accepted inside that window, bringing the window aggregate to `$1,050.00`
- **THEN** the webhook engine MUST fire `cfa11.treasurer_alert.triggered` with `window_aggregate_cents: 105000` and start the `48`-hour `CFA-11` filing countdown

#### Scenario: Unacknowledged CFA-11 Treasurer alert reaches T+24h and T+36h escalation gates
- **GIVEN** a `cfa11.treasurer_alert.triggered` event was emitted and no `ied_cfa11_confirmation_number` has been recorded
- **WHEN** elapsed time reaches `24` hours (`24h` remaining) or `36` hours (`12h` remaining) prior to `filing_deadline_utc`
- **THEN** the alerting engine MUST dispatch escalating multi-role reminders to `Treasurer`, `Campaign Manager`, and `Compliance Counsel` so filing completes before the `$50/day` penalty clock (`IC 3-9-4-16`) activates

### Requirement: On-Demand Precinct Shard Reassembly and Post-Proof SQLite Index Deferral
For the proof run, downstream analytics and verification jobs MUST access `05_PRECINCT_VOTER_MODEL_ARCHIVE.bin` (`10,695,475` bytes) strictly via on-demand execution of `reassemble_shards.py` against `05_PRECINCT_VOTER_MODEL_ARCHIVE.bin.SHARD_MANIFEST.json` with SHA-256 verification, and the specification MUST record the summary SQLite index (`05_PRECINCT_VOTER_MODEL_SUMMARY.sqlite`) as a `DEFERRED_POST_PROOF` optimization (`OPT-POST-PROOF-01`).

#### Scenario: Proof-run analytics job rehydrates sharded 10.2 MB precinct archive on demand
- **GIVEN** `05_PRECINCT_VOTER_MODEL_ARCHIVE.bin.part001.shard` (`5,767,168` bytes), `05_PRECINCT_VOTER_MODEL_ARCHIVE.bin.part002.shard` (`4,928,307` bytes), and `05_PRECINCT_VOTER_MODEL_ARCHIVE.bin.SHARD_MANIFEST.json` are staged locally
- **WHEN** a proof-run analytics job invokes `reassemble_shards.py --manifest 05_PRECINCT_VOTER_MODEL_ARCHIVE.bin.SHARD_MANIFEST.json` targeting an ephemeral scratch directory
- **THEN** `reassemble_shards.py` MUST validate both per-shard SHA-256 digests and the restored `10,695,475`-byte archive SHA-256 (`4c932464e1a822e23fe47c540939d712df61aa5b2fdd9b5780fc7c40c6e93f9b`) before exposing the dataset and clean up scratch output afterward

#### Scenario: Corrupted or missing precinct archive shard fails closed during on-demand reassembly
- **GIVEN** one shard of `05_PRECINCT_VOTER_MODEL_ARCHIVE.bin` is missing or its SHA-256 digest does not match `05_PRECINCT_VOTER_MODEL_ARCHIVE.bin.SHARD_MANIFEST.json`
- **WHEN** `reassemble_shards.py` executes on-demand reassembly
- **THEN** `reassemble_shards.py` MUST abort with a non-zero exit code (`exit 1`) and refuse to emit an unverified binary to downstream precinct models

#### Scenario: Proof-run workflow checks summary SQLite index status
- **GIVEN** `Testing_Bay_A_Indiana_Senate_Campaign` is executing within the proof-run boundary
- **WHEN** an operator or automated task inspects archival indexing requirements for `05_PRECINCT_VOTER_MODEL_ARCHIVE.bin`
- **THEN** the workspace MUST report `05_PRECINCT_VOTER_MODEL_SUMMARY.sqlite` (`OPT-POST-PROOF-01`) as `DEFERRED_POST_PROOF` and generate zero `.sqlite` summary sidecars during the proof run
