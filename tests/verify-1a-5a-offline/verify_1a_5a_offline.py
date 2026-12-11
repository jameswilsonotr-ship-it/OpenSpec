#!/usr/bin/env python3
"""
verify_1a_5a_offline.py
Zero-dependency, 100% offline CI verification suite for CinC Bunny & Olivia Locked Decisions 1A-5A.
Designed for fresh Antigravity and GitHub Actions CI runners (< 2.0s budget, <= 7.5 MB package).
"""
import argparse
import hashlib
import json
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

SUITE_ROOT = Path(__file__).resolve().parent
EXPECTED_11_VIEWS = {
    "v_anatomical_exposure_by_garment",
    "v_d1_to_d8_24substep_catalog",
    "v_garment_full_lineage",
    "v_knowledge_graph_triples",
    "v_material_and_engine_matrix",
    "v_active_modular_recomposition",
    "v_deterministic_contextual_bulk",
    "v_federated_character_canon_current",
    "v_federated_emoji_jerseys_and_mascots",
    "v_federated_hitl_and_render_gaps",
    "v_federated_skill_trees_and_eurekas",
}

EXPECTED_REQUIRED_TRIGGERS = {
    "trg_block_retired_fork_writes",
    "trg_guard_interaction_rules_insert",
    "trg_guard_interaction_rules_update",
    "trg_guard_angela_immutable_bulk_ins",
    "trg_guard_angela_immutable_bulk_upd",
    "trg_guard_individual_d1_d8_invariants",
    "trg_guard_bunny_olivia_dna_lock_ins",
    "trg_guard_bunny_olivia_dna_lock",
    "trg_guard_3a_wedding_sculpt_locks",
    "trg_guard_4a_core_d1_d7_promotion_ins",
    "trg_guard_4a_core_d1_d7_promotion_upd",
}

REQUIRED_LEAF_TABLES = (
    "character_core_identity",
    "character_attributes_bitemporal",
    "character_d1_d8_isolates_and_gaps",
    "character_skill_tree_nodes",
    "character_expression_and_mode_packs",
)


def resolve_bay21_federation_mode(master_db: Path, leaf_dir: Path, batch_size: int = 8) -> dict:
    mconn = sqlite3.connect(f"file:{master_db}?mode=ro", uri=True)
    manifest_rows = mconn.execute(
        "SELECT individual_id, repo_slug, leaf_sha256 FROM federated_leaf_manifest ORDER BY individual_id"
    ).fetchall()

    missing_files = []
    empty_table_leaves = []
    hash_mismatches = []
    render_gap_leaves = []
    valid_leaves = []

    for iid, slug, expected_sha in manifest_rows:
        fn = slug.replace("-", "_") + ".sqlite"
        fpath = leaf_dir / fn
        if not fpath.exists() or fpath.stat().st_size == 0:
            missing_files.append(slug)
            continue
        actual_sha = hashlib.sha256(fpath.read_bytes()).hexdigest()
        if actual_sha != expected_sha:
            hash_mismatches.append(slug)
        lconn = sqlite3.connect(f"file:{fpath}?mode=ro", uri=True)
        empty_tbls = []
        for tbl in REQUIRED_LEAF_TABLES:
            exists = lconn.execute(
                "SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name=?", (tbl,)
            ).fetchone()[0]
            if not exists or lconn.execute(f'SELECT COUNT(*) FROM "{tbl}"').fetchone()[0] == 0:
                empty_tbls.append(tbl)
        gaps = lconn.execute(
            "SELECT COUNT(*) FROM character_d1_d8_isolates_and_gaps WHERE approval_status='NEEDS_RENDER'"
        ).fetchone()[0]
        lconn.close()
        if empty_tbls:
            empty_table_leaves.append((slug, empty_tbls))
        elif gaps > 0:
            render_gap_leaves.append((slug, gaps))
        else:
            valid_leaves.append((iid, slug, fpath))

    if (
        len(manifest_rows) != 22
        or missing_files
        or empty_table_leaves
        or hash_mismatches
        or render_gap_leaves
        or len(valid_leaves) != 22
    ):
        mconn.close()
        return {
            "federation_mode": "EXPORT_ONLY",
            "live_attach_permitted": False,
            "hydrated_count": len(valid_leaves),
            "required_count": 22,
            "missing_files": missing_files,
            "empty_table_leaves": empty_table_leaves,
            "hash_mismatches": hash_mismatches,
            "render_gap_leaves": render_gap_leaves,
            "federated_rows": [],
        }

    federated_rows = []
    for start in range(0, len(valid_leaves), batch_size):
        batch = valid_leaves[start : start + batch_size]
        aliases = []
        for idx, (iid, slug, fpath) in enumerate(batch):
            alias = f"leaf_{idx}"
            mconn.execute(f"ATTACH DATABASE ? AS {alias}", (f"file:{fpath}?mode=ro",))
            aliases.append(alias)
        union_sql = " UNION ALL ".join(
            f"SELECT individual_id, display_name, skin_or_coat_hex, d5_ink_chirality_lock FROM {a}.character_core_biometrics"
            for a in aliases
        )
        federated_rows.extend(mconn.execute(union_sql).fetchall())
        for alias in aliases:
            mconn.execute(f"DETACH DATABASE {alias}")

    mconn.close()
    return {
        "federation_mode": "LIVE_ATTACH",
        "live_attach_permitted": True,
        "hydrated_count": 22,
        "required_count": 22,
        "batches_executed": (22 + batch_size - 1) // batch_size,
        "federated_rows": federated_rows,
    }


class TestDecisions1ATo5A(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmpdir = Path(tempfile.mkdtemp(prefix="vesper_1a_5a_ci_"))
        fixture_master = SUITE_ROOT / "fixtures" / "vesper_wedding_master_1a_5a_fixture.sqlite"
        if not fixture_master.exists():
            sys.path.insert(0, str(SUITE_ROOT / "fixtures"))
            import seed_fixture_dbs
            seed_fixture_dbs.build_all_fixtures(cls.tmpdir)
            cls.fixture_dir = cls.tmpdir
        else:
            cls.fixture_dir = SUITE_ROOT / "fixtures"
        cls.ro_master = cls.fixture_dir / "vesper_wedding_master_1a_5a_fixture.sqlite"

    @classmethod
    def tearDownClass(cls):
        if cls.tmpdir.exists():
            shutil.rmtree(cls.tmpdir, ignore_errors=True)

    def _mutable_master_copy(self, name: str) -> sqlite3.Connection:
        dst = self.tmpdir / name
        shutil.copy2(self.ro_master, dst)
        conn = sqlite3.connect(str(dst))
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def test_1a_unified_ssot_views_triggers_and_integrity(self):
        conn = sqlite3.connect(f"file:{self.ro_master}?mode=ro", uri=True)
        fk_errors = conn.execute("PRAGMA foreign_key_check").fetchall()
        self.assertEqual(fk_errors, [], f"Expected 0 FK errors, got {fk_errors}")
        integ = conn.execute("PRAGMA integrity_check").fetchone()[0]
        self.assertEqual(integ, "ok")

        views = {
            r[0]
            for r in conn.execute("SELECT name FROM sqlite_master WHERE type='view'").fetchall()
        }
        self.assertTrue(
            EXPECTED_11_VIEWS.issubset(views),
            f"Missing restored views: {EXPECTED_11_VIEWS - views}",
        )
        for vname in sorted(EXPECTED_11_VIEWS):
            rows = conn.execute(f'SELECT * FROM "{vname}"').fetchall()
            self.assertIsInstance(rows, list, f"View {vname} failed execution")

        triggers = {
            r[0]
            for r in conn.execute("SELECT name FROM sqlite_master WHERE type='trigger'").fetchall()
        }
        self.assertTrue(
            EXPECTED_REQUIRED_TRIGGERS.issubset(triggers),
            f"Missing required triggers: {EXPECTED_REQUIRED_TRIGGERS - triggers}",
        )
        conn.close()

    def test_1a_retired_bay20_and_bay23_forks_reject_writes(self):
        conn = self._mutable_master_copy("test_1a_forks.sqlite")
        with self.assertRaises(sqlite3.IntegrityError) as ctx_b20:
            conn.execute(
                "INSERT INTO ssot_write_target_audit VALUES ('ATT-1', 'barbie_d1_d8_and_garments_v4_13_12venues_priced.sqlite', '2026-12-11T00:00:00Z')"
            )
        self.assertIn("RULE_1A_SPLIT_BRAIN_FORK_RETIRED", str(ctx_b20.exception))

        with self.assertRaises(sqlite3.IntegrityError) as ctx_b23:
            conn.execute(
                "INSERT INTO ssot_write_target_audit VALUES ('ATT-2', 'bay23_v3_11_3vault_plus20.sqlite', '2026-12-11T00:00:00Z')"
            )
        self.assertIn("RULE_1A_SPLIT_BRAIN_FORK_RETIRED", str(ctx_b23.exception))

        conn.execute(
            "INSERT INTO ssot_write_target_audit VALUES ('ATT-3', 'vesper_wedding_master_v5.0.0.sqlite', '2026-12-11T00:00:00Z')"
        )
        conn.commit()
        conn.close()

    def test_2a_export_only_enforced_when_leaves_missing_or_unhydrated(self):
        partial_dir = self.fixture_dir / "bay21_leaves_partial"
        res = resolve_bay21_federation_mode(self.ro_master, partial_dir)
        self.assertEqual(res["federation_mode"], "EXPORT_ONLY")
        self.assertFalse(res["live_attach_permitted"])
        self.assertEqual(res["missing_files"], ["char-17b-rook-m14-k9"])
        self.assertEqual(
            res["empty_table_leaves"],
            [("char-05-shauna", ["character_expression_and_mode_packs"])],
        )

    def test_2a_batched_live_attach_succeeds_when_all_22_leaves_hydrated(self):
        full_dir = self.fixture_dir / "bay21_leaves_full_22"
        res = resolve_bay21_federation_mode(self.ro_master, full_dir, batch_size=8)
        self.assertEqual(res["federation_mode"], "LIVE_ATTACH")
        self.assertTrue(res["live_attach_permitted"])
        self.assertEqual(res["hydrated_count"], 22)
        self.assertEqual(len(res["federated_rows"]), 22)
        by_id = {r[0]: r for r in res["federated_rows"]}
        self.assertEqual(by_id["IND-01-BUNNY"][2], "#F6E2D8")
        self.assertEqual(by_id["IND-02-OLIVIA"][3], "NONE (ZERO_TATTOOS_CANON_LOCK)")

    def test_3a_zero_d59877_and_zero_olivia_vine_or_3dot_in_canonical_db_and_leaves(self):
        dbs = [self.ro_master] + sorted((self.fixture_dir / "bay21_leaves_full_22").glob("*.sqlite"))
        for dbp in dbs:
            conn = sqlite3.connect(f"file:{dbp}?mode=ro", uri=True)
            tbls = [
                r[0]
                for r in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
                ).fetchall()
            ]
            for t in tbls:
                rows = conn.execute(f'SELECT * FROM "{t}"').fetchall()
                for r in rows:
                    s = " | ".join(str(v) for v in r if v is not None)
                    self.assertNotRegex(
                        s,
                        re.compile(r"d59877", re.I),
                        f"3A Violation: legacy #D59877 found in {dbp.name}::{t}: {s}",
                    )
                    if "IND-02-OLIVIA" in s or "CHR-02-OLIVIA" in s:
                        self.assertNotRegex(
                            s,
                            re.compile(r"thorny|3-dot|three-dot|vine", re.I),
                            f"3A Violation: Olivia tattoo drift found in {dbp.name}::{t}: {s}",
                        )
            conn.close()

    def test_3a_triggers_block_bunny_d59877_and_olivia_tattoos_preserving_rachel(self):
        conn = self._mutable_master_copy("test_3a_triggers.sqlite")

        with self.assertRaises(sqlite3.IntegrityError) as ctx_bny:
            conn.execute(
                "UPDATE coven_individual_d1_d8_registry SET skin_or_coat_hex = '#F6E2D8 / #D59877' WHERE individual_id = 'IND-01-BUNNY'"
            )
        self.assertIn("CANON_3A_VIOLATION_BUNNY_D59877_PURGED", str(ctx_bny.exception))

        with self.assertRaises(sqlite3.IntegrityError) as ctx_olv:
            conn.execute(
                "UPDATE coven_individual_d1_d8_registry SET d5_ink_chirality_lock = 'Folder 22B thorny-vine + 3-dot' WHERE individual_id = 'IND-02-OLIVIA'"
            )
        self.assertIn("CANON_3A_VIOLATION_OLIVIA_ZERO_TATTOOS", str(ctx_olv.exception))

        with self.assertRaises(sqlite3.IntegrityError) as ctx_sculpt:
            conn.execute(
                """INSERT INTO wedding_exaggerated_sculpt_locks VALUES (
                    'LOCK-BAD-OLV', 'IND-02-OLIVIA', 'CHR-02-OLIVIA', 'WEDDING', 1,
                    'HEAD', 'BODY', 'Mercy Snake choker + thorny-vine ink', 'NONE (ZERO_TATTOOS_CANON_LOCK)',
                    '#CCA68F', '2026-12-11T00:00:00Z'
                )"""
            )
        self.assertIn("CANON_3A_VIOLATION_OLIVIA_ZERO_TATTOOS", str(ctx_sculpt.exception))

        rachel_ink = conn.execute(
            "SELECT d5_ink_chirality_lock FROM coven_individual_d1_d8_registry WHERE individual_id = 'IND-07-RACHEL'"
        ).fetchone()[0]
        self.assertIn("vine", rachel_ink.lower())
        conn.close()

    def test_4a_human_only_cinc_bunny_promotion_for_core_d1_d7(self):
        conn = self._mutable_master_copy("test_4a_promotion.sqlite")

        conn.execute(
            """INSERT INTO minted_d1_d8_isolate_ledger VALUES (
                'ISO-D4-PROV-TEST', 'IND-02-OLIVIA', 'CHR-02-OLIVIA', 'T06_ROOFTOP', 'D4',
                'DRV_TEST_D4', NULL, '1111111111111111111111111111111111111111111111111111111111111111', 120000,
                'PROVISIONAL', 'AGENT', NULL, NULL, NULL, 'S01_AGENT', '2026-12-11T00:00:00Z', 'Agent provisional D4'
            )"""
        )

        with self.assertRaises(sqlite3.IntegrityError) as ctx_ins:
            conn.execute(
                """INSERT INTO minted_d1_d8_isolate_ledger VALUES (
                    'ISO-D6-ILLEGAL-INS', 'IND-02-OLIVIA', 'CHR-02-OLIVIA', 'T06_ROOFTOP', 'D6',
                    'DRV_ILLEGAL', NULL, '2222222222222222222222222222222222222222222222222222222222222222', 120000,
                    'APPROVED', 'SUBAGENT', 'S01_SUBAGENT', 'FAKE-AGENT-TOKEN', '2026-12-11T00:00:00Z',
                    'S01_SUBAGENT', '2026-12-11T00:00:00Z', 'Illegal agent self-approval'
                )"""
            )
        self.assertIn("RULE_4A_VIOLATION", str(ctx_ins.exception))

        with self.assertRaises(sqlite3.IntegrityError) as ctx_upd:
            conn.execute(
                """UPDATE minted_d1_d8_isolate_ledger
                   SET approval_status = 'APPROVED', actor_kind = 'AGENT', approved_by = 'VESPER_S01',
                       human_approval_token = 'AGENT-TRY-12345'
                   WHERE isolate_id = 'ISO-D4-PROV-TEST'"""
            )
        self.assertIn("RULE_4A_VIOLATION", str(ctx_upd.exception))

        conn.execute(
            """UPDATE minted_d1_d8_isolate_ledger
               SET approval_status = 'APPROVED',
                   actor_kind = 'HUMAN_CINC',
                   approved_by = 'CINC_BUNNY',
                   human_approval_token = 'BUNNY-APPROVE-20261211-D4',
                   approved_at_utc = '2026-12-11T04:10:00Z'
               WHERE isolate_id = 'ISO-D4-PROV-TEST'"""
        )
        status = conn.execute(
            "SELECT approval_status, approved_by FROM minted_d1_d8_isolate_ledger WHERE isolate_id = 'ISO-D4-PROV-TEST'"
        ).fetchone()
        self.assertEqual(status, ("APPROVED", "CINC_BUNNY"))
        conn.commit()
        conn.close()

    def test_5a_openspec_strict_validation_passes_offline(self):
        validator = SUITE_ROOT / "scripts" / "openspec_spark_validator.py"
        self.assertTrue(validator.exists(), f"Missing bundled validator at {validator}")
        proc = subprocess.run(
            [sys.executable, str(validator), str(SUITE_ROOT), "--strict", "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, f"OpenSpec strict validation failed: {proc.stdout} {proc.stderr}")
        payload = json.loads(proc.stdout)
        self.assertTrue(payload["valid"])
        self.assertEqual(payload["errors"], [])
        self.assertEqual(payload["warnings"], [])

    def test_5a_manifest_sha256_and_cold_sql_ddl_rebuild(self):
        manifest_file = SUITE_ROOT / "MANIFEST_SHA256.json"
        if manifest_file.exists():
            data = json.loads(manifest_file.read_text(encoding="utf-8"))
            for item in data["files"]:
                fp = SUITE_ROOT / item["path"]
                self.assertTrue(fp.exists(), f"Missing manifest file: {fp}")
                actual_sha = hashlib.sha256(fp.read_bytes()).hexdigest()
                self.assertEqual(actual_sha, item["sha256"], f"SHA-256 mismatch on {item['path']}")

        # Cold rebuild from raw SQL DDL into temp scratch folder
        rebuild_dir = self.tmpdir / "cold_rebuild"
        rebuild_dir.mkdir(parents=True, exist_ok=True)
        if str(SUITE_ROOT / "fixtures") not in sys.path:
            sys.path.insert(0, str(SUITE_ROOT / "fixtures"))
        import seed_fixture_dbs
        info = seed_fixture_dbs.build_all_fixtures(rebuild_dir)
        self.assertEqual(info["roster_count"], 22)
        self.assertTrue(Path(info["master_db"]).exists())


def main() -> int:
    t0 = time.perf_counter()
    ap = argparse.ArgumentParser(description="Offline 1A-5A Portable CI Verifier (< 2.0s)")
    ap.add_argument("--json", action="store_true", help="Emit machine-readable JSON receipt")
    args = ap.parse_args()

    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestDecisions1ATo5A)
    stream_buf = tempfile.SpooledTemporaryFile(mode="w+", encoding="utf-8")
    runner = unittest.TextTestRunner(stream=stream_buf, verbosity=2)
    result = runner.run(suite)
    elapsed_s = time.perf_counter() - t0

    budget_ok = elapsed_s < 2.0
    zip_candidates = list(SUITE_ROOT.glob("VESPER_1A_5A_PORTABLE_CI_TEST_*.zip"))
    zip_size = zip_candidates[0].stat().st_size if zip_candidates else None
    size_ok = True if zip_size is None else (zip_size <= 7_500_000)

    overall_pass = result.wasSuccessful() and budget_ok and size_ok
    stream_buf.seek(0)
    raw_log = stream_buf.read()

    summary = {
        "suite": "VESPER_1A_5A_PORTABLE_OFFLINE_CI",
        "version": "1.0.0",
        "date": "2026-12-11",
        "overall_status": "PASS" if overall_pass else "FAIL",
        "tests_run": result.testsRun,
        "failures": len(result.failures),
        "errors": len(result.errors),
        "elapsed_seconds": round(elapsed_s, 4),
        "max_runtime_budget_seconds": 2.0,
        "runtime_within_budget": budget_ok,
        "zip_size_bytes": zip_size,
        "max_zip_budget_bytes": 7_500_000,
        "zip_within_budget": size_ok,
    }

    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(raw_log.strip())
        print(
            f"\n[5A OFFLINE CI SUMMARY] {summary['overall_status']} | "
            f"tests={summary['tests_run']} | elapsed={summary['elapsed_seconds']:.4f}s (< 2.0s) | "
            f"zip_bytes={summary['zip_size_bytes']}"
        )
    return 0 if overall_pass else 1


if __name__ == "__main__":
    sys.exit(main())
