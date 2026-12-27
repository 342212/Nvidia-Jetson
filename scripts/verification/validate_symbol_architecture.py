"""Independent C02-A checks over an exported plan and read-only A06 evidence."""
import argparse
import csv
import hashlib
import json
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARCH = ROOT / "engineering/architecture/symbol"
VAL = ROOT / "validation"
DB = ROOT / "hardware/pinmux/connector/orion_connector.sqlite"
REQ = ROOT / "engineering/requirements/database"
BASE = "eba0ca4aa95408035fe2805ee3736e3d5b791d86"
STATUS = ("ACCEPTABLE_FOR_PRELIMINARY_SYMBOL", "CHANGE_RECOMMENDED", "REVIEW_REQUIRED", "BLOCKED")
LEGACY = {"L41", "L42", "L44", "L45", "L47", "L59"}
SPECIAL = {"E26": 1, "E27": 1, "A61": 2, "D37": 3, "J60": 4, "L52": 5,
           "L55": 6, "J62": 7, "L53": 8, **dict.fromkeys(LEGACY, 9)}
GRID = 2.54
TABLES = ("unit_registry", "contact_ownership", "unit_interfaces", "unit_sheet_mapping",
          "unit_dimensions", "unit_exceptions", "unit_pair_mapping", "unit_review_status")


def require(ok, why):
    if not ok:
        raise ValueError(why)


def csv_rows(path):
    with path.open(newline="", encoding="utf8") as f:
        return list(csv.DictReader(f))


def pinned(path, digest):
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == digest, "Review baseline drift: " + path.name)
    return json.loads(data) if path.suffix == ".json" else data


def reader(path):
    con = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    require(con.execute("pragma integrity_check").fetchone()[0] == "ok"
            and not con.execute("pragma foreign_key_check").fetchall(), "database integrity")
    return con


def hierarchy():
    """Resolve A06-P sheet identities against actual instance UUIDs and page numbers."""
    db = reader(REQ / "orion_requirements.sqlite")
    registry = [dict(r) for r in db.execute("select * from subsystem_registry order by subsystem_id")]
    db.close()
    root = ROOT / "hardware/kicad"
    all_pages = {p.name: p.read_text() for p in root.rglob("*.kicad_sch")}
    require(len(all_pages) == 50 and len(registry) == 41, "hierarchy size")
    groups = [v for k, v in all_pages.items() if k.startswith("G")]
    require(len(groups) == 8 and all(re.search(r'paper "A[34]"', s) for s in all_pages.values()), "paper")
    out = {}
    for r in registry:
        name = Path(r["schematic_filename"]).name
        sheet = all_pages[name]
        r["paper"] = re.search(r'paper "(A[34])"', sheet)[1]
        require(r["schematic_uuid"] in sheet and "(symbol\n" not in sheet, "sheet changed " + name)
        parents = [s for s in groups if '"' + name + '"' in s]
        require(len(parents) == 1, name)
        block = next(b for b in parents[0].split("(sheet\n") if '"' + name + '"' in b)
        parent, instance = r["hierarchical_path"].rsplit("/", 1)
        require(instance in block and parent in block, "path mismatch " + name)
        r["page"] = int(re.search(r'\(page "(\d+)"', block)[1])
        out[r["subsystem_id"]] = r
    require(len({r["page"] for r in out.values()}) == 41, "duplicate pages")
    return out


def evidence(review, database=DB):
    """Anchor dispositions and contact truth to reviewed artifacts, never a planning rule."""
    fields = pinned(review / "fields.json", "ebe62145d01b6b124ba5ccc4f464abd2790451fb550f2e953eceb0fe2fed8263")
    snapshot = pinned(review / "baseline.json", "18aacaa73a2d8015601c60f273b939a71124452ce492dc052c29dfb253fdbebf")
    pinned(VAL / "A06V_findings.csv", "9cb2ad1a987a943e9e10e1854163c35f9a05935dee0469b57daae755750a52e3")
    findings = csv_rows(VAL / "A06V_findings.csv")
    decisions = {r["position"]: r for r in fields if r["field"] == "candidate"}
    summary = json.loads((VAL / "A06V_review_summary.json").read_text())
    require(summary["gates"]["7"]["result"] == "PASS_WITH_RESTRICTIONS" and
            summary["gates"]["8"]["result"] == "FAIL", "gate drift")
    pinned(review / "links.csv", "9668a91baed47ffcaf6f3d9dd1068f512807afe0b5ee40fadf7849420b6bff80")
    conditional = {r["position"] for r in csv_rows(review / "links.csv") if r["review"] == "RETAIN_PARENT_CONDITION"}
    con = reader(database)
    hashes = {r["source_id"]: r["sha256"] for r in con.execute("select * from documents")}
    require(set(hashes) == {"DS", "DG", "MUX", "PIN"} and all(
        summary["source_checks"]["hashes"][k] == v for k, v in hashes.items()), "source provenance")
    rows = {}
    for r in con.execute("select * from contacts order by connector_position"):
        k = r["connector_position"]
        b = snapshot[k]
        require(k not in rows and r["contact_id"] == "ORIN-PIN-" + k and
                r["module_signal_name"] == b["name"] and r["candidate_type"] == b["candidate"]
                and r["signal_category"] == b["category"] and r["source_cell"] == b["sources"]["PIN"][2]
                and not r["carrier_net"] and not r["customer_selected_function"], k)
        pair = b["pair"] or {}
        require((r["differential_pair_id"], r["differential_polarity"]) ==
                (pair.get("key"), pair.get("side")), k + " pair")
        rows[k] = b | {"decision": decisions[k], "conditional": k in conditional}
    con.close()
    require(rows.keys() == decisions.keys() == snapshot.keys() and len(rows) == 699, "inventory")
    require(Counter(x["decision"]["status"] for x in rows.values()) ==
            dict(zip(STATUS, (475, 40, 178, 6))) == summary["type_decisions"], "review counts")
    return rows, findings, hierarchy()


def grid(x):
    return abs(x / GRID - round(x / GRID)) < 1e-6


def validate(plan, authority):
    """Deliberately no imports of the allocator or its ordering and measurement routines."""
    official, findings, sheets = authority
    pins = plan["contact_ownership"]
    units = plan["unit_registry"]
    require(plan["baseline"] == BASE and plan["native_release"] is False
            and plan["reference"] == "U1" and plan["library"] == "ORION-X64:Jetson_AGX_Orin_64GB",
            "identity or release")
    ids = [u["unit_id"] for u in units]
    require(len(set(ids)) == len(ids) and all(re.fullmatch("[A-Z][A-Z0-9_]*", s) for s in ids),
            "invalid unit identifier")
    by_pos = {r["connector_position"]: r for r in pins}
    missing = official.keys() - by_pos.keys()
    extra = by_pos.keys() - official.keys()
    duplicates = len(pins) - len(by_pos)
    require(not (missing or extra or duplicates) and len(pins) == 699, "contact conservation")
    require(len({r["contact_id"] for r in pins}) == len(pins), "duplicate ownership")
    require(plan["findings"] == findings, "finding schedule")
    holds = {r["contact_id"]: r for r in plan["unit_exceptions"]}
    pairs = {p["pair_id"]: p for p in plan["unit_pair_mapping"]}
    require(len(pairs) == len(plan["unit_pair_mapping"]) == 93, "pair inventory")
    require(set(pairs) == {x["pair"]["key"] for x in official.values() if x["pair"]}, "pair identity")
    selections = sum(bool(r.get(field)) for rows in (pins, pairs.values()) for r in rows
                     for field in ("carrier_net", "customer_selected_function", "selected_protocol"))
    require(not selections, "electrical assignment")
    counts = Counter()
    grouped = defaultdict(list)
    referenced = set()
    for k, x in official.items():
        r, d = by_pos[k], x["decision"]
        uid, name = r["unit_id"], x["name"]
        require(uid in ids and r["contact_id"] == x["position"][0] and
                r["signal_name"] == r["display_name"] == name and r["functional_group"] == x["category"],
                k + " identity")
        require(r["visible"] == 1 and r["connection_permission"] == "DENIED"
                and r["candidate_pin_type"] == x["candidate"] and r["review_disposition"] == d["status"]
                and r["review_proposal"] == d["proposal"] and r["review_reason"] == d["reason"], k + " authority")
        require(r["source_reference"] == json.dumps(x["sources"], sort_keys=True) and
                r["alternate_function_reference"] == json.dumps(x["functions"]), k + " evidence")
        restriction = r["restriction"]
        issues = r["related_finding_ids"].split()
        referenced.update(issues)
        must_hold = d["status"] != STATUS[0] or x["outside"]
        require(bool(restriction) == must_hold == (r["contact_id"] in holds), k + " isolation")
        if must_hold:
            h = holds[r["contact_id"]]
            require((h["unit_id"], h["restriction"], h["disposition"], h["finding_ids"], h["permission"]) ==
                    (uid, restriction, d["status"], r["related_finding_ids"], "DENIED"), k + " hold")
        if k in SPECIAL:
            require(f"A06V-{SPECIAL[k]:03}" in issues and must_hold, k + " specific hold")
        require((restriction == "TEMPLATE_QUARANTINE") == bool(x["outside"]), k + " quarantine")
        if x["outside"]:
            require({"A06V-010", "A06V-022"} <= set(issues), k + " template")
        if x["pair"] and any(o[1] == "UNUSED" for o in x["pair"]["options"]):
            require(restriction == "UNUSED_CLOCK", k + " unused")
        if k in ("H40", "K40"):
            require(uid == "SPECIAL" and restriction == ("INTERNAL_GROUND_ID" if k == "H40"
                    else "INTERNAL_OPEN_ID"), k + " identification")
        if k in LEGACY or k == "L53":
            require(uid == "RESERVED" and restriction == ("COMMERCIAL_OPEN" if k == "L53"
                    else "LEGACY_OPEN"), k + " exclusion")
        if name == "RSVD" and k not in LEGACY | {"L53"}:
            require((uid, restriction) == ("SPECIAL", "MANDATORY_0R_GROUND") if k == "J62"
                    else (uid, restriction) == ("RESERVED", "RESERVED_OPEN"), "reserved policy " + k)
        if k in ("A3", "L63"):
            require(uid == "SPECIAL" and restriction == "PRESENCE_LOOP", k + " loop")
        if name == "GND":
            require(re.fullmatch("GND[1-5]", uid), "ground placement")
        elif name.startswith("SYS_VIN"):
            require(uid == "MAIN" and name in ("SYS_VIN_HV", "SYS_VIN_MV"), "commercial rails")
        elif k == "D37":
            require(uid == "STANDBY" and restriction == "RTC_LIMIT_HOLD", "backup")
        elif k in ("E26", "E27"):
            require(uid == "CLOCK" and restriction == "DIRECTION_HOLD", k)
        if d["status"] == "BLOCKED":
            expected = "DIRECTION_HOLD" if k in ("E26", "E27", "J60") else "DRIVE_HOLD"
            require(restriction == expected, k + " blocked")
        pair = x["pair"] or {}
        require((r["pair_id"], r["pair_polarity"]) == (pair.get("key"), pair.get("side")), k + " polarity")
        if pair:
            p = pairs[pair["key"]]
            require((p["family"], p["unit_id"], p["controller"], p["lane"], p["direction_status"]) ==
                    (pair["family"], uid, pair["controller"], pair["lane"], pair["direction"] or "DIRECTION_HOLD")
                    and p["alternatives"] == json.dumps(pair["options"]), k + " pair metadata")
            require(p["positive" if pair["side"] == "P" else "negative"] == r["contact_id"], k + " pair ID")
            if pair["family"] == "UPHY":
                require(uid == pair["controller"], k + " physical block")
            if pair["side"] == "P":
                require(p["source_reference"] == p["positive"] + " / " + p["negative"] + " sources",
                        k + " pair evidence")
                require(p["negative"].removeprefix("ORIN-PIN-") in by_pos, k + " negative")
                mate = by_pos[p["negative"].removeprefix("ORIN-PIN-")]
                require(mate["unit_id"] == uid and mate["candidate_pin_side"] == r["candidate_pin_side"]
                        and mate["candidate_pin_order"] == r["candidate_pin_order"] + 1 and
                        abs(mate["y_mm"] - r["y_mm"] - GRID) < 1e-6, k + " adjacency")
        counts[name] += 1
        grouped[uid].append(r)
    require(referenced == {f["finding_id"] for f in findings}, "finding coverage")
    require([counts[n] for n in ("GND", "SYS_VIN_HV", "SYS_VIN_MV", "PMIC_BBATT")] ==
            [245, 39, 10, 1] and not counts["SYS_VIN_SV"], "power roster")
    require(len(holds) == len(plan["unit_exceptions"]) == sum(bool(r["restriction"]) for r in pins),
            "hold inventory")
    verify_layout(plan, grouped, sheets)
    endpoints = {(r["unit_id"], r["x_mm"], r["y_mm"]) for r in pins}
    return {"official": len(official), "owned": len(pins), "unique": len(by_pos),
            "unassigned": len(missing), "duplicates": duplicates, "unexpected": len(extra), "pairs": len(pairs),
            "isolated": len(holds), "findings": len(referenced), "units": len(units),
            "hidden": sum(not r["visible"] for r in pins), "stacked": len(pins)-len(endpoints),
            "connection_permissions": sum(r["connection_permission"] != "DENIED" for r in pins),
            "assigned_protocols": selections}


def verify_layout(plan, grouped, sheets):
    dims, mappings, decisions = [
        {r["unit_id"]: r for r in plan[t]} for t in ("unit_dimensions", "unit_sheet_mapping", "unit_review_status")]
    for table in ("unit_registry", "unit_dimensions", "unit_sheet_mapping", "unit_review_status"):
        require(len(plan[table]) == len(grouped) == 30
                and {r["unit_id"] for r in plan[table]} == set(grouped), "empty or missing unit")
    require(len({(r["unit_id"], r["interface"]) for r in plan["unit_interfaces"]}) ==
            len(plan["unit_interfaces"]) and all(r["unit_id"] in grouped for r in plan["unit_interfaces"]),
            "interface keys")
    surfaces = defaultdict(list)
    for i, unit in enumerate(plan["unit_registry"], 1):
        uid = unit["unit_id"]
        expected = "U1" + ("A" if i > 26 else "") + chr(65+(i-1) % 26)
        require(unit["unit_index"] == i and unit["display_identifier"] == expected, uid + " identifier")
        require(unit["engineering_status"] == "REVIEW_REQUIRED", uid + " release")
        require(set(unit["secondary_subsystem"].split()) <= sheets.keys(), uid + " secondary sheet")
        items = grouped[uid]
        require(items and len(items) == unit["physical_contact_count"] and
                sum(r["pair_polarity"] == "P" for r in items) == unit["differential_pair_count"], uid + " count")
        if uid.startswith("GND"):
            require(len(items) == 49 and all(r["signal_name"] == "GND" for r in items), uid)
        disposition = Counter(r["review_disposition"] for r in items)
        dr = decisions[uid]
        require([disposition[s] for s in STATUS] ==
                [dr["preliminary"], dr["changes"], dr["needs_review"], dr["blocked"]]
                and dr["native_release"] == "DENIED" and dr["isolated"] == unit["restricted_contact_count"]
                == sum(bool(r["restriction"]) for r in items), uid + " restrictions")
        categories = {r["interface"]: r["contacts"] for r in plan["unit_interfaces"] if r["unit_id"] == uid}
        require(categories == Counter(r["functional_group"] for r in items), uid + " interface")
        d, page = dims[uid], mappings[uid]
        w, h = d["width_mm"], d["height_mm"]
        require(w == unit["proposed_width_mm"] and h == unit["proposed_height_mm"]
                and grid(w) and grid(h) and w >= d["minimum_width_mm"] and h >= d["minimum_height_mm"],
                uid + " dimensions")
        require(set(p["candidate_pin_side"] for p in items) <= {"left", "right"}
                and unit["top_pin_count"] == unit["bottom_pin_count"] == 0, uid + " side")
        spans = []
        for side, endpoint in (("left", -5.08), ("right", w+5.08)):
            col = sorted((r for r in items if r["candidate_pin_side"] == side),
                         key=lambda p: p["candidate_pin_order"])
            require(len(col) == unit[side+"_pin_count"], uid + " side count")
            previous, last = None, 7.62
            spans.append(max((len(r["display_name"]) for r in col), default=0))
            for index, pin in enumerate(col, 1):
                x, y = pin["x_mm"], pin["y_mm"]
                gap = 5.08 if previous != pin["band"] else GRID
                require(grid(x) and grid(y) and abs(x-endpoint) < 1e-6, uid + " grid")
                require(y-last >= gap-1e-6 and y <= h-5.08 and index == pin["candidate_pin_order"],
                        uid + " overlap")
                require(len(pin["connector_position"])*1.32 + 1 <= 5.08, uid + " pin number")
                previous, last = pin["band"], y
        require(d["longest_name_chars"] == max(spans) and w >= round(1.55*sum(spans)+12.7, 2),
                uid + " name clearance")
        sheet = sheets.get(unit["primary_subsystem"])
        require(sheet and sheet["schematic_filename"] == unit["target_sheet"] == page["target_sheet"]
                and sheet["schematic_uuid"] == page["sheet_uuid"]
                and sheet["hierarchical_path"] == page["hierarchical_path"]
                and sheet["page"] == page["page"], uid + " sheet")
        max_x, max_y = (399, 245) if sheet["paper"] == "A3" else (275, 163)
        x, y = page["origin_x_mm"], page["origin_y_mm"]
        a, b = page["envelope_width_mm"], page["envelope_height_mm"]
        require(all(grid(t) for t in (x, y, a, b)) and a >= w+25.399 and b >= h+15.239
                and 20 <= x <= max_x-a and 71 <= y <= max_y-b, uid + " sheet capacity")
        for left, top, right, bottom in surfaces[page["page"]]:
            require(x >= right-.001 or x+a <= left+.001 or y >= bottom-.001 or y+b <= top+.001,
                    uid + " intersecting envelopes")
        surfaces[page["page"]].append((x, y, x+a, y+b))


def check_files(folder, plan):
    with reader(folder / "architecture.sqlite") as con:
        for table in TABLES:
            data = csv_rows(folder / (table+".csv"))
            expected = plan[table]
            require([dict(r) for r in con.execute("select * from " + table + " order by rowid")] == expected,
                    "SQLite mismatch " + table)
            require(data == [{k: "" if v is None else str(v) for k, v in row.items()} for row in expected],
                    "CSV mismatch " + table)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review", type=Path, required=True)
    parser.add_argument("--private", type=Path, required=True)
    parser.add_argument("--database", type=Path, default=DB)
    args = parser.parse_args()
    plan = json.loads((args.private/"architecture.json").read_text())
    observed = validate(plan, evidence(args.review, args.database))
    require(observed == plan["audit"], "stale audit")
    check_files(args.private, plan)
    print(json.dumps(observed, indent=2))
