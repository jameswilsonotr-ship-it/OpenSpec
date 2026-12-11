-- Bay 21 Per-Character Leaf SQLite Schema v3.2.0 (1A-5A Canon & Hydration Compliant)
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS schema_metadata (
    schema_key TEXT PRIMARY KEY,
    schema_semver TEXT NOT NULL,
    updated_at_utc TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS character_core_identity (
    individual_id TEXT PRIMARY KEY,
    parent_character_id TEXT NOT NULL,
    display_name TEXT NOT NULL,
    species_kind TEXT NOT NULL,
    height_spec TEXT NOT NULL,
    skin_or_coat_hex TEXT NOT NULL,
    hair_canonical_lock TEXT NOT NULL,
    eyewear_or_hardware_lock TEXT NOT NULL,
    d5_ink_chirality_lock TEXT NOT NULL,
    updated_at_utc TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS character_attributes_bitemporal (
    attr_row_id TEXT PRIMARY KEY,
    individual_id TEXT NOT NULL REFERENCES character_core_identity(individual_id),
    attribute_category TEXT NOT NULL,
    attribute_key TEXT NOT NULL,
    attribute_value TEXT NOT NULL,
    provenance_origin TEXT NOT NULL,
    approval_status TEXT NOT NULL,
    valid_from_utc TEXT NOT NULL,
    valid_until_utc TEXT
);

CREATE TABLE IF NOT EXISTS character_d1_d8_isolates_and_gaps (
    isolate_row_id TEXT PRIMARY KEY,
    individual_id TEXT NOT NULL REFERENCES character_core_identity(individual_id),
    d_stage TEXT NOT NULL,
    approval_status TEXT NOT NULL,
    drive_file_id TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS character_skill_tree_nodes (
    node_id TEXT PRIMARY KEY,
    individual_id TEXT NOT NULL REFERENCES character_core_identity(individual_id),
    tier_level INTEGER NOT NULL,
    node_kind TEXT NOT NULL,
    node_title TEXT NOT NULL,
    capability_spec TEXT NOT NULL,
    unlock_status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS character_expression_and_mode_packs (
    pack_id TEXT PRIMARY KEY,
    individual_id TEXT NOT NULL REFERENCES character_core_identity(individual_id),
    mode_code TEXT NOT NULL,
    facs_summary TEXT NOT NULL
);

CREATE VIEW IF NOT EXISTS character_core_biometrics AS
SELECT individual_id, display_name, height_spec, skin_or_coat_hex, hair_canonical_lock, d5_ink_chirality_lock
FROM character_core_identity;

CREATE VIEW IF NOT EXISTS v_character_current_truth AS
SELECT c.individual_id, c.display_name, a.attribute_category, a.attribute_key, a.attribute_value, a.approval_status
FROM character_core_identity c
JOIN character_attributes_bitemporal a ON a.individual_id = c.individual_id
WHERE a.valid_until_utc IS NULL;
