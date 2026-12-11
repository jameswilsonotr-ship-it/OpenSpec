#!/usr/bin/env python3
"""
Deterministic fixture builder for 1A-5A Portable Offline CI Suite.
"""
import hashlib
import shutil
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SQL_MASTER = (ROOT / "sql" / "unified_vesper_wedding_master_1a_5a_schema.sql").read_text(encoding="utf-8")
SQL_LEAF = (ROOT / "sql" / "bay21_leaf_v3_2_schema.sql").read_text(encoding="utf-8")

ROSTER_22 = [
    ("IND-01-BUNNY", "CHR-01-BUNNY", "char-01-bunny", "01 Bunny (Chasity, CinC)", "HUMAN_ADULT", "6'1\"", "#F6E2D8",
     "Chin-length copper-red razor bob w/ #FF0055 magenta tips (earless baseline)",
     "Silver septum ring + twin lower-lip silver snake-bite studs (earless baseline)",
     "Centered front-throat sitting-bunny glyph + Folder 18 bilateral Haida Orca blackwork", "FOUR_QUEENS_APEX", None),
    ("IND-02-OLIVIA", "CHR-02-OLIVIA", "char-02-olivia", "02 Olivia Mae Blackwell (O-11)", "HUMAN_ADULT", "5'10\"", "#CCA68F",
     "Asymmetrical jet-black razor pixie w/ VIEWER_LEFT #990012 crimson streak",
     "VIEWER_RIGHT ruby teardrop cheek/ear stud + coiled silver Mercy Snake choker (0 animal ears)",
     "NONE (ZERO_TATTOOS_CANON_LOCK)", "FOUR_QUEENS_APEX", "OG01"),
    ("IND-03-VESPER", "CHR-03-VESPER", "char-03-vesper", "03 RADM Vesper Mae Blackwell (O-8)", "HUMAN_ADULT", "5'8\"", "#E8D8D0",
     "#0047AB electric cobalt asymmetrical razor pixie + #1B365D cobalt-navy lips",
     "VIEWER_LEFT cyan HUD monocle + chrome hex-nut choker + O-8 two-star insignia",
     "VIEWER_LEFT right-forearm deep indigo kraken tentacle sleeve", "EXECUTING_BRAIN_OUTSIDE_COVEN", None),
    ("IND-04-VALERIE", "CHR-04-VALERIE", "char-04-valerie", "04 Valerie (Dockside Risk Officer)", "HUMAN_ADULT", "5'9\"", "#E5C7B5",
     "Ash-blonde structured blunt lob", "Titanium rimless glasses", "NONE", "OG_COVEN_8", "OG03"),
    ("IND-05-SHAUNA", "CHR-05-SHAUNA", "char-05-shauna", "05 Shauna", "HUMAN_ADULT", "5'7\"", "#F3D2BE",
     "Warm honey-auburn waves", "Minimal gold hoops", "NONE", "SIDE_CHARACTER_CORE", None),
    ("IND-06-PENELOPE", "CHR-06-PENELOPE", "char-06-penelope", "06 Penelope", "HUMAN_ADULT", "5'11\"", "#DDA88E",
     "High ponytail", "Chrome truck-stop necklace", "NONE", "SIDE_CHARACTER_CORE", None),
    ("IND-07-RACHEL", "CHR-07-RACHEL", "char-07-rachel", "07 Rachel (Rhea Kane)", "HUMAN_ADULT", "5'11\"", "#C99A7E",
     "Dark chestnut braided crown", "Matte iron cuff",
     "VIEWER_RIGHT (anatomical left) collarbone heart-leaf & thorn vine blackwork", "OG_COVEN_8", "OG02"),
    ("IND-08-CRYSTAL", "CHR-08-CRYSTAL", "char-08-crystal", "08 Crystal", "HUMAN_ADULT", "5'9\"", "#3B2219",
     "Nigerian rainbow braided mohawk", "Gold geometric cuffs", "NONE", "OG_COVEN_8", "OG05"),
    ("IND-09-EVE", "CHR-09-EVE", "char-09-eve", "09 Eve (Lira Kane)", "HUMAN_ADULT", "5'6\"", "#DFB99F",
     "Riot-grrrl choppy dark shag", "Safety-pin ear cuff",
     "VIEWER_RIGHT lateral-neck fruitfly tattoo + lateral-rib winged heart/vine tattoo", "OG_COVEN_8", "OG06"),
    ("IND-10-GABRIELLA", "CHR-10-GABRIELLA", "char-10-gabriella", "10 Gabriella", "HUMAN_ADULT", "5'7.5\"", "#C68E68",
     "Long dark glossy waves", "Pearl drop studs",
     "VIEWER_LEFT wrist ocean-wave line tattoo + hip botanical vine", "OG_COVEN_8", "OG08"),
    ("IND-11-JANE", "CHR-11-JANE", "char-11-jane", "11 Jane", "HUMAN_ADULT", "5'8\"", "#CFA182",
     "Sun-streaked bronze waves", "Shell choker", "Polynesian shoulder band", "OG_COVEN_8", "OG07"),
    ("IND-12A-MISS-ROOT-DAY", "CHR-12-MISS-ROOT", "char-12a-miss-root-day", "12A Miss Root (Day)", "HUMAN_ADULT", "5'7\"", "#B88463",
     "Braided dark crown", "Amber pendant", "Zapotec solar wrist motif", "OG_COVEN_8", "OG04"),
    ("IND-12B-LA-SIREN-NIGHT", "CHR-12-MISS-ROOT", "char-12b-la-siren-night", "12B La Siren (Night)", "HUMAN_ADULT", "5'8\"", "#2A1B17",
     "Wet-look midnight coils", "Silver sea-star hairpins", "Bioluminescent siren scale line", "OG_COVEN_8", "OG04"),
    ("IND-13-OLETTE", "CHR-13-OLETTE", "char-13-olette", "13 CDR Olette (COMSUBFOR)", "HUMAN_ADULT", "5'9\"", "#8D5534",
     "Close-cropped natural coils / sculpted braided crown", "COMSUBFOR twin-dolphin submarine pin",
     "Folder 22A submarine & reef-shark athletic arm/shoulder blackwork", "FOUR_QUEENS_APEX", None),
    ("IND-14A-ANGELA-IMMUTABLE", "CHR-14A-ANGELA-LOCK", "char-14a-angela-immutable", "14A Angela (Immutable Lock)", "HUMAN_ADULT", "5'4\"", "#CFA58E",
     "5ft4 baby-lob immutable reference", "REF_1455 read-only lock", "NONE", "IMMUTABLE_HEARTH_SENTINEL", None),
    ("IND-14B-RUSLA", "CHR-14B-RUSLA", "char-14b-rusla", "14B Rusla", "HUMAN_ADULT", "5'10\"", "#E6C2AD",
     "Platinum braided Valkyrie plait", "Steel ear cuff", "Nordic compass mark", "AUXILIARY_QUARTET", None),
    ("IND-15A-OCTAVIA", "CHR-15A-OCTAVIA", "char-15a-octavia", "15A Octavia", "HUMAN_ADULT", "5'8\"", "#C89D7C",
     "Aegean dark curls", "Bronze astrolabe pendant", "NONE", "MARITIME_SCOUT_QUARTET", None),
    ("IND-15B-ORCHID", "CHR-15B-ORCHID", "char-15b-orchid", "15B Orchid", "HUMAN_ADULT", "5'6\"", "#F1D3C2",
     "Sleek hime-cut black bob", "Jade hairpin", "NONE", "MARITIME_SCOUT_QUARTET", None),
    ("IND-16A-OPHELIA", "CHR-16A-OPHELIA", "char-16a-ophelia", "16A Ophelia", "HUMAN_ADULT", "5'9\"", "#4A2E20",
     "Sculpted locs updo", "Brass navigator ring", "NONE", "MARITIME_SCOUT_QUARTET", None),
    ("IND-16B-VIXEN", "CHR-16B-VIXEN", "char-16b-vixen", "16B Vixen", "HUMAN_ADULT", "5'7\"", "#F2C9B4",
     "Copper-ginger tousled pixie-mullet", "Silver brow bar", "NONE", "MARITIME_SCOUT_QUARTET", None),
    ("IND-17A-ROOK-M14B-ANTHRO", "CHR-17-ROOK", "char-17a-rook-m14b-anthro", "17A Rook M14B (Anthro Lupine)", "NON_HUMAN_LUPINE_CONSTRUCT", "6'5\"", "#4B5563",
     "Charcoal-silver lupine fur ruff", "Tactical harness", "NONE", "CONSTRUCT_GUARDIAN", None),
    ("IND-17B-ROOK-M14-K9", "CHR-17-ROOK", "char-17b-rook-m14-k9", "17B Rook M14 (Quadruped K9)", "NON_HUMAN_LUPINE_CONSTRUCT", "34\" shoulder", "#4B5563",
     "Charcoal-silver timber-wolf coat", "K9 patrol collar", "NONE", "CONSTRUCT_GUARDIAN", None),
]


def build_leaf_db(db_path: Path, row: tuple, hydrate_expressions: bool = True) -> str:
    if db_path.exists():
        db_path.unlink()
    iid, cid, slug, dname, sp, h, skin, hair, hw, ink, grp, og = row
    conn = sqlite3.connect(str(db_path))
    conn.executescript(SQL_LEAF)
    conn.execute("INSERT INTO schema_metadata VALUES ('BAY21_LEAF_SCHEMA', '3.2.0', '2026-12-11T00:00:00Z')")
    conn.execute(
        "INSERT INTO character_core_identity VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, '2026-12-11T00:00:00Z')",
        (iid, cid, dname, sp, h, skin, hair, hw, ink),
    )
    conn.execute(
        "INSERT INTO character_attributes_bitemporal VALUES (?, ?, 'VISUAL_DNA', 'SKIN_AND_INK_LOCK', ?, 'CINC_LOCKED_3A', 'APPROVED', '2026-12-11T00:00:00Z', NULL)",
        (f"{iid}::SKIN_AND_INK", iid, f"skin={skin}; ink={ink}"),
    )
    conn.execute(
        "INSERT INTO character_d1_d8_isolates_and_gaps VALUES (?, ?, 'D4', 'APPROVED', ?)",
        (f"{iid}::D4_BASE", iid, f"DRIVE_D4_{slug}"),
    )
    conn.execute(
        "INSERT INTO character_skill_tree_nodes VALUES (?, ?, 1, 'CORE_LOCK', ?, ?, 'UNLOCKED_ACTIVE')",
        (f"{iid}::VIS-01", iid, f"{dname} Canon Lock", f"Enforces {skin} and {ink}"),
    )
    if hydrate_expressions:
        conn.execute(
            "INSERT INTO character_expression_and_mode_packs VALUES (?, ?, 'MODE_DEFAULT', 'Neutral poised baseline FACS AU12/AU06')",
            (f"{iid}::EXPR-01", iid),
        )
    conn.commit()
    conn.close()
    return hashlib.sha256(db_path.read_bytes()).hexdigest()


def build_all_fixtures(fixtures_dir: Path | None = None) -> dict:
    fdir = fixtures_dir or (ROOT / "fixtures")
    partial_dir = fdir / "bay21_leaves_partial"
    full_dir = fdir / "bay21_leaves_full_22"
    for d in [partial_dir, full_dir]:
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True, exist_ok=True)

    leaf_hashes = {}
    for idx, row in enumerate(ROSTER_22):
        slug = row[2]
        fn = slug.replace("-", "_") + ".sqlite"
        h_full = build_leaf_db(full_dir / fn, row, hydrate_expressions=True)
        leaf_hashes[row[0]] = h_full
        if idx < 21:
            build_leaf_db(partial_dir / fn, row, hydrate_expressions=(idx != 4))

    master_path = fdir / "vesper_wedding_master_1a_5a_fixture.sqlite"
    if master_path.exists():
        master_path.unlink()
    conn = sqlite3.connect(str(master_path))
    conn.executescript(SQL_MASTER)

    conn.execute(
        "INSERT INTO ssot_topology_metadata VALUES ('SSOT-WEDDING-MASTER', 'vesper_wedding_master', '5.0.0-1a5a', 'EXPORT_ONLY', 1, 22, 8, 'CINC_BUNNY_AND_OLIVIA', '2026-12-11T00:00:00Z')"
    )
    for fk, bay in [
        ("barbie_d1_d8_and_garments_v4_12_3vault_plus20.sqlite", "BAY_20"),
        ("barbie_d1_d8_and_garments_v4_13_12venues_priced.sqlite", "BAY_20"),
        ("bay23_v3_1_upward_federated.sqlite", "BAY_23"),
        ("bay23_v3_11_3vault_plus20.sqlite", "BAY_23"),
    ]:
        conn.execute(
            "INSERT INTO ssot_retired_forks_tombstone VALUES (?, ?, 'RETIRED_SPLIT_BRAIN_FORK', 'vesper_wedding_master', '2026-12-11T00:00:00Z')",
            (fk, bay),
        )

    for order_idx, row in enumerate(ROSTER_22, 1):
        iid, cid, slug, dname, sp, h, skin, hair, hw, ink, grp, og = row
        is_angela = 1 if iid == "IND-14A-ANGELA-IMMUTABLE" else 0
        neg_ban = (
            "NO legacy warm-tan drift, NO M17 stocky rig, NO bulking >0%"
            if iid == "IND-01-BUNNY"
            else ("NO tattoos, NO Slot 21 homonym merge, NO bunny ears" if iid == "IND-02-OLIVIA" else "STANDARD_CANON_LOCK")
        )
        conn.execute(
            """INSERT INTO coven_individual_d1_d8_registry VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'STANDARD', ?,
                'DRV_D1', 'DRV_D3', 'DRV_D4', 'DRV_D6', 'DRV_D7', 'DRV_D8', ?, 1, '2026-12-11T00:00:00Z'
            )""",
            (iid, order_idx, cid, dname, sp, h, skin, hair, hw, ink, neg_ban, is_angela),
        )
        conn.execute(
            "INSERT INTO federated_leaf_manifest VALUES (?, ?, ?, ?, ?, ?, '3.2.0', ?, '2026-12-11T00:00:00Z')",
            (iid, slug, f"git@github.com:jameswilsonotr-ship-it/{slug}.git", grp, og, f"EXT-CHAR-DB::{iid}", leaf_hashes[iid]),
        )
        conn.execute(
            "INSERT INTO federated_attributes_bitemporal VALUES (?, ?, 'VISUAL_DNA', 'CANON_3A_LOCK', ?, 'CINC_LOCKED_3A', 'APPROVED', NULL, '2026-12-11T00:00:00Z', NULL)",
            (f"{iid}::CANON_3A", iid, f"skin={skin}; ink={ink}"),
        )
        conn.execute(
            "INSERT INTO federated_d1_d8_and_render_gaps VALUES (?, ?, 'D4', '0PCT_BASE', 'PROVISIONAL', 'AGENT', NULL, NULL, 'Awaiting CinC Bunny 4A approval')",
            (f"{iid}::GAP_D4", iid),
        )
        conn.execute(
            "INSERT INTO federated_emoji_jerseys_and_mascots VALUES (?, ?, '⚡', '⚡ 🌊 🔱', '⚡', 'CLEVELAND', 'ORCA_POD')",
            (iid, f"S{order_idx:02d}"),
        )
        conn.execute(
            "INSERT INTO federated_skill_tree_nodes VALUES (?, ?, ?, 1, 'CANON_NODE', ?, 'canon,3a', ?, NULL, 'UNLOCKED_ACTIVE')",
            (f"{iid}::NODE-01", slug, iid, f"{dname} Visual Lock", f"Locks {skin} and {ink}"),
        )

    conn.execute(
        """INSERT INTO wedding_exaggerated_sculpt_locks VALUES (
            'LOCK-WED-EXAG-IND-01-BUNNY-V500', 'IND-01-BUNNY', 'CHR-01-BUNNY', 'EXAGGERATED_WEDDING_MODE_ACTIVE', 1,
            '01_BUNNY_D3_F6E2D8_OLIVIA_SNAKEBITES_V2', 'BOOK7_850HU_052WHR',
            'Silver septum + twin lower-lip silver snake-bites + tucked helix',
            'Front-throat sitting-bunny glyph + bilateral Haida Orcas', '#F6E2D8', '2026-12-11T00:00:00Z'
        )"""
    )
    conn.execute(
        """INSERT INTO wedding_exaggerated_sculpt_locks VALUES (
            'LOCK-WED-EXAG-IND-02-OLIVIA-V500', 'IND-02-OLIVIA', 'CHR-02-OLIVIA', 'EXAGGERATED_WEDDING_MODE_ACTIVE', 1,
            '03E_HEAD_B_D09_RUBY_TEARDROP', 'OLV-BULK-10_AND_OLV-BULK-20_4WAY',
            'VIEWER_RIGHT faceted ruby teardrop stud + coiled silver Mercy Snake choker (0 lip/nose piercings)',
            'NONE (ZERO_TATTOOS_CANON_LOCK)', '#CCA68F', '2026-12-11T00:00:00Z'
        )"""
    )

    conn.execute("INSERT INTO d_pipeline_substeps VALUES (1, 'D6', 'D6A_HOLLOW_GARMENT', 'Hollow 0%-Skin #808080 Cutout', 'WARDROBE', 'Retail SKU', '0% skin #808080 PNG', '#808080')")
    conn.execute("INSERT INTO anatomical_somatic_landmarks VALUES ('LM-CLAVICLE', 'Clavicula', 'Collarbone ridge', 'Rim-lit satin specular')")
    conn.execute("INSERT INTO materials_dictionary VALUES ('MAT-VELVET', 'WOVEN_PILE', 'Silk Opera Velvet', 320)")
    conn.execute("INSERT INTO engines_catalog VALUES ('ENG-BIREFNET', 'DECONSTRUCT', 'BiRefNet-v2'), ('ENG-SHADER', 'COMPILER', 'ZeroLibShader-v1.2'), ('ENG-IMGGEN', 'RENDER', 'Gemini-ImageGen-v4')")
    conn.execute("INSERT INTO garments_catalog VALUES ('GAR-GG-T05-01', 'SKU-GG-05', 'Vesper Couture', 'Oxblood Cathedral Bridal Gown', 'https://example.invalid/gg05', 'DRV_REF_05', 'D6A_HOLLOW_GARMENT', 'CIVILIAN', 0.94)")
    conn.execute("INSERT INTO garment_landmark_exposures VALUES ('GAR-GG-T05-01', 'LM-CLAVICLE', 'OPEN_COLLARBONE_CLEAN')")
    conn.execute("INSERT INTO garment_material_tags VALUES ('GAR-GG-T05-01', 'MAT-VELVET')")
    conn.execute("INSERT INTO garment_isolates_and_renders VALUES ('RND-GG-05', 'GAR-GG-T05-01', 'ENG-BIREFNET', 'ENG-SHADER', 'ENG-IMGGEN', 'DRV_ISO_05', 'VERIFIED_LOCKED')")
    conn.execute("INSERT INTO kg_nodes VALUES ('N-BUNNY', '01 Bunny', '[[01_Bunny]]'), ('N-OLIVIA', '02 Olivia', '[[02_Olivia]]')")
    conn.execute("INSERT INTO kg_edges VALUES ('E-WED-01', 'N-BUNNY', 'MARRIES_IN_15_SETS', 'N-OLIVIA', 'vesper_wedding_master_v5.0.0')")

    conn.execute("INSERT INTO canonical_era_matrix VALUES ('ERA-2026-WEDDING', '2026 CE', 'LOCKED_BRIDAL_SSOT')")
    conn.execute("INSERT INTO environment_venue_baselines VALUES ('ENV-GG-T05', 'Deconsecrated Candlelit Gothic Chapel', 0)")
    conn.execute("INSERT INTO bulk_mood_catalog VALUES ('MOOD_CEREMONIAL_VOWS', 'Ceremonial gothic-grunge vows')")
    conn.execute("INSERT INTO somatic_bulk_tiers VALUES (-10, 'SLENDER_YIELD'), (0, 'BASELINE'), (10, 'LEAN_ATHLETIC'), (20, 'POWER_TENSILE')")

    for cid, dname, sov, guard, auth, tomb in [
        ("CHR-01-BUNNY", "01 Bunny", 1, 1, "PRIMA_DANCER_YIELD", 0),
        ("CHR-02-OLIVIA", "02 Olivia", 1, 1, "TENSILE_AUTHORITY_W65", 0),
        ("CHR-14A-ANGELA-LOCK", "14A Angela", 0, 1, "IMMUTABLE_TOMBSTONE", 1),
    ]:
        conn.execute("INSERT INTO character_somatic_invariants VALUES (?, ?, ?, ?, ?, ?)", (cid, dname, sov, guard, auth, tomb))

    conn.execute("INSERT INTO character_interaction_bulk_rules VALUES ('RULE-BNY-WITH-OLV', 'CHR-01-BUNNY', 'COVEN_DYAD', 'CHR-02-OLIVIA', '*', -10, 0, 0, 0, 100, 'Bunny -10% slender yield opposite Olivia')")
    conn.execute("INSERT INTO character_interaction_bulk_rules VALUES ('RULE-OLV-WITH-BNY', 'CHR-02-OLIVIA', 'COVEN_DYAD', 'CHR-01-BUNNY', '*', 20, 10, 20, 0, 100, 'Olivia W65 +20% tensile authority capped <=10% hypertrophy')")
    conn.execute("INSERT INTO active_scene_interaction_state VALUES ('CHR-01-BUNNY', 'ERA-2026-WEDDING', 'ENV-GG-T05', 'MOOD_CEREMONIAL_VOWS', 'COVEN_DYAD', 'CHR-02-OLIVIA')")
    conn.execute("INSERT INTO active_scene_interaction_state VALUES ('CHR-02-OLIVIA', 'ERA-2026-WEDDING', 'ENV-GG-T05', 'MOOD_CEREMONIAL_VOWS', 'COVEN_DYAD', 'CHR-01-BUNNY')")

    conn.execute("INSERT INTO bay23_agent_resort_profiles VALUES ('CHR-01-BUNNY', '01 / M01', '01 Bunny', '#F6E2D8 Fair Porcelain-Peach Freckled', '6ft1 Prima-Dancer Hourglass')")
    conn.execute("INSERT INTO bay23_agent_resort_profiles VALUES ('CHR-02-OLIVIA', '02 / M02', '02 Olivia', '#CCA68F Cool-Ivory / Pale-Olive Satin', '5ft10 W65 Lean Athletic (0 Tattoos)')")
    conn.execute("INSERT INTO profile_sculpt_version_history VALUES ('HIST-BNY-1', 'CHR-01-BUNNY', 'v5.0.0', -10, 0, 1, 'Locked #F6E2D8 bridal yield')")
    conn.execute("INSERT INTO profile_sculpt_version_history VALUES ('HIST-OLV-1', 'CHR-02-OLIVIA', 'v5.0.0', 10, 20, 1, 'Locked ZERO tattoos W65')")
    conn.execute("INSERT INTO isolated_modular_assets VALUES ('AST-1', 'CHR-01-BUNNY', 'FACE_FACS_LOCK', '13LoyzQCCZsLr47KczCBBqW1LSqbrbmJd'), ('AST-2', 'CHR-01-BUNNY', 'MANNEQUIN_D4_M10PCT', 'DRV_BNY_D4_M10'), ('AST-3', 'CHR-02-OLIVIA', 'FACE_FACS_LOCK', '1XUBi8fjs4KSLhCcKGUKBPvCMcaxI4pjg'), ('AST-4', 'CHR-02-OLIVIA', 'MANNEQUIN_D4_10PCT', 'DRV_OLV_D4_10')")

    conn.execute(
        """INSERT INTO minted_d1_d8_isolate_ledger VALUES (
            'ISO-D6-PROVISIONAL-001', 'IND-01-BUNNY', 'CHR-01-BUNNY', 'T05_CHAPEL', 'D6',
            'DRV_ISO_05', NULL, 'a3f5c8e1d9024b71a3f5c8e1d9024b71a3f5c8e1d9024b71a3f5c8e1d9024b71', 245120,
            'PROVISIONAL', 'SUBAGENT', NULL, NULL, NULL, 'S01_SUBAGENT', '2026-12-11T00:00:00Z',
            'Hollow #808080 oxblood gothic bridal gown awaiting CinC Bunny 4A review'
        )"""
    )
    conn.execute(
        """INSERT INTO minted_d1_d8_isolate_ledger VALUES (
            'ISO-D3A-APPROVED-BUNNY-001', 'IND-01-BUNNY', 'CHR-01-BUNNY', 'T05_CHAPEL', 'D3A',
            '13LoyzQCCZsLr47KczCBBqW1LSqbrbmJd', NULL, 'b9e4120ac3114f89b9e4120ac3114f89b9e4120ac3114f89b9e4120ac3114f89', 418588,
            'APPROVED', 'HUMAN_CINC', 'CINC_BUNNY', 'BUNNY-LOCK-20261211-3A4A', '2026-12-11T00:00:00Z',
            'CINC_BUNNY', '2026-12-11T00:00:00Z', 'CinC Bunny promoted #F6E2D8 snake-bite head lock'
        )"""
    )
    conn.execute("INSERT INTO priority_b_wave_plates VALUES ('PLT-T05-V2-01', 'W05_T05', 'ENV-GG-T05', 'PASS', '1GaHuEG03cpLa6wYhwgW1o0dXxplqtwCv')")

    conn.commit()
    conn.close()
    return {
        "master_db": str(master_path),
        "partial_leaves_dir": str(partial_dir),
        "full_leaves_dir": str(full_dir),
        "roster_count": len(ROSTER_22),
    }


if __name__ == "__main__":
    info = build_all_fixtures()
    print("Seeded deterministic 1A-5A fixtures:", info)
