-- C02-V. All rows describe the commercial 64GB module at the module boundary.
PRAGMA foreign_keys=ON;
CREATE TABLE electrical_policy (
 contact_id TEXT PRIMARY KEY NOT NULL,
 connector_position TEXT UNIQUE NOT NULL CHECK(contact_id='ORIN-PIN-'||connector_position),
 unit_id TEXT NOT NULL, module_signal_name TEXT NOT NULL, original_signal_name TEXT,
 legacy_signal_name TEXT, original_candidate_type TEXT NOT NULL, reviewed_candidate_type TEXT NOT NULL,
 electrical_direction TEXT NOT NULL, direction_reference TEXT NOT NULL CHECK(direction_reference='MODULE'),
 output_topology TEXT NOT NULL, input_characteristics TEXT NOT NULL, voltage_domain TEXT,
 operating_mode TEXT NOT NULL, startup_behavior TEXT, shutdown_behavior TEXT, default_state TEXT,
 connection_policy TEXT NOT NULL, unused_pin_policy TEXT, required_external_components TEXT,
 prohibited_connections TEXT NOT NULL, source_reference TEXT NOT NULL CHECK(length(source_reference)>2),
 finding_id TEXT NOT NULL, evidence_status TEXT NOT NULL, approval_status TEXT NOT NULL CHECK(approval_status IN
 ('APPROVED_FOR_ARCHITECTURE','APPROVED_FOR_RESTRICTED_SYMBOL','CHANGE_REQUIRED','REVIEW_REQUIRED','ELECTRICAL_BLOCKED')),
 release_conditions TEXT NOT NULL, original_disposition TEXT NOT NULL, isolation TEXT NOT NULL,
 pinmux_status TEXT NOT NULL, firmware_qualification TEXT NOT NULL CHECK(firmware_qualification='UNQUALIFIED'),
 connection_eligibility TEXT NOT NULL CHECK(connection_eligibility='DENIED'),
 protocol_role TEXT NOT NULL CHECK(protocol_role='UNSELECTED'),
 representation TEXT NOT NULL CHECK(representation IN ('VISIBLE','VISIBLE_ISOLATED')),
 hardware_release TEXT NOT NULL CHECK(hardware_release='DENIED'),
 pair_id TEXT, polarity TEXT, review_group TEXT NOT NULL, variant TEXT NOT NULL CHECK(variant='JAO_64GB')
);
CREATE TABLE verification_rules (
 rule_id TEXT PRIMARY KEY NOT NULL, obligation TEXT NOT NULL, verification TEXT NOT NULL
);
CREATE TABLE connection_rules (
 contact_id TEXT NOT NULL REFERENCES electrical_policy,
 rule_id TEXT NOT NULL REFERENCES verification_rules,
 PRIMARY KEY(contact_id,rule_id)
);
CREATE TABLE electrical_exceptions (
 contact_id TEXT PRIMARY KEY NOT NULL REFERENCES electrical_policy, restriction TEXT NOT NULL,
 finding_ids TEXT NOT NULL, evidence TEXT NOT NULL, release_conditions TEXT NOT NULL
);
CREATE TABLE pin_type_decisions (
 contact_id TEXT PRIMARY KEY NOT NULL REFERENCES electrical_policy, previous TEXT NOT NULL,
 proposed TEXT, reviewed TEXT NOT NULL, disposition TEXT NOT NULL, basis TEXT NOT NULL,
 erc_limitation TEXT NOT NULL, verification TEXT NOT NULL
);
CREATE TABLE mandatory_connections (
 contact_id TEXT PRIMARY KEY NOT NULL REFERENCES electrical_policy, path TEXT NOT NULL,
 destination TEXT NOT NULL, component TEXT, resistance_ohms INTEGER
);
CREATE TABLE prohibited_connections (
 contact_id TEXT NOT NULL REFERENCES electrical_policy, prohibition TEXT NOT NULL,
 PRIMARY KEY(contact_id,prohibition)
);
CREATE TABLE unresolved_properties (
 contact_id TEXT NOT NULL REFERENCES electrical_policy, property TEXT NOT NULL,
 evidence_needed TEXT NOT NULL, PRIMARY KEY(contact_id,property)
);
CREATE TABLE requirement_links (
 contact_id TEXT NOT NULL REFERENCES electrical_policy, requirement_id TEXT NOT NULL,
 scope TEXT NOT NULL, parent_condition TEXT NOT NULL, review_filter TEXT NOT NULL,
 parent_status TEXT NOT NULL, PRIMARY KEY(contact_id,requirement_id)
);
