PRAGMA foreign_keys=ON;

CREATE TABLE documents(
    source_id TEXT PRIMARY KEY NOT NULL,
    document TEXT NOT NULL, revision TEXT NOT NULL, sha256 TEXT NOT NULL
);
CREATE TABLE contact_registry(
    contact_id TEXT PRIMARY KEY NOT NULL,
    connector_position TEXT UNIQUE NOT NULL,
    connector_row TEXT NOT NULL, connector_column INTEGER NOT NULL,
    module_signal_name TEXT NOT NULL, original_signal_name TEXT NOT NULL, legacy_signal_name TEXT,
    soc_package_ball TEXT, soc_signal_name TEXT, gpio_identifier TEXT,
    reserved_status TEXT NOT NULL CHECK(reserved_status IN ('RESERVED','NOT_RESERVED')),
    commercial_applicability TEXT NOT NULL, industrial_applicability TEXT,
    evidence_status TEXT NOT NULL,
    engineering_status TEXT NOT NULL CHECK(engineering_status='REVIEW_REQUIRED'),
    approval_status TEXT NOT NULL CHECK(approval_status='NOT_APPROVED'),
    notes TEXT,
    UNIQUE(connector_row,connector_column),
    CHECK(contact_id='ORIN-PIN-'||connector_position),
    CHECK(connector_position=connector_row||connector_column),
    CHECK((module_signal_name='RSVD')=(reserved_status='RESERVED')),
    CHECK(module_signal_name!='SYS_VIN_SV')
);
CREATE TABLE contact_sources(
    contact_id TEXT NOT NULL REFERENCES contact_registry,
    role TEXT NOT NULL, source_id TEXT NOT NULL REFERENCES documents,
    source_worksheet TEXT, source_cell TEXT, source_row INTEGER,
    locator TEXT NOT NULL,
    PRIMARY KEY(contact_id,role)
);
CREATE TABLE source_cells(
    contact_id TEXT NOT NULL, role TEXT NOT NULL, cell TEXT NOT NULL,
    literal TEXT NOT NULL, PRIMARY KEY(contact_id,role,cell),
    FOREIGN KEY(contact_id,role) REFERENCES contact_sources
);
CREATE TABLE connector_matrix(
    contact_id TEXT PRIMARY KEY NOT NULL REFERENCES contact_registry,
    matrix_cell TEXT NOT NULL UNIQUE,
    matrix_row INTEGER NOT NULL, matrix_column INTEGER NOT NULL,
    row_header TEXT NOT NULL, column_header TEXT NOT NULL,
    matrix_label TEXT NOT NULL, reconciliation TEXT NOT NULL,
    UNIQUE(matrix_row,matrix_column)
);
CREATE TABLE contact_groups(
    group_id TEXT PRIMARY KEY NOT NULL, group_name TEXT NOT NULL
);
CREATE TABLE contact_classification(
    contact_id TEXT PRIMARY KEY NOT NULL REFERENCES contact_registry,
    functional_group TEXT NOT NULL REFERENCES contact_groups,
    signal_category TEXT NOT NULL,
    configuration_class TEXT NOT NULL CHECK(configuration_class IN
    ('FIXED_FUNCTION','CONFIGURABLE','SUPPLY','GROUND','RESERVED','UNCERTAIN')),
    mux_match TEXT NOT NULL CHECK(mux_match IN ('ABSENT','EXACT','LEGACY_ONLY')),
    basis TEXT NOT NULL
);
CREATE TABLE contact_electrical_properties(
    contact_id TEXT PRIMARY KEY NOT NULL REFERENCES contact_registry,
    electrical_direction TEXT CHECK(electrical_direction IN ('Input','Output','Bidir')),
    direction_reference TEXT NOT NULL CHECK(direction_reference='MODULE'),
    voltage_domain TEXT, nominal_voltage TEXT, maximum_voltage TEXT, minimum_voltage TEXT,
    logic_standard TEXT, active_level TEXT, default_function TEXT, default_pull TEXT,
    boot_state TEXT, power_off_state TEXT, unused_pin_instruction TEXT,
    voltage_basis TEXT, pad_code TEXT, mux_por TEXT, strap TEXT,
    customer_selected_function TEXT CHECK(customer_selected_function IS NULL),
    carrier_net TEXT CHECK(carrier_net IS NULL)
);
CREATE TABLE contact_functions(
    contact_id TEXT NOT NULL, role TEXT NOT NULL, source_cell TEXT NOT NULL,
    slot TEXT NOT NULL, function_name TEXT NOT NULL, direction_code TEXT, function_group TEXT,
    disposition TEXT NOT NULL CHECK(disposition IN ('REFERENCE_ONLY','QUARANTINED','TEMPLATE_ONLY')),
    PRIMARY KEY(contact_id,role,source_cell),
    FOREIGN KEY(contact_id,role,source_cell) REFERENCES source_cells
);
CREATE TABLE contact_discrepancies(
    contact_id TEXT NOT NULL REFERENCES contact_registry, issue TEXT NOT NULL,
    status TEXT NOT NULL, evidence TEXT NOT NULL, action TEXT NOT NULL,
    PRIMARY KEY(contact_id,issue)
);
CREATE TABLE requirements(
    requirement_id TEXT PRIMARY KEY NOT NULL, title TEXT NOT NULL,
    engineering_status TEXT NOT NULL, acceptance_criteria TEXT NOT NULL
);
CREATE TABLE contact_requirements(
    contact_id TEXT NOT NULL REFERENCES contact_registry,
    requirement_id TEXT NOT NULL REFERENCES requirements,
    scope TEXT NOT NULL CHECK(scope IN ('INVENTORY','SIGNAL','CONDITIONAL')),
    PRIMARY KEY(contact_id,requirement_id)
);
CREATE INDEX reverse_requirement ON contact_requirements(requirement_id);
CREATE INDEX by_category ON contact_classification(signal_category);
CREATE INDEX by_source ON contact_sources(source_id,source_worksheet,source_row);
CREATE TABLE kicad_pin_type_candidates(
    contact_id TEXT PRIMARY KEY NOT NULL REFERENCES contact_registry,
    candidate_type TEXT NOT NULL CHECK(candidate_type IN ('input','output','bidirectional',
        'tri_state','passive','power_in','power_out','open_collector','open_emitter',
        'no_connect','unspecified')),
    direction_reference TEXT NOT NULL CHECK(direction_reference='MODULE'),
    source_evidence TEXT NOT NULL, confidence TEXT NOT NULL,
    required_review TEXT NOT NULL CHECK(required_review='INDEPENDENT_REVIEW'),
    justification TEXT NOT NULL
);
CREATE TABLE differential_pairs(
    pair_id TEXT PRIMARY KEY NOT NULL,
    positive_contact TEXT NOT NULL UNIQUE REFERENCES contact_registry,
    negative_contact TEXT NOT NULL UNIQUE REFERENCES contact_registry,
    interface_family TEXT NOT NULL, controller TEXT, lane_index TEXT,
    signal_direction TEXT, direction_reference TEXT NOT NULL CHECK(direction_reference='MODULE'),
    polarity TEXT NOT NULL CHECK(polarity='P/N'), source_reference TEXT NOT NULL,
    verification_status TEXT NOT NULL CHECK(verification_status IN ('SOURCE_MATCH_ONLY','DIRECTION_HOLD')),
    CHECK(positive_contact!=negative_contact)
);
CREATE TABLE pair_options(
    pair_id TEXT NOT NULL REFERENCES differential_pairs, interface_family TEXT NOT NULL,
    controller TEXT NOT NULL, lane_index TEXT, source_reference TEXT NOT NULL,
    PRIMARY KEY(pair_id,interface_family,controller)
);
CREATE VIEW pair_members AS
SELECT positive_contact AS contact_id,pair_id AS differential_pair_id,'P' AS differential_polarity
FROM differential_pairs UNION ALL
SELECT negative_contact,pair_id,'N' FROM differential_pairs;

CREATE VIEW contacts AS
SELECT r.*,c.functional_group,c.signal_category,c.configuration_class,c.mux_match,
    e.electrical_direction,e.direction_reference,e.voltage_domain,e.nominal_voltage,
    e.maximum_voltage,e.minimum_voltage,e.logic_standard,e.active_level,
    p.differential_pair_id,p.differential_polarity,e.default_function,e.default_pull,
    e.boot_state,e.power_off_state,e.unused_pin_instruction,e.voltage_basis,e.pad_code,
    e.mux_por,e.strap,e.customer_selected_function,e.carrier_net,
    d.document AS reference_document,d.revision AS source_revision,
    s.source_worksheet,s.source_cell,s.source_row,k.candidate_type,k.confidence
FROM contact_registry r JOIN contact_classification c USING(contact_id)
JOIN contact_electrical_properties e USING(contact_id)
JOIN kicad_pin_type_candidates k USING(contact_id)
JOIN contact_sources s USING(contact_id) JOIN documents d USING(source_id)
LEFT JOIN pair_members p USING(contact_id) WHERE s.role='PIN';
