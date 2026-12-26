PRAGMA foreign_keys = ON;
-- Preserve earlier evidence, including the original field names.
CREATE TABLE catalog (
    "source_id" TEXT NOT NULL,
    "title" TEXT,
    "publisher" TEXT,
    "document_number" TEXT,
    "revision" TEXT,
    "publication_date" TEXT,
    "module_variant" TEXT,
    "hardware_revision" TEXT,
    "bsp_release" TEXT,
    "landing_url" TEXT,
    "download_url" TEXT,
    "access_status" TEXT,
    "retrieval_date" TEXT,
    "file_format" TEXT,
    "file_size_bytes" TEXT,
    "sha256" TEXT,
    "redistribution_status" TEXT,
    "relevant_sections" TEXT,
    "verification_status" TEXT,
    "notes" TEXT,
    PRIMARY KEY (source_id)
);
CREATE TABLE risks (
    "risk_id" TEXT NOT NULL,
    "priority" TEXT,
    "status" TEXT,
    "area" TEXT,
    "evidence" TEXT,
    "impact" TEXT,
    "closure_criterion" TEXT,
    PRIMARY KEY (risk_id)
);
CREATE TABLE risk_evidence (
    "risk_id" TEXT NOT NULL REFERENCES risks(risk_id),
    "priority" TEXT,
    "source_id" TEXT NOT NULL REFERENCES catalog(source_id),
    "evidence_location" TEXT NOT NULL,
    "evidence_status" TEXT,
    "remaining_verification" TEXT,
    "dependent_tasks" TEXT,
    PRIMARY KEY (risk_id,source_id,evidence_location)
);
CREATE TABLE conflicts (
    "conflict_id" TEXT NOT NULL,
    "engineering_area" TEXT,
    "previous_source" TEXT,
    "previous_claim" TEXT,
    "new_source" TEXT,
    "new_evidence" TEXT,
    "document_revision" TEXT,
    "page_or_section" TEXT,
    "resolution_status" TEXT,
    "engineering_impact" TEXT,
    "remaining_action" TEXT,
    PRIMARY KEY (conflict_id)
);
CREATE TABLE identity (
    "record_id" TEXT NOT NULL,
    "product_family" TEXT,
    "commercial_product_name" TEXT,
    "assembly_identifier" TEXT,
    "board_id" TEXT,
    "board_sku" TEXT,
    "documented_purpose" TEXT,
    "production_status" TEXT,
    "hardware_fab" TEXT,
    "hardware_revision" TEXT,
    "memory" TEXT,
    "storage" TEXT,
    "module_power" TEXT,
    "commercial_ordering_number" TEXT,
    "alternative_ordering_numbers" TEXT,
    "ordering_status" TEXT,
    "design_guide" TEXT,
    "datasheet" TEXT,
    "applicable_bsp" TEXT,
    "pcn_leads" TEXT,
    "source_ids" TEXT,
    "evidence_location" TEXT,
    "evidence_status" TEXT,
    PRIMARY KEY (record_id)
);
CREATE TABLE notices (
    "notice_id" TEXT NOT NULL,
    "official_title" TEXT,
    "publication_date" TEXT,
    "effective_date" TEXT,
    "affected_ordering_codes" TEXT,
    "affected_hardware_revisions" TEXT,
    "change_description" TEXT,
    "carrier_board_implications" TEXT,
    "firmware_implications" TEXT,
    "mechanical_implications" TEXT,
    "required_engineering_actions" TEXT,
    "source_id" TEXT,
    "evidence_location" TEXT,
    "evidence_status" TEXT,
    "target_applicability" TEXT,
    PRIMARY KEY (notice_id)
);
CREATE TABLE contacts (
    "contact" TEXT NOT NULL,
    "PIN_row" TEXT,
    "MUX_row" TEXT,
    "module_label" TEXT,
    "DG_printed_page" TEXT,
    "finding" TEXT,
    "status" TEXT,
    "remaining_action" TEXT,
    "applicable_variant" TEXT,
    PRIMARY KEY (contact)
);
CREATE TABLE coverage (
    "requirement_id" TEXT NOT NULL,
    "engineering_area" TEXT,
    "source_id" TEXT NOT NULL REFERENCES catalog(source_id),
    "document_revision" TEXT,
    "section" TEXT,
    "page" TEXT,
    "table_or_figure" TEXT,
    "coverage_status" TEXT,
    "remaining_gap" TEXT,
    "related_risk_id" TEXT,
    PRIMARY KEY (requirement_id,source_id)
);
CREATE TABLE limits (
    "limit_id" TEXT NOT NULL,
    "class" TEXT,
    "parameter" TEXT,
    "minimum" TEXT,
    "typical" TEXT,
    "maximum" TEXT,
    "unit" TEXT,
    "test_conditions" TEXT,
    "applicable_variant" TEXT,
    "source_id" TEXT REFERENCES catalog(source_id),
    "document_revision" TEXT,
    "printed_page" TEXT,
    "table_number" TEXT,
    "verification_status" TEXT,
    PRIMARY KEY (limit_id)
);
CREATE TABLE guide (
    "rule_id" TEXT NOT NULL,
    "source_id" TEXT REFERENCES catalog(source_id),
    "revision" TEXT,
    "applicable_variant" TEXT,
    "topic" TEXT,
    "section" TEXT,
    "printed_page" TEXT,
    "table_or_figure" TEXT,
    "classification" TEXT,
    "review_point" TEXT,
    PRIMARY KEY (rule_id)
);
CREATE TABLE a04 (
    "requirement_id" TEXT NOT NULL,
    "category" TEXT,
    "parameter" TEXT,
    "value" TEXT,
    "unit" TEXT,
    "module_variant" TEXT,
    "document" TEXT,
    "revision" TEXT,
    "printed_page" TEXT,
    "table_or_figure" TEXT,
    "confidence" TEXT,
    "verification_status" TEXT,
    "notes" TEXT,
    PRIMARY KEY (requirement_id)
);

CREATE UNIQUE INDEX coverage_primary ON coverage(requirement_id)
    WHERE coverage_status <> 'SUPPORT_ONLY';

CREATE TABLE subsystem_registry (
    subsystem_id TEXT PRIMARY KEY NOT NULL,
    subsystem_name TEXT NOT NULL UNIQUE,
    functional_group TEXT NOT NULL,
    schematic_filename TEXT NOT NULL UNIQUE,
    schematic_uuid TEXT NOT NULL UNIQUE,
    hierarchical_path TEXT NOT NULL UNIQUE,
    implementation_status TEXT NOT NULL CHECK (implementation_status='UNIMPLEMENTED'),
    requirement_count INTEGER NOT NULL,
    blocking_requirement_count INTEGER NOT NULL
);

CREATE TABLE engineering_gaps (
    gap_id TEXT PRIMARY KEY NOT NULL,
    title TEXT NOT NULL,
    closure_evidence TEXT NOT NULL,
    coverage_id TEXT NOT NULL,
    related_risk_id TEXT NOT NULL REFERENCES risks
);
CREATE TABLE gap_categories (
    gap_id TEXT NOT NULL REFERENCES engineering_gaps,
    blocking_category TEXT NOT NULL CHECK (blocking_category IN
        ('BLOCKS_SOURCE_QUALIFICATION','BLOCKS_SCHEMATIC','BLOCKS_FOOTPRINT',
         'BLOCKS_COMPONENT_SELECTION','BLOCKS_LAYOUT','BLOCKS_ROUTING',
         'BLOCKS_MANUFACTURING','BLOCKS_PHYSICAL_VALIDATION')),
    PRIMARY KEY (gap_id,blocking_category)
);

-- Retain precise source notation, including strict bounds and VDD-dependent terms.
CREATE TABLE requirements (
    requirement_id TEXT PRIMARY KEY NOT NULL,
    subsystem_id TEXT REFERENCES subsystem_registry,
    category TEXT NOT NULL,
    title TEXT NOT NULL,
    requirement_statement TEXT NOT NULL,
    requirement_type TEXT NOT NULL CHECK (requirement_type IN
        ('MANDATORY','RECOMMENDED','OPTIONAL','CONDITIONAL','REFERENCE_ONLY','PROJECT_TARGET','DERIVED')),
    priority TEXT NOT NULL CHECK (priority IN ('P0','P1','P2','P3')),
    applicable_variant TEXT NOT NULL CHECK (applicable_variant IN
        ('JAO commercial 64GB','JAOi only','SKU0 model only')),
    applicability_condition TEXT NOT NULL,
    parameter TEXT,
    minimum_value TEXT,
    typical_value TEXT,
    maximum_value TEXT,
    unit TEXT,
    operating_condition TEXT,
    value_class TEXT NOT NULL CHECK (value_class IN
        ('ABSOLUTE_MAXIMUM','RECOMMENDED_OPERATING','TYPICAL','NOMINAL','MEASURED',
         'CALCULATED','INTERFACE_LIMIT','UNKNOWN')),
    tolerance TEXT,
    source_status TEXT NOT NULL CHECK (source_status IN
        ('SOURCE_VERIFIED','SOURCE_PARTIAL','SOURCE_CONFLICT','SOURCE_MISSING')),
    engineering_status TEXT NOT NULL CHECK (engineering_status IN
        ('PRELIMINARY','REVIEW_REQUIRED','BLOCKED','APPROVED_FOR_DESIGN','IMPLEMENTED','VERIFIED_BY_TEST')),
    related_risk_id TEXT REFERENCES risks,
    blocking_reason TEXT,
    notes TEXT
);
CREATE TABLE requirement_sources (
    requirement_id TEXT NOT NULL REFERENCES requirements,
    source_id TEXT NOT NULL REFERENCES catalog,
    document_identifier TEXT NOT NULL,
    revision TEXT NOT NULL,
    printed_page TEXT,
    section TEXT,
    "table" TEXT,
    figure TEXT,
    original_record_id TEXT NOT NULL,
    evidence_status TEXT NOT NULL CHECK (evidence_status IN
        ('SOURCE_VERIFIED','SOURCE_PARTIAL','SOURCE_CONFLICT','SOURCE_MISSING')),
    PRIMARY KEY (requirement_id,source_id,original_record_id),
    CHECK (coalesce(printed_page,section,"table",figure) IS NOT NULL)
);
CREATE TABLE requirement_verification (
    requirement_id TEXT PRIMARY KEY NOT NULL REFERENCES requirements,
    verification_method TEXT NOT NULL,
    acceptance_criteria TEXT NOT NULL
);
CREATE TABLE requirement_subsystems (
    requirement_id TEXT NOT NULL REFERENCES requirements,
    subsystem_id TEXT NOT NULL REFERENCES subsystem_registry,
    PRIMARY KEY (requirement_id,subsystem_id)
);
CREATE TABLE requirement_dependencies (
    requirement_id TEXT NOT NULL REFERENCES requirements,
    depends_on TEXT NOT NULL REFERENCES requirements,
    reason TEXT NOT NULL,
    PRIMARY KEY (requirement_id,depends_on),
    CHECK (requirement_id <> depends_on)
);
CREATE TABLE requirement_conflicts (
    requirement_id TEXT NOT NULL REFERENCES requirements,
    conflict_id TEXT NOT NULL REFERENCES conflicts,
    PRIMARY KEY (requirement_id,conflict_id)
);
CREATE TABLE requirement_gaps (
    requirement_id TEXT NOT NULL REFERENCES requirements,
    gap_id TEXT NOT NULL REFERENCES engineering_gaps,
    PRIMARY KEY (requirement_id,gap_id)
);
CREATE INDEX by_sheet ON requirement_subsystems(subsystem_id);
CREATE INDEX by_source ON requirement_sources(source_id,original_record_id);
CREATE INDEX by_status ON requirements(engineering_status,source_status);
CREATE INDEX by_dependency ON requirement_dependencies(depends_on);
CREATE INDEX by_gap ON requirement_gaps(gap_id);
CREATE INDEX by_conflict ON requirement_conflicts(conflict_id);

CREATE VIEW inventory AS
SELECT r.*, v.verification_method, v.acceptance_criteria
FROM requirements r JOIN requirement_verification v USING(requirement_id);

CREATE VIEW commercial_baseline AS
SELECT * FROM inventory WHERE applicable_variant='JAO commercial 64GB';

CREATE VIEW traceability AS
SELECT s.source_id,s.document_identifier,s.revision,s.printed_page,s.section,s."table",s.figure,
       s.original_record_id,s.evidence_status,r.requirement_id,r.requirement_statement,
       r.applicable_variant,r.engineering_status,m.subsystem_id,k.subsystem_name,k.schematic_filename,
       r.verification_method,r.acceptance_criteria
FROM inventory r JOIN requirement_sources s USING(requirement_id)
LEFT JOIN requirement_subsystems m USING(requirement_id)
LEFT JOIN subsystem_registry k ON k.subsystem_id=m.subsystem_id;

CREATE VIEW open_dependencies AS
SELECT d.requirement_id,'PREREQUISITE' AS kind,d.depends_on AS dependency,
       r.engineering_status AS status,d.reason AS detail
FROM requirement_dependencies d JOIN requirements r ON r.requirement_id=d.depends_on
WHERE r.engineering_status IN ('PRELIMINARY','REVIEW_REQUIRED','BLOCKED')
UNION ALL
SELECT requirement_id,'GAP',gap_id,blocking_category,closure_evidence
FROM requirement_gaps JOIN engineering_gaps USING(gap_id) JOIN gap_categories USING(gap_id)
UNION ALL
SELECT requirement_id,'CONFLICT',conflict_id,resolution_status,remaining_action
FROM requirement_conflicts JOIN conflicts USING(conflict_id) WHERE resolution_status <> 'RESOLVED';
