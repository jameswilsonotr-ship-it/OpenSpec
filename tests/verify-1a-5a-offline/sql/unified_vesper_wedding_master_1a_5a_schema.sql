-- Unified vesper_wedding_master 1A-5A Canonical SQLite Schema (v5.0.0-1a5a)
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS ssot_topology_metadata (
    ssot_id TEXT PRIMARY KEY,
    canonical_db_name TEXT NOT NULL,
    schema_semver TEXT NOT NULL,
    federation_mode TEXT NOT NULL CHECK (federation_mode IN ('EXPORT_ONLY', 'LIVE_ATTACH')),
    hydrated_leaf_count INTEGER NOT NULL DEFAULT 0,
    required_leaf_count INTEGER NOT NULL DEFAULT 22,
    sqlite_max_attached_batch INTEGER NOT NULL DEFAULT 8,
    locked_by TEXT NOT NULL,
    locked_at_utc TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS ssot_retired_forks_tombstone (
    fork_filename TEXT PRIMARY KEY,
    origin_bay TEXT NOT NULL,
    retirement_status TEXT NOT NULL DEFAULT 'RETIRED_SPLIT_BRAIN_FORK',
    superseded_by_ssot TEXT NOT NULL DEFAULT 'vesper_wedding_master',
    retired_at_utc TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS ssot_write_target_audit (
    attempt_id TEXT PRIMARY KEY,
    target_db_filename TEXT NOT NULL,
    attempted_at_utc TEXT NOT NULL
);

CREATE TRIGGER IF NOT EXISTS trg_block_retired_fork_writes
BEFORE INSERT ON ssot_write_target_audit
FOR EACH ROW
WHEN EXISTS (
    SELECT 1 FROM ssot_retired_forks_tombstone f
    WHERE f.fork_filename = NEW.target_db_filename
       OR NEW.target_db_filename LIKE 'barbie_d1_d8_and_garments_v4%'
       OR NEW.target_db_filename LIKE 'bay23_v3_%'
)
BEGIN
    SELECT RAISE(ABORT, 'RULE_1A_SPLIT_BRAIN_FORK_RETIRED: Bay 20 and Bay 23 SQLite forks are retired; write strictly to vesper_wedding_master');
END;

CREATE TABLE IF NOT EXISTS coven_individual_d1_d8_registry (
    individual_id TEXT PRIMARY KEY,
    sort_order INTEGER NOT NULL,
    parent_character_id TEXT NOT NULL,
    display_name TEXT NOT NULL,
    species_kind TEXT NOT NULL,
    height_spec TEXT NOT NULL,
    skin_or_coat_hex TEXT NOT NULL,
    hair_canonical_lock TEXT NOT NULL,
    eyewear_or_hardware_lock TEXT NOT NULL,
    d5_ink_chirality_lock TEXT NOT NULL,
    material_override TEXT NOT NULL DEFAULT 'STANDARD',
    negative_drift_ban TEXT NOT NULL,
    d1_bare_skull_drive_id TEXT,
    d2_d3_facs_head_drive_id TEXT,
    d4_turnaround_mannequin_drive_id TEXT,
    d6_baseline_garment_drive_id TEXT,
    d7_baseline_rig_drive_id TEXT,
    d8_baseline_portrait_drive_id TEXT,
    is_immutable_skip INTEGER NOT NULL DEFAULT 0,
    baseline_complete_d1_to_d8 INTEGER NOT NULL DEFAULT 1,
    updated_at_utc TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS wedding_exaggerated_sculpt_locks (
    lock_id TEXT PRIMARY KEY,
    individual_id TEXT NOT NULL REFERENCES coven_individual_d1_d8_registry(individual_id),
    character_id TEXT NOT NULL,
    mode_name TEXT NOT NULL,
    active_flag INTEGER NOT NULL DEFAULT 1,
    head_lock_code TEXT NOT NULL,
    body_sculpt_lock_code TEXT NOT NULL,
    hardware_and_piercing_lock TEXT NOT NULL,
    d5_tattoo_lock TEXT NOT NULL,
    skin_hex_lock TEXT NOT NULL,
    locked_at_utc TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS minted_d1_d8_isolate_ledger (
    isolate_id TEXT PRIMARY KEY,
    individual_id TEXT NOT NULL REFERENCES coven_individual_d1_d8_registry(individual_id),
    character_id TEXT NOT NULL,
    slice_id TEXT NOT NULL,
    d_stage TEXT NOT NULL,
    drive_file_id TEXT NOT NULL,
    drive_view_url TEXT,
    sha256_hex TEXT NOT NULL,
    size_bytes INTEGER NOT NULL,
    approval_status TEXT NOT NULL DEFAULT 'PROVISIONAL' CHECK (approval_status IN ('PROVISIONAL', 'APPROVED', 'REJECTED_PRESERVED')),
    actor_kind TEXT NOT NULL DEFAULT 'AGENT' CHECK (actor_kind IN ('AGENT', 'SUBAGENT', 'HUMAN_CINC')),
    approved_by TEXT,
    human_approval_token TEXT,
    approved_at_utc TEXT,
    created_by_seat TEXT NOT NULL,
    created_at_utc TEXT NOT NULL,
    recipe_summary TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS d_pipeline_substeps (
    seq_order INTEGER PRIMARY KEY,
    major_stage TEXT NOT NULL,
    substep_id TEXT UNIQUE NOT NULL,
    substep_name TEXT NOT NULL,
    layer_domain TEXT NOT NULL,
    input_contract TEXT NOT NULL,
    output_contract TEXT NOT NULL,
    bg_isolation_hex TEXT NOT NULL DEFAULT '#808080'
);

CREATE TABLE IF NOT EXISTS anatomical_somatic_landmarks (
    landmark_id TEXT PRIMARY KEY,
    anatomical_term TEXT NOT NULL,
    common_name TEXT NOT NULL,
    lighting_cue TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS materials_dictionary (
    material_id TEXT PRIMARY KEY,
    fabric_family TEXT NOT NULL,
    material_name TEXT NOT NULL,
    gsm_typical INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS engines_catalog (
    engine_id TEXT PRIMARY KEY,
    engine_role TEXT NOT NULL,
    model_or_version TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS garments_catalog (
    garment_id TEXT PRIMARY KEY,
    sku_code TEXT NOT NULL,
    brand TEXT NOT NULL,
    garment_title TEXT NOT NULL,
    source_url TEXT,
    downloaded_ref_page_drive_id TEXT,
    target_substep_id TEXT NOT NULL REFERENCES d_pipeline_substeps(substep_id),
    military_or_civilian TEXT NOT NULL DEFAULT 'CIVILIAN',
    closeness_index REAL NOT NULL DEFAULT 0.85
);

CREATE TABLE IF NOT EXISTS garment_landmark_exposures (
    garment_id TEXT NOT NULL REFERENCES garments_catalog(garment_id),
    landmark_id TEXT NOT NULL REFERENCES anatomical_somatic_landmarks(landmark_id),
    exposure_mode TEXT NOT NULL,
    PRIMARY KEY (garment_id, landmark_id)
);

CREATE TABLE IF NOT EXISTS garment_material_tags (
    garment_id TEXT NOT NULL REFERENCES garments_catalog(garment_id),
    material_id TEXT NOT NULL REFERENCES materials_dictionary(material_id),
    PRIMARY KEY (garment_id, material_id)
);

CREATE TABLE IF NOT EXISTS garment_isolates_and_renders (
    render_id TEXT PRIMARY KEY,
    garment_id TEXT NOT NULL REFERENCES garments_catalog(garment_id),
    deconstruct_engine_id TEXT REFERENCES engines_catalog(engine_id),
    prompt_compiler_engine_id TEXT REFERENCES engines_catalog(engine_id),
    render_engine_id TEXT REFERENCES engines_catalog(engine_id),
    isolate_drive_id TEXT NOT NULL,
    qa_status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS kg_nodes (
    node_id TEXT PRIMARY KEY,
    canonical_label TEXT NOT NULL,
    autograph_wikilink TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS kg_edges (
    edge_id TEXT PRIMARY KEY,
    src_node_id TEXT NOT NULL REFERENCES kg_nodes(node_id),
    predicate TEXT NOT NULL,
    dst_node_id TEXT NOT NULL REFERENCES kg_nodes(node_id),
    evidence_ref TEXT
);

CREATE TABLE IF NOT EXISTS canonical_era_matrix (
    era_code TEXT PRIMARY KEY,
    year_span_display TEXT NOT NULL,
    canon_status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS environment_venue_baselines (
    venue_code TEXT PRIMARY KEY,
    venue_name TEXT NOT NULL,
    env_coven_external_pct INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS bulk_mood_catalog (
    mood_tag TEXT PRIMARY KEY,
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS somatic_bulk_tiers (
    bulk_pct INTEGER PRIMARY KEY,
    tier_label TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS character_somatic_invariants (
    character_id TEXT PRIMARY KEY,
    display_name TEXT NOT NULL,
    is_team_core_sovereign INTEGER NOT NULL DEFAULT 0,
    anti_bodybuilder_hypertrophy_guard INTEGER NOT NULL DEFAULT 0,
    authority_expression_mode TEXT NOT NULL,
    is_immutable_tombstone INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS character_interaction_bulk_rules (
    rule_id TEXT PRIMARY KEY,
    actor_character_id TEXT NOT NULL REFERENCES character_somatic_invariants(character_id),
    target_entity_kind TEXT NOT NULL,
    target_entity_id TEXT NOT NULL,
    mood_tag TEXT NOT NULL,
    resolved_bulk_pct INTEGER NOT NULL,
    effective_hypertrophy_mass_pct INTEGER NOT NULL DEFAULT 0,
    authority_postural_tension_pct INTEGER NOT NULL DEFAULT 0,
    allow_explicit_override INTEGER NOT NULL DEFAULT 0,
    priority_rank INTEGER NOT NULL DEFAULT 10,
    somatic_render_directive TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS active_scene_interaction_state (
    actor_character_id TEXT PRIMARY KEY REFERENCES character_somatic_invariants(character_id),
    active_era_code TEXT NOT NULL REFERENCES canonical_era_matrix(era_code),
    active_venue_code TEXT NOT NULL REFERENCES environment_venue_baselines(venue_code),
    active_mood_tag TEXT NOT NULL,
    interacting_with_kind TEXT NOT NULL,
    interacting_with_id TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS bay23_agent_resort_profiles (
    character_id TEXT PRIMARY KEY,
    slot_and_mode TEXT NOT NULL,
    display_name TEXT NOT NULL,
    skin_or_coat_hex_spec TEXT NOT NULL,
    somatic_body_archetype TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS profile_sculpt_version_history (
    history_id TEXT PRIMARY KEY,
    character_id TEXT NOT NULL REFERENCES bay23_agent_resort_profiles(character_id),
    version_tag TEXT NOT NULL,
    active_sculpt_pct INTEGER NOT NULL,
    max_adjustable_pct INTEGER NOT NULL,
    is_current INTEGER NOT NULL DEFAULT 1,
    change_note TEXT
);

CREATE TABLE IF NOT EXISTS isolated_modular_assets (
    asset_id TEXT PRIMARY KEY,
    character_id TEXT NOT NULL,
    module_slot TEXT NOT NULL,
    drive_file_id TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS federated_leaf_manifest (
    individual_id TEXT PRIMARY KEY REFERENCES coven_individual_d1_d8_registry(individual_id),
    repo_slug TEXT UNIQUE NOT NULL,
    github_remote_target TEXT NOT NULL,
    coven_group_fk TEXT NOT NULL,
    og_seat_code TEXT,
    external_char_db_join_key TEXT NOT NULL,
    schema_semver TEXT NOT NULL,
    leaf_sha256 TEXT NOT NULL,
    joined_at_utc TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS federated_attributes_bitemporal (
    attr_row_id TEXT PRIMARY KEY,
    individual_id TEXT NOT NULL REFERENCES federated_leaf_manifest(individual_id),
    attribute_category TEXT NOT NULL,
    attribute_key TEXT NOT NULL,
    attribute_value TEXT NOT NULL,
    provenance_origin TEXT NOT NULL,
    approval_status TEXT NOT NULL,
    source_drive_url TEXT,
    valid_from_utc TEXT NOT NULL,
    valid_until_utc TEXT
);

CREATE TABLE IF NOT EXISTS federated_d1_d8_and_render_gaps (
    gap_row_id TEXT PRIMARY KEY,
    individual_id TEXT NOT NULL REFERENCES federated_leaf_manifest(individual_id),
    d_stage TEXT NOT NULL,
    bulk_or_mode_variant TEXT NOT NULL,
    approval_status TEXT NOT NULL DEFAULT 'PROVISIONAL',
    actor_kind TEXT NOT NULL DEFAULT 'AGENT',
    approved_by TEXT,
    human_approval_token TEXT,
    gap_remediation_note TEXT
);

CREATE TABLE IF NOT EXISTS federated_emoji_jerseys_and_mascots (
    individual_id TEXT PRIMARY KEY REFERENCES federated_leaf_manifest(individual_id),
    seat_code TEXT NOT NULL,
    v3_slot1_mascot TEXT NOT NULL,
    v3_tripartite_jersey TEXT NOT NULL,
    legacy_april_autograph_jersey TEXT,
    sports_franchise_lock TEXT,
    orca_and_pirate_covenant_role TEXT
);

CREATE TABLE IF NOT EXISTS federated_interpersonal_edges (
    edge_id TEXT PRIMARY KEY,
    individual_id TEXT NOT NULL REFERENCES federated_leaf_manifest(individual_id),
    dynamics_summary TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS federated_skill_tree_nodes (
    node_id TEXT PRIMARY KEY,
    repo_slug TEXT NOT NULL,
    individual_id TEXT NOT NULL REFERENCES federated_leaf_manifest(individual_id),
    tier_level INTEGER NOT NULL,
    node_kind TEXT NOT NULL,
    node_title TEXT NOT NULL,
    trigger_keywords_csv TEXT,
    capability_spec TEXT NOT NULL,
    eureka_catalyst_recipe TEXT,
    unlock_status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS bay23_run2_sculpt_facs_and_naturalizer (
    character_id TEXT PRIMARY KEY,
    facs_profile_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS human_mode_duo_wardrobe_renders (
    duo_render_id TEXT PRIMARY KEY,
    pair_code TEXT NOT NULL,
    drive_file_id TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS preflight_duo_d8_isolates_writeback (
    writeback_id TEXT PRIMARY KEY,
    slice_id TEXT NOT NULL,
    drive_file_id TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS priority_b_wave_plates (
    plate_id TEXT PRIMARY KEY,
    wave_code TEXT NOT NULL,
    venue_code TEXT NOT NULL REFERENCES environment_venue_baselines(venue_code),
    qa_status TEXT NOT NULL CHECK (qa_status IN ('PASS', 'FAIL_PRESERVED')),
    drive_file_id TEXT NOT NULL
);

CREATE VIEW IF NOT EXISTS v_anatomical_exposure_by_garment AS
SELECT g.garment_id, g.garment_title, g.brand, sl.landmark_id, sl.anatomical_term, sl.common_name, gle.exposure_mode, sl.lighting_cue
FROM garment_landmark_exposures gle
JOIN garments_catalog g ON g.garment_id = gle.garment_id
JOIN anatomical_somatic_landmarks sl ON sl.landmark_id = gle.landmark_id;

CREATE VIEW IF NOT EXISTS v_d1_to_d8_24substep_catalog AS
SELECT seq_order, major_stage, substep_id, substep_name, layer_domain, input_contract, output_contract, bg_isolation_hex
FROM d_pipeline_substeps ORDER BY seq_order ASC;

CREATE VIEW IF NOT EXISTS v_garment_full_lineage AS
SELECT g.garment_id, g.sku_code, g.brand, g.garment_title, g.source_url, g.downloaded_ref_page_drive_id, g.target_substep_id,
       ps.substep_name, g.military_or_civilian, g.closeness_index, GROUP_CONCAT(DISTINCT m.material_name) AS material_tags,
       r.render_id, ed.model_or_version AS deconstruct_engine, ep.model_or_version AS prompt_compiler_engine,
       er.model_or_version AS pixel_render_engine, r.isolate_drive_id, r.qa_status
FROM garments_catalog g
JOIN d_pipeline_substeps ps ON ps.substep_id = g.target_substep_id
LEFT JOIN garment_material_tags gmt ON gmt.garment_id = g.garment_id
LEFT JOIN materials_dictionary m ON m.material_id = gmt.material_id
LEFT JOIN garment_isolates_and_renders r ON r.garment_id = g.garment_id
LEFT JOIN engines_catalog ed ON ed.engine_id = r.deconstruct_engine_id
LEFT JOIN engines_catalog ep ON ep.engine_id = r.prompt_compiler_engine_id
LEFT JOIN engines_catalog er ON er.engine_id = r.render_engine_id
GROUP BY g.garment_id, r.render_id;

CREATE VIEW IF NOT EXISTS v_knowledge_graph_triples AS
SELECT n1.canonical_label AS subject, n1.autograph_wikilink AS subject_wikilink, e.predicate,
       n2.canonical_label AS object, n2.autograph_wikilink AS object_wikilink, e.evidence_ref
FROM kg_edges e JOIN kg_nodes n1 ON n1.node_id = e.src_node_id JOIN kg_nodes n2 ON n2.node_id = e.dst_node_id;

CREATE VIEW IF NOT EXISTS v_material_and_engine_matrix AS
SELECT m.fabric_family, m.material_name, m.gsm_typical, er.model_or_version AS render_engine, COUNT(DISTINCT g.garment_id) AS garment_count
FROM materials_dictionary m
LEFT JOIN garment_material_tags gmt ON gmt.material_id = m.material_id
LEFT JOIN garments_catalog g ON g.garment_id = gmt.garment_id
LEFT JOIN garment_isolates_and_renders r ON r.garment_id = g.garment_id
LEFT JOIN engines_catalog er ON er.engine_id = r.render_engine_id
GROUP BY m.material_id, er.engine_id ORDER BY garment_count DESC, m.material_name ASC;

CREATE VIEW IF NOT EXISTS v_active_modular_recomposition AS
SELECT p.character_id, p.slot_and_mode, p.display_name, h.version_tag, h.active_sculpt_pct, h.max_adjustable_pct,
       f.drive_file_id AS isolated_facs_face_drive_id, g.drive_file_id AS isolated_d6_garment_drive_id,
       m.drive_file_id AS active_d4_mannequin_drive_id, c.drive_file_id AS active_recomposed_look_drive_id, h.change_note
FROM bay23_agent_resort_profiles p
JOIN profile_sculpt_version_history h ON h.character_id = p.character_id AND h.is_current = 1
LEFT JOIN isolated_modular_assets f ON f.character_id = p.character_id AND f.module_slot = 'FACE_FACS_LOCK'
LEFT JOIN isolated_modular_assets g ON g.character_id = p.character_id AND g.module_slot = 'GARMENT_D6_ISOLATE'
LEFT JOIN isolated_modular_assets m ON m.character_id = p.character_id AND m.module_slot = (
    CASE WHEN h.active_sculpt_pct = -10 THEN 'MANNEQUIN_D4_M10PCT' ELSE ('MANNEQUIN_D4_' || h.active_sculpt_pct || 'PCT') END
)
LEFT JOIN isolated_modular_assets c ON c.character_id = p.character_id AND c.module_slot = (
    CASE WHEN h.active_sculpt_pct = -10 THEN 'RECOMPOSED_LOOK_M10PCT' ELSE ('RECOMPOSED_LOOK_' || h.active_sculpt_pct || 'PCT') END
);

CREATE VIEW IF NOT EXISTS v_deterministic_contextual_bulk AS
WITH matched_rules AS (
    SELECT s.actor_character_id, s.active_era_code, s.active_venue_code, s.active_mood_tag, s.interacting_with_kind, s.interacting_with_id,
           r.rule_id, r.resolved_bulk_pct, r.effective_hypertrophy_mass_pct, r.authority_postural_tension_pct, r.somatic_render_directive, r.priority_rank,
           ROW_NUMBER() OVER (
               PARTITION BY s.actor_character_id
               ORDER BY
                   CASE WHEN r.target_entity_kind = s.interacting_with_kind AND r.target_entity_id = s.interacting_with_id THEN 4
                        WHEN r.target_entity_kind = s.interacting_with_kind AND r.target_entity_id = '*' THEN 3
                        WHEN r.target_entity_id = '*' THEN 2 ELSE 1 END DESC,
                   CASE WHEN r.mood_tag = s.active_mood_tag THEN 2 WHEN r.mood_tag = '*' THEN 1 ELSE 0 END DESC,
                   r.priority_rank DESC
           ) AS rn
    FROM active_scene_interaction_state s
    JOIN character_interaction_bulk_rules r
      ON r.actor_character_id = s.actor_character_id
     AND (
          (r.target_entity_kind = s.interacting_with_kind AND (r.target_entity_id = s.interacting_with_id OR r.target_entity_id = '*'))
          OR (s.actor_character_id = 'CHR-14A-ANGELA-LOCK')
          OR (s.actor_character_id = 'CHR-01-BUNNY' AND r.target_entity_kind = 'EXTERNAL_NON_BUNNY' AND s.interacting_with_id != 'CHR-02-OLIVIA')
     )
     AND (r.mood_tag = s.active_mood_tag OR r.mood_tag = '*')
)
SELECT mr.actor_character_id AS character_id, inv.display_name, inv.is_team_core_sovereign, inv.anti_bodybuilder_hypertrophy_guard,
       inv.authority_expression_mode, mr.active_era_code, em.year_span_display, mr.active_venue_code, ev.venue_name, mr.active_mood_tag,
       mr.interacting_with_kind, mr.interacting_with_id, mr.rule_id,
       CASE WHEN inv.is_immutable_tombstone = 1 THEN 0
            WHEN mr.interacting_with_kind = 'EXTERNAL_NON_BUNNY' THEN ev.env_coven_external_pct
            ELSE mr.resolved_bulk_pct END AS final_bulk_pct,
       mr.effective_hypertrophy_mass_pct, mr.authority_postural_tension_pct,
       COALESCE(d4.drive_file_id, d4_zero.drive_file_id) AS resolved_d4_mannequin_drive_id,
       facs.drive_file_id AS isolated_facs_face_drive_id, d6.drive_file_id AS isolated_d6_garment_drive_id,
       COALESCE(look.drive_file_id, look_zero.drive_file_id) AS resolved_recomposed_look_drive_id, mr.somatic_render_directive
FROM matched_rules mr
JOIN character_somatic_invariants inv ON inv.character_id = mr.actor_character_id
JOIN canonical_era_matrix em ON em.era_code = mr.active_era_code
JOIN environment_venue_baselines ev ON ev.venue_code = mr.active_venue_code
LEFT JOIN isolated_modular_assets facs ON facs.character_id = mr.actor_character_id AND facs.module_slot = 'FACE_FACS_LOCK'
LEFT JOIN isolated_modular_assets d6 ON d6.character_id = mr.actor_character_id AND d6.module_slot = 'GARMENT_D6_ISOLATE'
LEFT JOIN isolated_modular_assets d4 ON d4.character_id = mr.actor_character_id
  AND d4.module_slot = (
      CASE mr.resolved_bulk_pct WHEN -10 THEN 'MANNEQUIN_D4_M10PCT' WHEN 0 THEN 'MANNEQUIN_D4_0PCT' WHEN 10 THEN 'MANNEQUIN_D4_10PCT'
           WHEN 20 THEN CASE WHEN mr.actor_character_id = 'CHR-02-OLIVIA' THEN 'MANNEQUIN_D4_TENSILE_AUTH_W65' ELSE 'MANNEQUIN_D4_20PCT' END END
  )
LEFT JOIN isolated_modular_assets d4_zero ON d4_zero.character_id = mr.actor_character_id AND d4_zero.module_slot = 'MANNEQUIN_D4_0PCT'
LEFT JOIN isolated_modular_assets look ON look.character_id = mr.actor_character_id
  AND look.module_slot = (
      CASE mr.resolved_bulk_pct WHEN -10 THEN 'RECOMPOSED_LOOK_M10PCT' WHEN 0 THEN 'RECOMPOSED_LOOK_0PCT' WHEN 10 THEN 'RECOMPOSED_LOOK_10PCT' WHEN 20 THEN 'RECOMPOSED_LOOK_20PCT' END
  )
LEFT JOIN isolated_modular_assets look_zero ON look_zero.character_id = mr.actor_character_id AND look_zero.module_slot = 'RECOMPOSED_LOOK_0PCT'
WHERE mr.rn = 1;

CREATE VIEW IF NOT EXISTS v_federated_character_canon_current AS
SELECT m.repo_slug, m.coven_group_fk, m.og_seat_code, m.external_char_db_join_key,
       a.individual_id, a.attribute_category, a.attribute_key, a.attribute_value,
       a.provenance_origin, a.approval_status, a.source_drive_url, a.valid_from_utc
FROM federated_attributes_bitemporal a
JOIN federated_leaf_manifest m ON m.individual_id = a.individual_id
WHERE a.valid_until_utc IS NULL;

CREATE VIEW IF NOT EXISTS v_federated_emoji_jerseys_and_mascots AS
SELECT e.seat_code, e.individual_id, r.display_name, m.coven_group_fk, m.og_seat_code,
       e.v3_slot1_mascot, e.v3_tripartite_jersey, e.legacy_april_autograph_jersey,
       e.sports_franchise_lock, e.orca_and_pirate_covenant_role
FROM federated_emoji_jerseys_and_mascots e
JOIN coven_individual_d1_d8_registry r ON r.individual_id = e.individual_id
JOIN federated_leaf_manifest m ON m.individual_id = e.individual_id
ORDER BY r.sort_order;

CREATE VIEW IF NOT EXISTS v_federated_hitl_and_render_gaps AS
SELECT individual_id, 'ATTRIBUTE_PROVISIONAL_HITL' AS gap_domain, attribute_key AS item_key,
       approval_status, substr(attribute_value, 1, 220) AS detail
FROM federated_attributes_bitemporal
WHERE approval_status IN ('PROVISIONAL', 'PROVISIONAL_NEEDS_HITL') AND valid_until_utc IS NULL
UNION ALL
SELECT individual_id, 'VISUAL_ISOLATE_RENDER_HOLE' AS gap_domain, d_stage || '::' || bulk_or_mode_variant AS item_key,
       approval_status, gap_remediation_note AS detail
FROM federated_d1_d8_and_render_gaps
WHERE approval_status IN ('NEEDS_RENDER', 'PROVISIONAL');

CREATE VIEW IF NOT EXISTS v_federated_skill_trees_and_eurekas AS
SELECT repo_slug, individual_id, tier_level, node_kind, node_title, trigger_keywords_csv,
       capability_spec, eureka_catalyst_recipe, unlock_status
FROM federated_skill_tree_nodes
ORDER BY individual_id, tier_level, node_id;

CREATE TRIGGER IF NOT EXISTS trg_guard_interaction_rules_insert
BEFORE INSERT ON character_interaction_bulk_rules
BEGIN
    SELECT CASE
        WHEN NEW.actor_character_id = 'CHR-14A-ANGELA-LOCK' AND NEW.resolved_bulk_pct != 0
        THEN RAISE(ABORT, 'INVARIANT VIOLATION: CHR-14A-ANGELA-LOCK is SKIP_IMMUTABLE and must remain at 0%')
        WHEN NEW.actor_character_id = 'CHR-01-BUNNY' AND NEW.resolved_bulk_pct > 0 AND NEW.allow_explicit_override = 0
        THEN RAISE(ABORT, 'INVARIANT VIOLATION: CHR-01-BUNNY does not bulk up (>0%) without explicit override; allowed range is -10% to 0%')
        WHEN NEW.actor_character_id = 'CHR-02-OLIVIA' AND NEW.effective_hypertrophy_mass_pct > 10
        THEN RAISE(ABORT, 'INVARIANT VIOLATION: CHR-02-OLIVIA anti_bodybuilder_hypertrophy_guard caps raw muscular mass at 10%')
    END;
END;

CREATE TRIGGER IF NOT EXISTS trg_guard_interaction_rules_update
BEFORE UPDATE ON character_interaction_bulk_rules
BEGIN
    SELECT CASE
        WHEN NEW.actor_character_id = 'CHR-14A-ANGELA-LOCK' AND NEW.resolved_bulk_pct != 0
        THEN RAISE(ABORT, 'INVARIANT VIOLATION: CHR-14A-ANGELA-LOCK is SKIP_IMMUTABLE and must remain at 0%')
        WHEN NEW.actor_character_id = 'CHR-01-BUNNY' AND NEW.resolved_bulk_pct > 0 AND NEW.allow_explicit_override = 0
        THEN RAISE(ABORT, 'INVARIANT VIOLATION: CHR-01-BUNNY does not bulk up (>0%) without explicit override; allowed range is -10% to 0%')
        WHEN NEW.actor_character_id = 'CHR-02-OLIVIA' AND NEW.effective_hypertrophy_mass_pct > 10
        THEN RAISE(ABORT, 'INVARIANT VIOLATION: CHR-02-OLIVIA anti_bodybuilder_hypertrophy_guard caps raw muscular mass at 10%')
    END;
END;

CREATE TRIGGER IF NOT EXISTS trg_guard_angela_immutable_bulk_ins
BEFORE INSERT ON character_interaction_bulk_rules
WHEN NEW.actor_character_id LIKE '%ANGELA%' AND NEW.resolved_bulk_pct != 0
BEGIN
    SELECT RAISE(ABORT, 'IMMUTABLE_TOMBSTONE_VIOLATION: 14A Angela Lock cannot be mutated');
END;

CREATE TRIGGER IF NOT EXISTS trg_guard_angela_immutable_bulk_upd
BEFORE UPDATE ON character_interaction_bulk_rules
WHEN NEW.actor_character_id LIKE '%ANGELA%' OR OLD.actor_character_id LIKE '%ANGELA%'
BEGIN
    SELECT RAISE(ABORT, 'IMMUTABLE_TOMBSTONE_VIOLATION: 14A Angela Lock cannot be mutated');
END;

CREATE TRIGGER IF NOT EXISTS trg_guard_individual_d1_d8_invariants
BEFORE UPDATE ON coven_individual_d1_d8_registry
FOR EACH ROW
BEGIN
    SELECT CASE
        WHEN OLD.individual_id = 'IND-14A-ANGELA-IMMUTABLE' AND (NEW.species_kind != 'HUMAN_ADULT' OR NEW.is_immutable_skip != 1)
        THEN RAISE(ABORT, 'BAY23_ANGELA_UPSTREAM_ORIGIN_LOCK: IND-14A-ANGELA-IMMUTABLE must remain read-only.')
        WHEN OLD.parent_character_id = 'CHR-17-ROOK' AND NEW.species_kind != 'NON_HUMAN_LUPINE_CONSTRUCT'
        THEN RAISE(ABORT, 'BAY23_ROOK_LUPINE_LOCK: Rook M14/M14B must remain NON_HUMAN_LUPINE_CONSTRUCT.')
    END;
END;

CREATE TRIGGER IF NOT EXISTS trg_guard_bunny_olivia_dna_lock_ins
BEFORE INSERT ON coven_individual_d1_d8_registry
FOR EACH ROW
BEGIN
    SELECT CASE
        WHEN NEW.individual_id = 'IND-01-BUNNY' AND (
            instr(upper(NEW.skin_or_coat_hex), 'D59877') > 0
            OR instr(upper(NEW.negative_drift_ban), 'D59877') > 0
            OR instr(upper(NEW.skin_or_coat_hex), '#F6E2D8') = 0
        )
        THEN RAISE(ABORT, 'CANON_3A_VIOLATION_BUNNY_D59877_PURGED: IND-01-BUNNY must be #F6E2D8 everywhere with zero #D59877 tokens')
        WHEN NEW.individual_id = 'IND-02-OLIVIA' AND (
            NEW.d5_ink_chirality_lock != 'NONE (ZERO_TATTOOS_CANON_LOCK)'
            OR instr(lower(NEW.d5_ink_chirality_lock), 'vine') > 0
            OR instr(lower(NEW.d5_ink_chirality_lock), 'thorny') > 0
            OR instr(lower(NEW.d5_ink_chirality_lock), '3-dot') > 0
            OR instr(lower(NEW.eyewear_or_hardware_lock), 'vine') > 0
            OR instr(lower(NEW.eyewear_or_hardware_lock), '3-dot') > 0
        )
        THEN RAISE(ABORT, 'CANON_3A_VIOLATION_OLIVIA_ZERO_TATTOOS: IND-02-OLIVIA has ZERO tattoos; thorny-vine and 3-dot claims forbidden')
    END;
END;

CREATE TRIGGER IF NOT EXISTS trg_guard_bunny_olivia_dna_lock
BEFORE UPDATE ON coven_individual_d1_d8_registry
FOR EACH ROW
BEGIN
    SELECT CASE
        WHEN NEW.individual_id = 'IND-01-BUNNY' AND (
            instr(upper(NEW.skin_or_coat_hex), 'D59877') > 0
            OR instr(upper(NEW.negative_drift_ban), 'D59877') > 0
            OR instr(upper(NEW.skin_or_coat_hex), '#F6E2D8') = 0
            OR instr(lower(NEW.hair_canonical_lock), 'copper-red') = 0
            OR instr(upper(NEW.hair_canonical_lock), '#FF0055') = 0
        )
        THEN RAISE(ABORT, 'CANON_3A_VIOLATION_BUNNY_D59877_PURGED: IND-01-BUNNY must preserve #F6E2D8 and copper-red/#FF0055 bob with zero #D59877')
        WHEN NEW.individual_id = 'IND-02-OLIVIA' AND (
            NEW.d5_ink_chirality_lock != 'NONE (ZERO_TATTOOS_CANON_LOCK)'
            OR instr(lower(NEW.d5_ink_chirality_lock), 'vine') > 0
            OR instr(lower(NEW.d5_ink_chirality_lock), 'thorny') > 0
            OR instr(lower(NEW.d5_ink_chirality_lock), '3-dot') > 0
            OR instr(lower(NEW.eyewear_or_hardware_lock), 'vine') > 0
            OR instr(lower(NEW.eyewear_or_hardware_lock), '3-dot') > 0
            OR instr(lower(NEW.hair_canonical_lock), 'jet-black') = 0
            OR instr(upper(NEW.hair_canonical_lock), '#990012') = 0
        )
        THEN RAISE(ABORT, 'CANON_3A_VIOLATION_OLIVIA_ZERO_TATTOOS: IND-02-OLIVIA has ZERO tattoos and must preserve jet-black/#990012 pixie')
    END;
END;

CREATE TRIGGER IF NOT EXISTS trg_guard_3a_wedding_sculpt_locks
BEFORE INSERT ON wedding_exaggerated_sculpt_locks
FOR EACH ROW
BEGIN
    SELECT CASE
        WHEN NEW.individual_id = 'IND-01-BUNNY' AND (instr(upper(NEW.skin_hex_lock), 'D59877') > 0 OR NEW.skin_hex_lock != '#F6E2D8')
        THEN RAISE(ABORT, 'CANON_3A_VIOLATION_BUNNY_D59877_PURGED: Bunny wedding sculpt lock must use #F6E2D8')
        WHEN NEW.individual_id = 'IND-02-OLIVIA' AND (
            NEW.d5_tattoo_lock != 'NONE (ZERO_TATTOOS_CANON_LOCK)'
            OR instr(lower(NEW.hardware_and_piercing_lock), 'vine') > 0
            OR instr(lower(NEW.hardware_and_piercing_lock), 'thorny') > 0
            OR instr(lower(NEW.hardware_and_piercing_lock), '3-dot') > 0
        )
        THEN RAISE(ABORT, 'CANON_3A_VIOLATION_OLIVIA_ZERO_TATTOOS: Olivia wedding sculpt lock must enforce ZERO tattoos')
    END;
END;

CREATE TRIGGER IF NOT EXISTS trg_guard_4a_core_d1_d7_promotion_ins
BEFORE INSERT ON minted_d1_d8_isolate_ledger
FOR EACH ROW
WHEN (
    upper(NEW.d_stage) IN ('D1','D2','D2A','D2B','D2C','D3','D3A','D4','D5','D6','D6A','D6B','D7')
    AND NEW.approval_status = 'APPROVED'
    AND (
        NEW.actor_kind != 'HUMAN_CINC'
        OR COALESCE(NEW.approved_by, '') != 'CINC_BUNNY'
        OR length(trim(COALESCE(NEW.human_approval_token, ''))) < 8
    )
)
BEGIN
    SELECT RAISE(ABORT, 'RULE_4A_VIOLATION: Agents cannot insert core D1-D7 baselines as APPROVED; CinC Bunny human promotion required');
END;

CREATE TRIGGER IF NOT EXISTS trg_guard_4a_core_d1_d7_promotion_upd
BEFORE UPDATE OF approval_status ON minted_d1_d8_isolate_ledger
FOR EACH ROW
WHEN (
    upper(NEW.d_stage) IN ('D1','D2','D2A','D2B','D2C','D3','D3A','D4','D5','D6','D6A','D6B','D7')
    AND NEW.approval_status = 'APPROVED'
    AND (
        NEW.actor_kind != 'HUMAN_CINC'
        OR COALESCE(NEW.approved_by, '') != 'CINC_BUNNY'
        OR length(trim(COALESCE(NEW.human_approval_token, ''))) < 8
    )
)
BEGIN
    SELECT RAISE(ABORT, 'RULE_4A_VIOLATION: Agents cannot promote core D1-D7 baselines from PROVISIONAL to APPROVED; CinC Bunny human sign-off required');
END;
