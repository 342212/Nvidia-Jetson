"""Build the C02-V policy overlay from controlled, locally authorized inputs."""
import argparse
import csv
import hashlib
import io
import json
import sqlite3
import sys
from collections import Counter
from contextlib import closing
from pathlib import Path

import fitz
import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "verification"))
import validate_symbol_architecture as arch
from validate_symbol_architecture import require, reader, ROOT, VAL

POLICY = ROOT / "hardware/pinmux/electrical_policy"
TABLES = ("electrical_policy", "connection_rules", "electrical_exceptions", "pin_type_decisions",
          "mandatory_connections", "prohibited_connections", "unresolved_properties", "verification_rules")
RULES = {
    "MUST_CONNECT": ("Physical obligation", "Inspect every required terminal independently"),
    "MUST_CONNECT_SUPPLY": ("Correct commercial rail", "Check domain and source independently"),
    "MUST_CONNECT_GROUND": ("Ordinary return", "Require the project ground reference"),
    "MUST_CONNECT_THROUGH_COMPONENT": ("Dedicated strap path", "Exactly one series 0 ohm resistor to ground"),
    "MUST_REMAIN_UNCONNECTED": ("No attachment", "Reject nets, aliases and external functions"),
    "CONDITIONAL_CONNECTION": ("Condition applies", "Require evidence for each parent predicate"),
    "OPTIONAL_CONNECTION": ("Optional function", "Verify both used and unused treatment"),
    "INTERNAL_CONNECTION": ("Internal relationship", "Check effective continuity and incompatible drivers"),
    "FIRMWARE_DEPENDENT": ("Boot and runtime", "Require qualified pinmux and BSP evidence"),
    "MODE_DEPENDENT": ("Alternative roles", "No role without explicit mode and direction evidence"),
    "REVIEW_HOLD": ("Unresolved use", "Keep isolated until separately requalified"),
    "ELECTRICAL_BLOCKED": ("Critical conflict", "No assignment or driver override"),
    "QUARANTINE": ("Displaced template literal", "Forbid selection and derived configuration"),
    "NO_RELEASE": ("Planning only", "No production connection permitted by this revision"),
}
SPECIAL = {
    "E26": ("CLOCK_CONFLICT", "NVIDIA C7 direction for both legs and states", "DG 45,47,49-50"),
    "E27": ("CLOCK_CONFLICT", "NVIDIA C7 direction for both legs and states", "DG 45,47,49-50"),
    "A61": ("ALERT_BUFFER", "Resolve OD versus CMOS, levels and POR/off state", "DG 17-18,116"),
    "J60": ("SC7_DIRECTION", "Resolve output versus bidirectional across SC7 and POR", "DG 17-18"),
    "L52": ("SHUTDOWN_STAGE", "Verify output topology, bias and thermal timing", "DG 17-18,20-26"),
    "L55": ("SHARED_FAULT", "Verify low assertion, Hi-Z release, sink limits and power sequence", "DG 16,19-25"),
    "D37": ("RTC_LIMIT_HOLD", "Confirm FAB range, loaded interval, off state and source", "DS 48-49 / DG 16 / SCH Power 14"),
    "J62": ("MANDATORY_0R_GROUND", "Verify sole zero-ohm ground path and actual fitted resistor", "DG 7,112"),
    "L53": ("COMMERCIAL_OPEN", "Check commercial identity and absence of any net", "DG 7,16"),
    "A3": ("PRESENCE_LOOP", "Check internal loop and reference ground end if used", "DG 17-18,26"),
    "L63": ("PRESENCE_LOOP", "Check internal loop and reference button return if used", "DG 17-18,26"),
}
REVIEW = {
    "MODE_REVIEW": "Verify exact pad mode, logic supply, buffer, pulls and POR-to-BSP transition",
    "STRAP_REVIEW": "Check sampled level, external loading, recovery and buffered direction",
    "UNUSED_CLOCK": "Keep unused and verify mode-specific open or termination guidance",
    "INTERNAL_GROUND_ID": "Check sensing current and internal ground identity",
    "INTERNAL_OPEN_ID": "Check sensing bias and internally open identity",
    "INTERFACE_REVIEW": "Verify power order, driver type, pull network and off-state isolation",
    "TEMPLATE_QUARANTINE": "Correct row choices and independently verify generated BSP configuration",
    "RESERVED_OPEN": "Verify commercial identity and no attachment in source and netlist",
    "LEGACY_OPEN": "No alias selection, no assignment or external attachment",
}
EXTRA = {"G53": "Verify AUX versus DDC and external pulls", "G54": "Verify AUX versus DDC and external pulls",
         "L56": "Check sink-only alert versus GPIO, bias and POR state",
         "H51": "Review MDC clock function and management timing",
         "K49": "Review MDIO turnaround, pull and management timing"}


def parse():
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("files", "review", "architecture", "private"):
        cli.add_argument("--"+name, type=Path, required=True)
    cli.add_argument("--database", type=Path, default=arch.DB)
    cli.add_argument("--requirements", type=Path, default=arch.REQ / "orion_requirements.sqlite")
    return cli.parse_args()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources(files, rows):
    hashes = json.loads((VAL/"A06V_review_summary.json").read_text())["source_checks"]["hashes"]
    for name in ("DG.pdf", "DS.pdf", "MUX.xlsm"):
        require(digest(files/name) == hashes[name.split(".")[0]], "Source drift "+name)
    with fitz.open(files/"DG.pdf") as guide:
        content = guide.embfile_get(2)
        require(hashlib.sha256(content).hexdigest() == hashes["PIN"], "PIN drift")
        require(hashlib.sha256(guide.embfile_get(3)).hexdigest() == hashes["SCH"], "SCH drift")
    book = openpyxl.load_workbook(io.BytesIO(content), data_only=False)
    grid = book["Jetson_AGX_Orin_Pin_Matrix"]
    pin = book["Jetson_AGX_Orin_DG"]
    require("unless otherwise directed" in book["Readme_Legend_Revision_History"]["D31"].value, "legend")
    for k, r in rows.items():
        i = r["sources"]["PIN"][-1]
        matrix = grid[r["sources"]["MATRIX"][2]].value
        require(pin[f"C{i}"].value == k and pin[f"D{i}"].value == r["original"], k+" identity")
        desc = pin[f"J{i}"].value
        if k == "J62":
            require(all("Connect to GND through 0Ω resistor" in v for v in (desc, matrix)), "strap")
        elif k == "L53":
            require("JAO: RSVD" in desc and "JAO: RSVD" in matrix and r["name"] == "RSVD", "commercial")
        elif r["name"] == "RSVD":
            require(desc == "Reserved" and matrix == "RSVD" and r["unused"] == "RESERVED_OPEN", k+" exclusion")
        if k in ("A3", "L63"):
            peer = "PRSNT1" if k == "A3" else "PRSNT0"
            require("Tied to "+peer in desc and r["name"] in matrix, "loop "+k)
    book.close()
    return hashes


def load(args):
    authority = arch.evidence(args.review, args.database)
    rows = authority[0]
    report = json.loads((VAL/"C02A_architecture.json").read_text())
    plan = arch.pinned(args.architecture/"architecture.json", report["digest"])
    require(arch.validate(plan, authority) == plan["audit"] == report["audit"], "C02-A drift")
    arch.check_files(args.architecture, plan)
    hashes = sources(args.files, rows)
    with closing(reader(args.database)) as db:
        pins = {r["connector_position"]: dict(r) for r in db.execute("SELECT * FROM contacts")}
        links = [tuple(r) for r in db.execute("SELECT * FROM contact_requirements ORDER BY 1,2")]
        quarantine = {r[0] for r in db.execute("SELECT contact_id FROM contact_discrepancies "
                      "WHERE issue='TEMPLATE_OUTSIDE_CHOICES' AND status='QUARANTINED'")}
    require(quarantine == {p["contact_id"] for p in plan["contact_ownership"]
                           if p["restriction"] == "TEMPLATE_QUARANTINE"}, "quarantine mismatch")
    with closing(reader(args.requirements)) as db:
        parents = {r["requirement_id"]: dict(r) for r in db.execute("SELECT * FROM requirements")}
    return plan, rows, pins, links, parents, hashes


def classify(p, x, c):
    k, name = p["connector_position"], p["signal_name"]
    kind, before = p["restriction"], p["review_disposition"]
    cid = p["contact_id"]
    typ = old = x["candidate"]
    rules, forbidden = {"NO_RELEASE"}, {"UNRELEASED_CONNECTION", "FUNCTION_SELECTION"}
    group = kind or "PRELIMINARY"
    release = REVIEW.get(kind, "Verify variant, selected function, domain and power states")
    extra_source = ""
    if k in SPECIAL:
        group, release, extra_source = SPECIAL[k]
    elif k in EXTRA:
        release = EXTRA[k]
    if kind == "MODE_REVIEW":
        group += "_" + x["category"]
    if "A06V-021" in p["related_finding_ids"]:
        release += ". Obtain SPI figure clarification"
    decision = dict(zip(arch.STATUS, ("APPROVED_FOR_ARCHITECTURE", "APPROVED_FOR_RESTRICTED_SYMBOL",
                                      "REVIEW_REQUIRED", "ELECTRICAL_BLOCKED")))[before]
    path = external = None
    basis = p["review_reason"]
    limitation = "ERC cannot verify configured behavior or power state"
    unused = c["unused_pin_instruction"]
    direction = x["direction"] or "UNKNOWN"
    topology = "UNVERIFIED"
    if x["standard"] == "OPEN_DRAIN":
        topology = "OD_CAPABILITY_ONLY"
    if name in ("SYS_VIN_HV", "SYS_VIN_MV", "GND"):
        ground = name == "GND"
        rules.update(("MUST_CONNECT", "MUST_CONNECT_GROUND" if ground else "MUST_CONNECT_SUPPLY"))
        path = (cid, "DIRECT", name, None, None)
        group, unused = ("RETURN" if ground else "MAIN_SUPPLY"), "NO_UNUSED_CONTACT"
        extra_source = "DG 16-18 / DS 49"
        direction = "RETURN" if ground else "Input"
    elif k == "J62":
        typ, direction, topology = "passive", "STRAP", "NOT_APPLICABLE"
        rules.update(("MUST_CONNECT", "MUST_CONNECT_THROUGH_COMPONENT"))
        forbidden.update(("DIRECT_GROUND", "OTHER_LOAD", "BYPASS"))
        external, path = "SERIES_0_OHM_TO_GND", (cid, "SERIES_ONLY", "GND", "RESISTOR", 0)
        basis, limitation = "Matrix and J395 override RSVD", "Passive cannot require resistor or detect bypass"
        unused = "MANDATORY"
    elif name == "RSVD":
        typ, direction, topology = "no_connect", "NONE", "NOT_APPLICABLE"
        rules.add("MUST_REMAIN_UNCONNECTED")
        forbidden.update(("ANY_NET", "LEGACY_ROLE", "POWER", "GPIO"))
        unused, extra_source = "OPEN", extra_source or "PIN D31 / DG 7"
        basis, limitation = "Commercial open verified from row and matrix", "Inspect even stubs and aliases"
    elif k in ("A3", "L63"):
        typ, direction, topology = "passive", "CONTINUITY", "NOT_APPLICABLE"
        rules.update(("INTERNAL_CONNECTION", "OPTIONAL_CONNECTION", "CONDITIONAL_CONNECTION"))
        forbidden.update(("ACTIVE_DRIVE", "LOOP_SHORT"))
        basis = "Reciprocal on-module tie in PIN J178 and J179"
        limitation = "ERC cannot traverse the internal link"
    else:
        rules.add("CONDITIONAL_CONNECTION")
        if k == "D37":
            rules.add("OPTIONAL_CONNECTION")
            forbidden.update(("RECHARGEABLE", "SUPERCAPACITOR", "OUTSIDE_RTC_RANGE"))
        if k == "H40":
            rules.add("INTERNAL_CONNECTION")
            forbidden.add("ACTIVE_DRIVE")
        if x["pair"] or x["gpio"] or x["functions"]:
            rules.add("MODE_DEPENDENT")
        if "MUX" in x["sources"] or x["gpio"]:
            rules.add("FIRMWARE_DEPENDENT")
    if kind:
        rules.add("REVIEW_HOLD")
    if before == "BLOCKED":
        rules.add("ELECTRICAL_BLOCKED")
        forbidden.add("DIRECTION_OVERRIDE")
        direction = "Output" if k == "L52" else "SHARED_LOW_ASSERT" if k == "L55" else "DISPUTED"
    if k == "L55":
        topology = "CARRIER_LOW_OR_HIZ_ONLY"
        forbidden.update(("ACTIVE_HIGH", "ADDITIONAL_PULLUP"))
    if x["outside"]:
        rules.update(("QUARANTINE", "FIRMWARE_DEPENDENT"))
        forbidden.add("TEMPLATE_SELECTION")
    if before == "CHANGE_RECOMMENDED":
        require(typ == p["review_proposal"] and old == "unspecified" and typ != old, k+" change")
    else:
        require(typ == old, k+" unreviewed change")
    refs = dict(x["sources"], PIN_fields="D:N row "+str(x["sources"]["PIN"][-1]))
    if extra_source:
        refs["qualification"] = extra_source
    sources_json = json.dumps(refs, sort_keys=True)
    row = dict(contact_id=cid, connector_position=k, unit_id=p["unit_id"], module_signal_name=name,
               original_signal_name=x["original"], legacy_signal_name=x["legacy"], original_candidate_type=old,
               reviewed_candidate_type=typ, electrical_direction=direction, direction_reference="MODULE",
               output_topology=topology, input_characteristics=x["standard"] or "UNVERIFIED",
               voltage_domain="GND" if name == "GND" else x["voltage"][0] if x["voltage"] else None,
               operating_mode="UNSELECTED", startup_behavior=x["boot"], shutdown_behavior=c["power_off_state"],
               default_state=x["pull"], connection_policy=" ".join(sorted(rules)), unused_pin_policy=unused,
               required_external_components=external, prohibited_connections=" ".join(sorted(forbidden)),
               source_reference=sources_json, finding_id=p["related_finding_ids"], evidence_status=c["evidence_status"],
               approval_status=decision, release_conditions=release, original_disposition=before, isolation=kind,
               pinmux_status="QUARANTINED" if x["outside"] else "UNSELECTED" if "MUX" in x["sources"] else "NO_ROW",
               firmware_qualification="UNQUALIFIED", connection_eligibility="DENIED", protocol_role="UNSELECTED",
               representation="VISIBLE_ISOLATED" if kind else "VISIBLE", hardware_release="DENIED",
               pair_id=p["pair_id"], polarity=p["pair_polarity"], review_group=group, variant="JAO_64GB")
    reason = (cid, old, p["review_proposal"], typ, decision, basis, limitation, release)
    return row, reason, path

def columns(db, table):
    return [r[1] for r in db.execute("PRAGMA table_info("+table+")")]


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(fields)
        writer.writerows(rows)


def insert(db, table, values):
    db.execute("INSERT INTO "+table+" VALUES ("+",".join("?" for _ in values)+")", tuple(values))


def populate(db, inputs, review):
    plan, rows, pins, links, parents, hashes = inputs
    for key, rule in sorted(RULES.items()):
        insert(db, "verification_rules", (key, *rule))
    for p in sorted(plan["contact_ownership"], key=lambda r: r["contact_id"]):
        k, cid = p["connector_position"], p["contact_id"]
        row, decision, path = classify(p, rows[k], pins[k])
        insert(db, "electrical_policy", [row[col] for col in columns(db, "electrical_policy")])
        insert(db, "pin_type_decisions", decision)
        for rule in row["connection_policy"].split():
            insert(db, "connection_rules", (cid, rule))
        for ban in row["prohibited_connections"].split():
            insert(db, "prohibited_connections", (cid, ban))
        if path:
            insert(db, "mandatory_connections", path)
        if row["isolation"]:
            insert(db, "electrical_exceptions", (cid, row["isolation"], row["finding_id"],
                                                  row["source_reference"], row["release_conditions"]))
            insert(db, "unresolved_properties", (cid, row["review_group"], row["release_conditions"]))
        insert(db, "unresolved_properties", (cid, "RELEASE", "Independent review, variant and implementation evidence"))
    history = {("ORIN-PIN-"+r["position"], r["requirement"], r["scope"]): r
               for r in arch.csv_rows(review/"links.csv")}
    removed = {edge for edge, item in history.items() if item["review"] == "MANAGEMENT_NOT_LINE_RATE"}
    require(removed == {("ORIN-PIN-"+k, "REQ-ETH-0202", "SIGNAL") for k in ("H51", "K49")}
            and set(links) == set(history)-removed and len(links) == len(set(links)),
            "Rebuild connector mappings for C02-V or investigate traceability drift")
    for link in links:
        prior = history[link]
        parent = parents[link[1]]
        require(parent["applicable_variant"] == "JAO commercial 64GB" and
                (parent["applicability_condition"] or "") == prior["condition"] and
                parent["engineering_status"] == prior["status"], "requirement drift")
        insert(db, "requirement_links", (*link, prior["condition"], prior["review"], prior["status"]))


def build(args):
    folder = args.private.resolve()
    require(not folder.is_relative_to(ROOT), "Private output must be outside Git")
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    require(not any(folder.iterdir()), "Use a fresh private output directory")
    inputs = load(args)
    with closing(sqlite3.connect(folder/"electrical_policy.sqlite")) as db:
        db.executescript((POLICY/"schema.sql").read_text())
        with db:
            populate(db, inputs, args.review)
        require(db.execute("PRAGMA integrity_check").fetchone()[0] == "ok" and
                not db.execute("PRAGMA foreign_key_check").fetchall(), "policy database")
        for table in TABLES:
            write_csv(folder/(table+".csv"), columns(db, table), db.execute("SELECT * FROM "+table+" ORDER BY rowid"))
        print(dict(db.execute("SELECT approval_status,count(*) FROM electrical_policy GROUP BY 1")))


if __name__ == "__main__":
    build(parse())
