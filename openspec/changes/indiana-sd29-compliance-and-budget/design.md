# Design: Testing Bay A (Indiana Senate SD-29) Compliance, Budget, Webhook, and Shard Reassembly Architecture

## Context

`Testing_Bay_A_Indiana_Senate_Campaign` models `Hoosier Forward SD-29 Exploratory Committee` across `42` Indiana State Senate District 29 precincts (`SD29-P01` through `SD29-P42`; `74,846` registered voters, `48,500` projected general turnout, `51.5%` / `24,978`-vote win goal, `$285,000` total budget). During the `2026-12-11` OpenSpec Explore proof run, all workspace artifacts were validated and the `10,695,475`-byte (`10.2 MB`) binary voter archive (`05_PRECINCT_VOTER_MODEL_ARCHIVE.bin`) was split below the `< 8 MB` Drive ceiling into two verified shards (`5,767,168` bytes + `4,928,307` bytes) accompanied by `05_PRECINCT_VOTER_MODEL_ARCHIVE.bin.SHARD_MANIFEST.json` and `reassemble_shards.py`. CinC Bunny subsequently locked all four open architectural decisions (`D1`–`D4`) for compilation into a strict spec-driven change package.

## Goals / Non-Goals

**Goals:**
- Represent both the `$100` internal early-warning `CFA-1` tripwire (`IED-003A`) and the `$500` statutory `CFA-1` gate (`IED-003B`) side-by-side in `02_IED_FILING_COMPLIANCE_MATRIX.csv` with deterministic ledger state transitions.
- Partition the `$285,000` budget in `03_PRECINCT_BUDGET_MODEL.json` into non-fungible `PRIMARY_POOL` (`$79,800`), `GENERAL_POOL` (`$182,400`), and `LOCKED_RESERVE_FLOOR` (`$22,800`) pools that reconcile dollar-for-dollar with all five baseline expense categories and `42` precincts.
- Specify an end-to-end automated `CFA-11` 48-hour Treasurer-alert webhook contract covering `IED-007` (`CFA-11-PP`) and `IED-009` (`CFA-11-PE`) with cryptographic signature verification, rolling single-contributor aggregation (`>= $1,000`), escalation timers, and batch fail-safe reconciliation.
- Enforce on-demand, SHA-256-verified binary rehydration of `05_PRECINCT_VOTER_MODEL_ARCHIVE.bin` via `reassemble_shards.py` for the proof run while recording the lightweight summary SQLite index as an explicit `DEFERRED_POST_PROOF` optimization.

**Non-Goals:**
- Materializing or syncing a `05_PRECINCT_VOTER_MODEL_SUMMARY.sqlite` database during the proof run (`OPT-POST-PROOF-01` is strictly deferred post-proof).
- Unattended robotic submission to `campaignfinance.in.gov` without human Treasurer review and attestation (Indiana law places personal civil/criminal liability on the committee Treasurer under `IC 3-9-4-16` and `IC 3-14-1-13`).
- Permitting single-pool cross-phase budget borrowing or automatic Reserve drawdown when Primary or General categories reach `100%` utilization.

## Decisions

### Decision 1 (D1): Side-by-Side `$100` Internal Tripwire and `$500` Statutory Gate for `CFA-1`
- **Choice**: Split `IED-003` into two co-existing compliance rows in `02_IED_FILING_COMPLIANCE_MATRIX.csv` that evaluate concurrently against cumulative committee receipts and expenditures (`max(cumulative_receipts_usd, cumulative_expenditures_usd)`):
  1. `IED-003A` (`form_code: CFA-1-WARN`, `threshold_type: INTERNAL_EARLY_WARNING_TRIPWIRE`, `threshold_usd: 100.00`): Fires immediately when cumulative receipts or expenditures exceed `$100.00`. Transitions committee status to `TRIPWIRE_ALERTED`, dispatches a pre-filing readiness checklist (verify `IED-001` `IRS-SS4` EIN, depository bank account, Treasurer appointment, and draft State Form 4604 `CFA-1`), and imposes zero disbursement freeze.
  2. `IED-003B` (`form_code: CFA-1-STAT`, `threshold_type: STATUTORY_FILING_GATE`, `threshold_usd: 500.00`): Fires when cumulative receipts or expenditures exceed `$500.00` (or upon formal `CAN-2` candidacy declaration). Starts the mandatory `10`-calendar-day (`12:00 PM` noon Indianapolis time, `America/Indiana/Indianapolis`) statutory filing countdown (`IC 3-9-1-3` / `IC 3-9-1-4` / `IC 3-9-1-5`). If `cfa1_ied_receipt_id` is absent at the noon deadline, the ledger transitions to `DISBURSEMENT_LOCKED` and blocks outbound non-compliance payments until `CFA-1` filing confirmation is recorded.
- **Rationale**: Keeping `$100` as an internal early-warning tripwire alongside the enforced `$500` statutory gate resolves the charter-vs.-recon discrepancy without discarding operational early warning—ensuring bank, EIN, and State Form 4604 paperwork are pre-staged well before statutory exposure.
- **Alternatives Considered**:
  - *Single `$500` row only*: Rejected because CinC Bunny explicitly locked keeping `$100` side-by-side as the internal early-warning tripwire, and Indiana's `$100` vs. `$500` salary-based statutory distinction (`IC 3-5-2-6` vs. `IC 3-9-1-5.5`) makes early `$100` readiness essential.
  - *Single `$100` hard freeze*: Rejected because freezing exploratory setup at `$100` conflates internal readiness alerting with the locked `$500` statutory enforcement gate.

### Decision 2 (D2): Partitioned Primary and General Pools with Hard-Locked Reserve Floor
- **Choice**: Upgrade `03_PRECINCT_BUDGET_MODEL.json` from a single undifferentiated `$285,000` pool to three segregated ledger pools (`PRIMARY_POOL`, `GENERAL_POOL`, `LOCKED_RESERVE_FLOOR`) with exact category conservation:

| Expense Category | Baseline Total (`v1.0.0`) | Share (`%`) | `PRIMARY_POOL` (`28.0%`) | `GENERAL_POOL` (`64.0%`) | `LOCKED_RESERVE_FLOOR` (`8.0%`) |
|---|---|---|---|---|---|
| `Field/Canvassing` | `$85,500` | `30.0%` | `$25,650` | `$59,850` | `$0` |
| `Digital/Direct Mail` | `$102,600` | `36.0%` | `$28,500` | `$74,100` | `$0` |
| `Compliance/Legal` | `$22,800` | `8.0%` | `$9,120` | `$13,680` | `$0` |
| `Staff` | `$51,300` | `18.0%` | `$16,530` | `$34,770` | `$0` |
| `Reserve` | `$22,800` | `8.0%` | `$0` | `$0` | `$22,800` |
| **Total (`USD`)** | **`$285,000`** | **`100.0%`** | **`$79,800`** | **`$182,400`** | **`$22,800`** |

- **Enforcement Rules**:
  - Every requisition/encumbrance carries a mandatory `pool_id` (`PRIMARY_POOL`, `GENERAL_POOL`, or `LOCKED_RESERVE_FLOOR`) and `election_phase` (`PHASE_1`..`PHASE_5`).
  - Pre-primary (`PHASE_1`–`PHASE_3`) field and media draws debit `PRIMARY_POOL` exclusively; `GENERAL_POOL` funds (`$182,400`) are ring-fenced for `PHASE_4` general-election persuasion/GOTV across `SD29-P01`..`SD29-P42` (`24,978`-vote target) and `PHASE_5` closeout compliance.
  - `LOCKED_RESERVE_FLOOR` (`$22,800`) rejects `100%` of standard draw requests (`ERR_RESERVE_FLOOR_LOCKED`). Unlocking any portion requires: (a) active `PHASE_4` final-14-day window (or post-election statutory audit contingency), (b) dual cryptographic/audit approval from `Campaign Manager` and `Treasurer`, and (c) solvency verification retaining post-election closeout coverage.
  - Unspent `PRIMARY_POOL` surplus after Pre-Primary `CFA-4-PP` reconciliation may roll forward into `GENERAL_POOL` only via an explicit, immutable `POST_PRIMARY_ROLLOVER` journal entry after Primary Election Day—never in reverse.

### Decision 3 (D3): Automated `CFA-11` 48-Hour Treasurer-Alert Webhook Specification
- **Choice**: Embed an event-driven webhook pipeline coupled with a twice-daily ledger reconciliation safety net for `IED-007` (`CFA-11-PP`) and `IED-009` (`CFA-11-PE`):
  - **Active Statutory Windows (`IC 3-9-5-20.1`)**:
    - `IED-007` (`CFA-11-PP`): Opens at `00:00:00` local time `25` days before Primary Election Day and closes `48` hours before Primary Election Day polls open.
    - `IED-009` (`CFA-11-PE`): Opens at `00:00:00` local time `25` days before General Election Day and closes `48` hours before General Election Day polls open.
  - **Inbound Contribution Webhook (`POST /webhooks/v1/contributions/ingest`)**:
    - Accepts payment-processor events (ActBlue, WinRed, Stripe) and manual check/wire/in-kind/candidate-loan ledger commits.
    - Authenticates via `X-SD29-Signature-256: t=<unix_epoch>,v1=<hmac_sha256_hex>` over `<unix_epoch>.<raw_json_body>` with a `300`-second clock-skew replay window and deduplicates on `event_id`.
    - Computes `window_contributor_aggregate_cents` across all accepted monetary contributions, in-kind valuations, and candidate self-loans from `contributor_canonical_id` within the active `CFA-11` window (and `calendar_ytd_aggregate_cents` for `IC 3-9-5-14` occupation validation and `IC 3-9-2-4` `$2,000` corporate/labor cap validation).
  - **Outbound Treasurer-Alert Webhook (`POST <TREASURER_ALERT_WEBHOOK_URL>`)**:
    - Triggered within `<= 60` seconds whenever a single receipt `>= $1,000.00` (`100000` cents) or a receipt pushing `window_contributor_aggregate_cents` across `>= $1,000.00` (and any subsequent `>= $1,000.00` supplemental threshold increment) is accepted inside an active `CFA-11` window.
    - Computes `filing_deadline_utc = accepted_at_utc + 48 hours`, flags `occupation_missing: true` if individual contributor occupation is blank (`IC 3-9-5-14`), generates a pre-staged `CFA-11` electronic filing packet for `campaignfinance.in.gov`, and signs the outbound payload with `X-SD29-Alert-Signature-256`.
    - Delivery & Escalation Policy: Retries HTTP `5xx`/timeout with exponential backoff (`0s`, `5m`, `15m`, `60m`); escalates to `Campaign Manager` + `Compliance Counsel` at `T+24h` (`24h` remaining) and `Candidate` + `Treasurer` critical paging at `T+36h` (`12h` remaining) until `ied_cfa11_confirmation_number` is logged. Twice-daily (`08:00` and `20:00` `America/Indiana/Indianapolis`) bank/processor batch reconciliation sweeps catch any dropped upstream processor webhook.

### Decision 4 (D4): On-Demand `reassemble_shards.py` Rehydration & Post-Proof SQLite Deferral
- **Choice**: Standardize proof-run reads of `05_PRECINCT_VOTER_MODEL_ARCHIVE.bin` (`10,695,475` bytes) exclusively through on-demand execution of `reassemble_shards.py`:
  ```bash
  python3 reassemble_shards.py \
    --manifest 05_PRECINCT_VOTER_MODEL_ARCHIVE.bin.SHARD_MANIFEST.json \
    --shards-dir <local_shards_dir> \
    --output-dir <ephemeral_job_tmp_dir>
  ```
  - Every invocation verifies per-shard SHA-256 digests (`643c08857b2e5ca730418aff102035ecf5826d57cb4c64552966c30c7a53dda2` for `.part001.shard`; `47f65abdc4ed4f0427de73e864ce74a57d7b78e6f8778766c01dc1599de50e3f` for `.part002.shard`) before concatenation and verifies restored byte length (`10,695,475`) and full-file SHA-256 (`4c932464e1a822e23fe47c540939d712df61aa5b2fdd9b5780fc7c40c6e93f9b`) before returning exit `0`. Ephemeral restored `.bin` files live strictly in job-scoped scratch directories and are unlinked upon job completion; the `< 8 MB` shards remain the single archival source of truth.
  - **Explicit Post-Proof Deferral (`OPT-POST-PROOF-01`)**: Creating a companion summary SQLite index (`05_PRECINCT_VOTER_MODEL_SUMMARY.sqlite`) for sub-second precinct/tier SQL rollups without reassembling the `10.2 MB` archive is formally logged as `status: DEFERRED_POST_PROOF` (trigger condition: post-proof sign-off or archive growth `> 50 MB` / query frequency `> 10` runs/day).

## Data Model

### 1. Compliance Matrix Side-by-Side Rows (`02_IED_FILING_COMPLIANCE_MATRIX.csv`)
```csv
filing_id,form_code,form_name,threshold_type,threshold_usd,trigger_or_deadline,statutory_ref,owner_role,status,risk_level
IED-003A,CFA-1-WARN,Candidate's Statement of Organization (Internal Early-Warning Tripwire),INTERNAL_EARLY_WARNING_TRIPWIRE,100.00,Immediate internal Treasurer readiness alert upon raising/spending > $100 (pre-stage EIN/bank/State Form 4604),IC 3-5-2-6 / Internal Ops Policy,Treasurer,MONITORING,HIGH
IED-003B,CFA-1-STAT,Candidate's Statement of Organization (Enforced Statutory Gate),STATUTORY_FILING_GATE,500.00,Mandatory IED filing by noon 10 days after raising/spending > $500 or formal candidacy declaration (locks disbursements if overdue),IC 3-9-1-3 / IC 3-9-1-4 / IC 3-9-1-5,Treasurer,NOT_STARTED,CRITICAL
```

### 2. Partitioned Budget Schema (`03_PRECINCT_BUDGET_MODEL.json` `v2.0.0`)
```json
{
  "project_id": "Testing_Bay_A_Indiana_Senate_Campaign",
  "committee_name": "Hoosier Forward SD-29 Exploratory Committee",
  "model_version": "2.0.0",
  "budget_partition_policy": "SPLIT_PRIMARY_GENERAL_WITH_LOCKED_RESERVE_FLOOR",
  "pool_partitions_usd": {
    "PRIMARY_POOL": {
      "total_usd": 79800,
      "share_pct": 28.0,
      "categories_usd": {
        "Field/Canvassing": 25650,
        "Digital/Direct Mail": 28500,
        "Compliance/Legal": 9120,
        "Staff": 16530
      }
    },
    "GENERAL_POOL": {
      "total_usd": 182400,
      "share_pct": 64.0,
      "categories_usd": {
        "Field/Canvassing": 59850,
        "Digital/Direct Mail": 74100,
        "Compliance/Legal": 13680,
        "Staff": 34770
      }
    },
    "LOCKED_RESERVE_FLOOR": {
      "total_usd": 22800,
      "share_pct": 8.0,
      "locked": true,
      "release_gate": "PHASE_4_FINAL_14D_DUAL_SIGNOFF_CM_AND_TREASURER"
    }
  }
}
```

### 3. Outbound `CFA-11` Treasurer-Alert Webhook Payload (`cfa11.treasurer_alert.triggered`)
```json
{
  "schema_version": "1.0.0",
  "event_id": "evt_cfa11_20280418_0001",
  "event_type": "cfa11.treasurer_alert.triggered",
  "project_id": "Testing_Bay_A_Indiana_Senate_Campaign",
  "committee_name": "Hoosier Forward SD-29 Exploratory Committee",
  "filing_id": "IED-007",
  "form_code": "CFA-11-PP",
  "statutory_ref": "IC 3-9-5-20.1",
  "contribution": {
    "transaction_id": "txn_actblue_99281",
    "instrument_type": "ONLINE_CONTRIBUTION",
    "amount_cents": 125000,
    "window_aggregate_cents": 125000,
    "contributor_id": "donor_in_00419",
    "contributor_type": "INDIVIDUAL",
    "occupation_recorded": true,
    "accepted_at_utc": "2028-04-18T15:10:00Z"
  },
  "sla": {
    "filing_window_hours": 48,
    "filing_deadline_utc": "2028-04-20T15:10:00Z",
    "escalation_t24h_utc": "2028-04-19T15:10:00Z",
    "escalation_t36h_utc": "2028-04-20T03:10:00Z",
    "filing_portal_url": "https://campaignfinance.in.gov"
  }
}
```

### 4. Deferred Post-Proof Optimization Record (`OPT-POST-PROOF-01`)
```yaml
optimization_id: OPT-POST-PROOF-01
target_artifact: 05_PRECINCT_VOTER_MODEL_SUMMARY.sqlite
parent_sharded_archive: 05_PRECINCT_VOTER_MODEL_ARCHIVE.bin
proof_run_access_method: "python3 reassemble_shards.py --manifest 05_PRECINCT_VOTER_MODEL_ARCHIVE.bin.SHARD_MANIFEST.json"
status: DEFERRED_POST_PROOF
promotion_criteria: "Approve only after Testing Bay A proof-run sign-off or when precinct archive exceeds 50 MB / 10 daily queries."
```

## Risks / Trade-offs

- **Statutory `$100` vs. `$500` Interpretation Drift** -> *Mitigation*: Keeping `IED-003A` (`$100` internal tripwire) active alongside `IED-003B` (`$500` statutory gate) guarantees the Treasurer prepares `CFA-1` paperwork at `$100` and can file early before ever reaching `$500`.
- **Payment-Processor Webhook Delivery Drop During 25-Day Pre-Election Surge** -> *Mitigation*: Pair real-time HMAC webhooks with idempotent retry queues (`0s`, `5m`, `15m`, `60m`), `T+24h`/`T+36h` unacknowledged escalations, and twice-daily (`08:00`/`20:00` local) batch bank/processor reconciliation jobs.
- **Repeated `10.2 MB` Binary Reassembly I/O Overhead** -> *Mitigation*: Reading and SHA-256 hashing `10,695,475` bytes in Python 3 stdlib completes in `< 50 ms` on local scratch storage, eliminating dual-write sync bugs between `.shard` files and a premature SQLite index during the proof run.
