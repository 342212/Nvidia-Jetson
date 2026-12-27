-- C02-A. Millimetres in the planning plane only. No nets or pads.
PRAGMA foreign_keys=ON;
CREATE TABLE unit_registry (
 unit_id TEXT PRIMARY KEY, unit_index INTEGER UNIQUE NOT NULL CHECK(unit_index>0),
 display_identifier TEXT UNIQUE NOT NULL, functional_name TEXT NOT NULL,
 functional_description TEXT NOT NULL, primary_subsystem TEXT NOT NULL,
 secondary_subsystem TEXT, physical_contact_count INTEGER CHECK(physical_contact_count>0),
 differential_pair_count INTEGER, restricted_contact_count INTEGER,
 left_pin_count INTEGER, right_pin_count INTEGER, top_pin_count INTEGER, bottom_pin_count INTEGER,
 proposed_width_mm REAL, proposed_height_mm REAL, target_sheet TEXT NOT NULL,
 engineering_status TEXT CHECK(engineering_status='REVIEW_REQUIRED'),
 CHECK(left_pin_count+right_pin_count+top_pin_count+bottom_pin_count=physical_contact_count)
);
CREATE TABLE contact_ownership (
 contact_id TEXT PRIMARY KEY NOT NULL, connector_position TEXT UNIQUE NOT NULL,
 unit_id TEXT NOT NULL REFERENCES unit_registry, functional_group TEXT, signal_name TEXT NOT NULL,
 display_name TEXT, candidate_pin_side TEXT CHECK(candidate_pin_side IN ('left','right')),
 candidate_pin_order INTEGER CHECK(candidate_pin_order>0), candidate_pin_type TEXT,
 pair_id TEXT, pair_polarity TEXT, alternate_function_reference TEXT, source_reference TEXT NOT NULL,
 review_disposition TEXT, related_finding_ids TEXT, connection_permission TEXT CHECK(connection_permission='DENIED'),
 notes TEXT, band TEXT, x_mm REAL, y_mm REAL, visible INTEGER CHECK(visible=1),
 restriction TEXT, review_proposal TEXT, review_reason TEXT,
 UNIQUE(unit_id,candidate_pin_side,candidate_pin_order), UNIQUE(unit_id,x_mm,y_mm),
 UNIQUE(pair_id,pair_polarity), CHECK(contact_id='ORIN-PIN-'||connector_position)
);
CREATE TABLE unit_interfaces (
 unit_id TEXT REFERENCES unit_registry, interface TEXT, contacts INTEGER,
 context TEXT, PRIMARY KEY(unit_id,interface)
);
CREATE TABLE unit_sheet_mapping (
 unit_id TEXT PRIMARY KEY REFERENCES unit_registry, target_sheet TEXT, page INTEGER,
 sheet_uuid TEXT, hierarchical_path TEXT, origin_x_mm REAL, origin_y_mm REAL,
 envelope_width_mm REAL, envelope_height_mm REAL
);
CREATE TABLE unit_dimensions (
 unit_id TEXT PRIMARY KEY REFERENCES unit_registry, longest_name_chars INTEGER,
 estimated_max_label_mm REAL, left_min_mm REAL, right_min_mm REAL,
 minimum_width_mm REAL, minimum_height_mm REAL, width_mm REAL, height_mm REAL
);
CREATE TABLE unit_exceptions (
 contact_id TEXT PRIMARY KEY REFERENCES contact_ownership, unit_id TEXT REFERENCES unit_registry,
 restriction TEXT, disposition TEXT, finding_ids TEXT, permission TEXT CHECK(permission='DENIED')
);
CREATE TABLE unit_pair_mapping (
 pair_id TEXT PRIMARY KEY, unit_id TEXT REFERENCES unit_registry, family TEXT,
 positive TEXT UNIQUE REFERENCES contact_ownership, negative TEXT UNIQUE REFERENCES contact_ownership,
 controller TEXT, lane TEXT, direction_status TEXT, alternatives TEXT, source_reference TEXT,
 CHECK(positive<>negative)
);
CREATE TABLE unit_review_status (
 unit_id TEXT PRIMARY KEY REFERENCES unit_registry, preliminary INTEGER, changes INTEGER,
 needs_review INTEGER, blocked INTEGER, isolated INTEGER, native_release TEXT CHECK(native_release='DENIED')
);
