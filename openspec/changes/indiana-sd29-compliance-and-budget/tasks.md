# Tasks: Indiana Senate SD-29 (`Testing_Bay_A_Indiana_Senate_Campaign`) Locked OpenSpec Implementation Plan

## 1. OpenSpec Workspace Scaffolding & Deterministic Validation

- [x] 1.1 Scaffold Git-backed OpenSpec workspace (`openspec/config.yaml` and `openspec/changes/indiana-sd29-compliance-and-budget/.openspec.yaml`) aligned verbatim to `Testing_Bay_A_Indiana_Senate_Campaign` (`Hoosier Forward SD-29 Exploratory Committee`).
- [x] 1.2 Author `proposal.md`, `design.md`, and `specs/campaign-compliance-and-budget/spec.md` encoding all `4` locked CinC Bunny decisions with `4`-hashtag `#### Scenario:` blocks (`12` scenarios across `4` normative requirements).
- [x] 1.3 Validate workspace with `openspec_spark_validator.py /tmp/openspec_bay_a_sd29 --strict` (`exit 0`, `0` errors, `0` warnings) and seal Git commit.

## 2. Dual-Threshold CFA-1 Compliance Matrix (`IED-003A` & `IED-003B`)

- [ ] 2.1 Split `IED-003` in `02_IED_FILING_COMPLIANCE_MATRIX.csv` into side-by-side `IED-003A` (`CFA-1-WARN`, `$100.00` internal early-warning tripwire) and `IED-003B` (`CFA-1-STAT`, `$500.00` enforced statutory gate) rows.
- [ ] 2.2 Implement cumulative receipt/expenditure evaluator triggering `TRIPWIRE_ALERTED` readiness checklist above `$100.00` and starting the `10`-day `12:00 PM` noon Indianapolis statutory clock (`DISBURSEMENT_LOCKED` on expiry) above `$500.00`.
- [ ] 2.3 Reconcile `01_CAMPAIGN_CHARTER_IN_SD29.md` Phase 2 notes to reference `IED-003A`/`IED-003B` dual-gate behavior alongside the paper Senate Statement of Economic Interests (`IC 2-2.2-2-2`) prerequisite for `CAN-2`.

## 3. Partitioned Primary, General, and Locked Reserve Budget Model (`$285,000`)

- [ ] 3.1 Upgrade `03_PRECINCT_BUDGET_MODEL.json` to `model_version: "2.0.0"` partitioning `$285,000` into `PRIMARY_POOL` (`$79,800` / `28.0%`), `GENERAL_POOL` (`$182,400` / `64.0%`), and `LOCKED_RESERVE_FLOOR` (`$22,800` / `8.0%`).
- [ ] 3.2 Add per-precinct `primary_allocation_usd` and `general_allocation_usd` breakdowns across all `42` precincts (`SD29-P01` through `SD29-P42`) conserving category sums (`Field/Canvassing` `$85,500`, `Digital/Direct Mail` `$102,600`, `Staff` `$51,300`, `Compliance/Legal` `$22,800`, `Reserve` `$22,800`).
- [ ] 3.3 Enforce ledger requisition guards rejecting cross-pool draws, pool-omitted vouchers, and unauthorized `LOCKED_RESERVE_FLOOR` draws outside dual-signed (`Campaign Manager` + `Treasurer`) final-`14`-day `PHASE_4` releases.

## 4. Automated CFA-11 48-Hour Treasurer-Alert Webhook (`IED-007` & `IED-009`)

- [ ] 4.1 Implement HMAC-SHA256 verified inbound contribution webhook handler (`POST /webhooks/v1/contributions/ingest`) with `300s` replay protection, `event_id` deduplication, and rolling single-contributor window aggregation across monetary, in-kind, and candidate loan receipts.
- [ ] 4.2 Implement outbound `cfa11.treasurer_alert.triggered` webhook dispatcher firing within `60` seconds for `>= $1,000.00` receipts/aggregates inside `IED-007` (`CFA-11-PP`) and `IED-009` (`CFA-11-PE`) `25`-day-to-`48`-hour windows (`IC 3-9-5-20.1`).
- [ ] 4.3 Configure exponential webhook retry (`0s`, `5m`, `15m`, `60m`), `T+24h` / `T+36h` unacknowledged multi-role escalations, occupation check (`IC 3-9-5-14`), and twice-daily (`08:00` / `20:00` local) batch reconciliation sweeps.

## 5. Sharded Precinct Archive Reassembly & Post-Proof SQLite Deferral

- [ ] 5.1 Wire proof-run precinct analytics readers to invoke `reassemble_shards.py --manifest 05_PRECINCT_VOTER_MODEL_ARCHIVE.bin.SHARD_MANIFEST.json` into job-scoped ephemeral scratch directories with full SHA-256 parity verification (`4c932464e1a822e23fe47c540939d712df61aa5b2fdd9b5780fc7c40c6e93f9b`) and post-job cleanup.
- [ ] 5.2 Record `OPT-POST-PROOF-01` (`05_PRECINCT_VOTER_MODEL_SUMMARY.sqlite`) as `DEFERRED_POST_PROOF` in campaign architecture metadata and enforce a proof-run guard preventing premature `.sqlite` index creation prior to post-proof review.
