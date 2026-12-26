#!/usr/bin/env python3
"""Offline A06-C consistency checks and exact regeneration gate."""
from collections import defaultdict
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "generation"))
import build_connector_db as build
import connector_rules as rules
from connector_rules import require


def check_uphy(key, controller, lane, alternatives):
    # Independent block ordering from DG p37 Tables 7-4, 7-5, 7-6.
    blocks = ((0, 1, 20, 21, 22, 23, 10, 11), tuple(range(12, 20)), tuple(range(2, 10)))
    index = int(re.fullmatch(r"UPHY_(?:RX|TX)(\d+)", key)[1])
    number = int(lane)
    require(controller in ("UPHY0", "UPHY1", "UPHY2") and 0 <= number < 8 and
            blocks[int(controller[-1])][number] == index, "UPHY lane mismatch")
    expected = set()
    if controller == "UPHY0":
        if number <= 2:
            expected.add(("USB_SUPERSPEED", "P"+lane, lane))
        if number in (0, 3):
            expected.add(("PCIE", "C0" if number == 0 else "C1", "0"))
        if number >= 4:
            expected.add(("PCIE", "C4", str(number-4)))
    else:
        expected.add(("PCIE", "C5" if controller == "UPHY1" else "C7", lane))
        if controller == "UPHY2" and number == 4:
            expected.add(("MGBE", "MGBE0", None))
    require(expected == set(alternatives), key+" controller/option mismatch")


def verify_pairs(pairs, contacts, options):
    used = set()
    for pid, positive, negative, family, controller, lane, direction, ref, polarity, source, status in pairs:
        key = pid.removeprefix("PAIR-")
        for cid, side in ((positive, "P"), (negative, "N")):
            require(cid in contacts and cid not in used, "missing or reused pair member")
            used.add(cid)
            require(contacts[cid]["module_signal_name"] == key+"_"+side, "pair polarity or lane")
            require(status == "DIRECTION_HOLD" or contacts[cid]["electrical_direction"] == direction,
                    "pair direction")
        require((status == "DIRECTION_HOLD") == (key == "UPHY_REFCLK1") == (direction is None),
                "clock direction hold")
        if family == "UPHY":
            check_uphy(key, controller, lane, options[pid])
    return used


def validate(conn, sources):
    import sqlite3
    conn.row_factory = sqlite3.Row
    query = conn.execute

    def count(table):
        return query("SELECT count(*) FROM "+table).fetchone()[0]

    def distribution(table, column):
        return dict(query(f"SELECT {column},count(*) FROM {table} GROUP BY {column} ORDER BY 1"))

    require(query("PRAGMA integrity_check").fetchone()[0] == "ok", "integrity")
    require(not query("PRAGMA foreign_key_check").fetchall(), "foreign key")
    contacts = {r["contact_id"]: r for r in query("SELECT * FROM contacts")}
    require(len(contacts) == count("contacts") == count("contact_registry") == 699, "contact inventory")
    require(count("connector_matrix") == 699, "matrix coverage")
    require(not count("contact_registry r JOIN contact_functions f USING(contact_id) "
                      "WHERE reserved_status='RESERVED' AND disposition!='QUARANTINED'"),
            "reserved function exposed")
    for cid, r in contacts.items():
        pos = r["connector_position"]
        require(build.position(pos) == (r["connector_row"], r["connector_column"]), "coordinate parsing")
        if r["reserved_status"] == "RESERVED":
            require(r["signal_category"] == "RESERVED" and r["candidate_type"] == "unspecified" and
                    not any(r[k] for k in ("electrical_direction", "nominal_voltage", "gpio_identifier",
                                            "minimum_voltage", "maximum_voltage", "default_function")),
                    "reserved or Industrial misuse")
        if pos in rules.CRITICAL:
            require(r["original_signal_name"] == rules.CRITICAL[pos], "critical identity")
        if pos == "L53":
            require(r["module_signal_name"] == "RSVD" and r["industrial_applicability"] == "SV_INPUT",
                    "SV leakage")
        if pos == "J62":
            require("zero-ohm" in r["unused_pin_instruction"], "J62 exception")
        if r["module_signal_name"] not in ("SYS_VIN_HV", "SYS_VIN_MV"):
            require(r["minimum_voltage"] is None and r["maximum_voltage"] is None, "unsupported limits")
    require(not count("contact_registry r LEFT JOIN contact_requirements l USING(contact_id) "
                      "WHERE l.contact_id IS NULL"), "missing requirement")
    require({r[0] for r in query("SELECT connector_position FROM contact_discrepancies "
                               "JOIN contact_registry USING(contact_id) WHERE issue='LEGACY_ALIAS' "
                               "AND status='REVIEW_REQUIRED'")} == rules.LEGACY, "legacy holds")
    options = defaultdict(set)
    for pid, family, controller, lane, _ in query("SELECT * FROM pair_options"):
        options[pid].add((family, controller, lane))
    used = verify_pairs(query("SELECT * FROM differential_pairs"), contacts, options)
    require(len(used) == 186, "pair completeness")
    require(count("contacts WHERE configuration_class='SUPPLY'") == 50, "commercial power scope")
    require(count("contacts WHERE signal_category='GROUND'") == 245, "ground inventory")
    require(count("contacts WHERE signal_category='RESERVED'") == 38, "reserved inventory")
    # Replay all literals, coordinates and transformations from authenticated sources.
    # Comparing sets is safe only after key and row-count checks.
    for table, rows in build.normalize(sources).items():
        actual = {tuple(row) for row in query("SELECT * FROM "+table)}
        require(len(actual) == len(rows) and actual == set(rows), table+" differs from source replay")
    missing = {c: count("contacts WHERE "+c+" IS NULL") for c in (
        "electrical_direction", "nominal_voltage", "minimum_voltage", "maximum_voltage", "voltage_domain",
        "logic_standard", "active_level", "default_function", "boot_state", "power_off_state",
        "unused_pin_instruction", "default_pull", "soc_package_ball")}
    return {
        "scope": "A06-C commercial JAO 64GB normalization only",
        "result": "PASS", "physical_contacts": len(contacts), "matrix_exact": count(
            "connector_matrix WHERE reconciliation='EXACT'"),
        "matrix_exceptions": sorted(rules.EXCEPTIONS), "matrix_missing": 0, "matrix_extra": 0,
        "duplicate_ids": 0, "foreign_key_errors": 0, "integrity": "ok",
        "mux": distribution("contact_classification", "mux_match"),
        "mapped_identifiers": count("contacts WHERE mux_match!='ABSENT'"),
        "mux_slots_reference_only": count("contact_functions WHERE role='MUX' AND disposition='REFERENCE_ONLY'"),
        "mux_broken_names": sources[4], "legacy_holds": sorted(rules.LEGACY),
        "power_and_ground": distribution("contacts WHERE configuration_class IN ('SUPPLY','GROUND')",
                                         "module_signal_name"),
        "configuration": distribution("contact_classification", "configuration_class"),
        "classification": distribution("contact_classification", "signal_category"),
        "unclassified": count("contacts WHERE signal_category='UNCLASSIFIED'"),
        "power_outputs": count("contacts WHERE signal_category='POWER_OUTPUT'"),
        "candidate_types": distribution("kicad_pin_type_candidates", "candidate_type"),
        "pair_count": count("differential_pairs"), "pair_contacts": len(used),
        "pair_families": distribution("differential_pairs", "interface_family"),
        "pair_options": distribution("pair_options", "interface_family"),
        "pair_status": distribution("differential_pairs", "verification_status"),
        "discrepancies": distribution("contact_discrepancies", "status"),
        "missing_fields_including_inapplicable": missing,
        "requirement_links": distribution("contact_requirements", "scope"),
        "distinct_requirements": count("(SELECT DISTINCT requirement_id FROM contact_requirements)"),
        "contacts_with_targeted_links": count("(SELECT DISTINCT contact_id FROM contact_requirements "
                                             "WHERE scope!='INVENTORY')"),
        "sources": {key: sources[0][key]["sha256"] for key in ("DG", "PIN", "MUX")},
        "dg_rail_list_checked": bool(sources[5]), "electrical_approval": False,
        "mating_orientation_verified": False, "uphy_allocated": False, "physical_testing": False,
    }


if __name__ == "__main__":
    args = build.arguments()
    sources = build.read_sources(args.mux, args.guide, args.pin)
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        report = build.generate(root, sources)
        for item in root.rglob("*"):
            if item.is_file():
                dest = args.out / item.relative_to(root)
                require(dest.is_file() and item.read_bytes() == dest.read_bytes(), "missing or stale "+str(dest))
        print(json.dumps(report, indent=2, sort_keys=True))
