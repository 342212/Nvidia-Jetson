"""C02-A planning only. This tool never writes native KiCad files."""
import argparse
import csv
import hashlib
import json
import math
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "verification"))
from validate_symbol_architecture import (ARCH, BASE, DB, ROOT, STATUS, TABLES, VAL,
                                          evidence, validate, require)

# Stable planning codes. Order is the proposed numeric unit index.
UNITS = [
    ("MAIN", "Main power", "Separate HV and MV input banks", 2, "08"),
    *[(f"GND{i}", f"Ground {i}", "Individual returns in matrix order", 2, "01") for i in range(1, 6)],
    ("STANDBY", "Standby & RTC", "Backup, button and sleep handshake", 3, "36 11"),
    ("SEQUENCE", "Sequencing", "Enable, fault and shutdown interlocks", 11, "03 12"),
    ("RESET", "Reset & boot", "Reset, watchdog and recovery", 4, "05 24"),
    ("SPECIAL", "ID & exceptions", "Identification, presence and mandatory strap", 1, "05 39"),
    ("RESERVED", "Reserved", "Commercial exclusions and historical aliases", 1, "05"),
    *[(f"UPHY{i}", f"UPHY block {i}", "Physical receive and transmit lanes", 1, targets)
      for i, targets in enumerate(("14 19", "14", "14 17"))],
    ("CLOCK", "Reference clocks", "Clock pairs, unused clocks and direction hold", 13, "01 14 17"),
    ("PCIE", "PCIe controls", "Requests, resets and shared wake", 14, "13 01"),
    ("CAM0", "CSI 0-3", "D-PHY resources with C-PHY alternatives", 26, "27"),
    ("CAM1", "CSI 4-7", "D-PHY resources with C-PHY alternatives", 26, "27"),
    ("DISPLAY", "Display", "Shared transmitter, AUX, HPD and CEC", 25, "32"),
    ("USB", "USB 2.0", "Dedicated pairs and optional power controls", 19, "21 24"),
    ("ETH", "Ethernet", "RGMII and management, no serial lanes", 17, "01 18"),
    ("UART", "Serial ports", "User ports with boot-strap review", 30, "05 29"),
    ("SPI", "SPI", "Bus controls and direction-dependent data", 31, "33"),
    ("I2C", "I2C", "Dedicated and repurposed AUX buses", 32, "25 12"),
    ("CAN", "CAN", "Two controller interfaces", 28, "33"),
    ("GPIO", "GPIO & clocks", "GPIO, programmable clocks, PWM and auxiliary pads", 33, "34 35 40"),
    ("AUDIO", "Audio", "I2S and related GPIO alternatives", 34, "33"),
    ("STORAGE", "Storage", "Dedicated SD command, clock and data", 35, "33"),
    ("DEBUG", "Debug", "JTAG, selectors and debug UART", 37, "30 41"),
    ("THERMAL", "Fan & alerts", "Fan control and monitoring alerts", 38, "39 11"),
]
PITCH = 2.54


def mm(ticks):
    return round(ticks * PITCH, 2)


def numeric(name):
    return re.sub(r"\d+", lambda x: x[0].zfill(3), name)


def regional(k):
    return (k[0], int(k[1:]))


def address(i):
    result = ""
    while i:
        i, n = divmod(i-1, 26)
        result = chr(65+n) + result
    return "U1" + result


def owner(k, x):
    name, cat, pair = x["name"], x["category"], x["pair"]
    if pair:
        if pair["family"] == "UPHY":
            return pair["controller"]
        if pair["family"] == "CSI_DPHY":
            return "CAM" + str(int(pair["controller"][-1]) // 4)
        return {"DISPLAY_TX": "DISPLAY", "DISPLAY_AUX": "DISPLAY", "USB_2": "USB",
                "REFERENCE_CLOCK": "CLOCK"}[pair["family"]]
    if k == "J62" or cat in ("PRESENCE", "MODULE_ID"):
        return "SPECIAL"
    if k in ("L11", "J60", "L61", "D37"):
        return "STANDBY"
    if name in ("GPIO22", "GPIO23"):
        return "USB"
    if name == "FAN_PWM":
        return "THERMAL"
    return {"POWER_INPUT": "MAIN", "POWER_CONTROL": "SEQUENCE", "RECOVERY": "RESET",
            "I2S": "AUDIO", "SDMMC": "STORAGE", "JTAG": "DEBUG", "ETHERNET": "ETH",
            "PWM": "GPIO", "REFERENCE_CLOCK": "GPIO"}.get(cat, cat)


def controls(k, x):
    """Separate architecture restrictions from unchanged electrical recommendations."""
    kind = {"D37": "RTC_LIMIT_HOLD", "L53": "COMMERCIAL_OPEN", "J62": "MANDATORY_0R_GROUND",
            "E26": "DIRECTION_HOLD", "E27": "DIRECTION_HOLD", "J60": "DIRECTION_HOLD",
            "L52": "DRIVE_HOLD", "L55": "DRIVE_HOLD", "A61": "DRIVE_HOLD"}.get(k)
    c, name, pair = x["category"], x["name"], x["pair"]
    codes = {19, 20}
    for n, locs in enumerate(("E26 E27", "A61", "D37", "J60", "L52", "L55", "J62", "L53"), 1):
        if k in locs.split():
            codes.add(n)
    if c == "RESERVED" and k != "J62":
        codes.add(18)
        if x["alias"] == "LEGACY_ONLY":
            codes.add(9)
            kind = "LEGACY_OPEN"
        kind = kind or "RESERVED_OPEN"
    if c == "PRESENCE":
        kind = "PRESENCE_LOOP"
        codes.add(18)
    if c == "MODULE_ID":
        kind = "INTERNAL_OPEN_ID" if k == "K40" else "INTERNAL_GROUND_ID"
    if pair and any(o[1] == "UNUSED" for o in pair["options"]):
        kind = "UNUSED_CLOCK"
    if x["outside"]:
        codes.update((10, 22))
        kind = "TEMPLATE_QUARANTINE"
    if "MUX" in x["sources"]:
        codes.add(11)
    if k in ("H51", "K49"):
        codes.add(12)
    if k == "L55":
        codes.add(13)
    if c in ("SPI", "DEBUG") or k in ("K50", "K62"):
        codes.add(14)
    if c == "I2C" or k in ("A8", "L11", "L52", "G53", "G54"):
        codes.add(15)
    if x["conditional"]:
        codes.add(16)
    if c in ("RESET", "POWER_CONTROL", "THERMAL"):
        codes.add(17)
    if c == "SPI" and name.endswith(("MOSI", "MISO")):
        codes.add(21)
    if not kind and x["decision"]["status"] != STATUS[0]:
        kind = "STRAP_REVIEW" if x["strap"] else "MODE_REVIEW" if x["gpio"] else "INTERFACE_REVIEW"
    return kind or "", " ".join(f"A06V-{n:03}" for n in sorted(codes))


def make_pins(rows, banks=5):
    grounds = sorted((k for k, x in rows.items() if x["name"] == "GND"), key=regional)
    result = []
    for k, x in rows.items():
        d, pair = x["decision"], x["pair"] or {}
        uid = ("GND" + str(1 + grounds.index(k)*banks//len(grounds))
               if x["name"] == "GND" else owner(k, x))
        restriction, ids = controls(k, x)
        result.append(dict(contact_id=x["position"][0], connector_position=k, unit_id=uid,
                           functional_group=x["category"], signal_name=x["name"], display_name=x["name"],
                           candidate_pin_type=x["candidate"], pair_id=pair.get("key"),
                           pair_polarity=pair.get("side"), alternate_function_reference=json.dumps(x["functions"]),
                           source_reference=json.dumps(x["sources"], sort_keys=True),
                           review_disposition=d["status"], related_finding_ids=ids, connection_permission="DENIED",
                           notes=x["strap"] or x["unused"] or "No selected mode", visible=1,
                           restriction=restriction, review_proposal=d["proposal"], review_reason=d["reason"]))
    return result


def pair_table(pins, rows):
    answer = []
    for r in pins:
        if r["pair_polarity"] != "P":
            continue
        x = rows[r["connector_position"]]["pair"]
        mate = next(q for q in pins if q["pair_id"] == r["pair_id"] and q["pair_polarity"] == "N")
        answer.append(dict(pair_id=r["pair_id"], unit_id=r["unit_id"], family=x["family"],
                           positive=r["contact_id"], negative=mate["contact_id"], controller=x["controller"],
                           lane=x["lane"], direction_status=x["direction"] or "DIRECTION_HOLD",
                           alternatives=json.dumps(x["options"]),
                           source_reference=r["contact_id"] + " / " + mate["contact_id"] + " sources"))
    return sorted(answer, key=lambda p: p["pair_id"])


def atoms(pins):
    groups = defaultdict(list)
    for r in pins:
        groups[r["pair_id"] or r["contact_id"]].append(r)
    return [sorted(g, key=lambda r: r["pair_polarity"] == "N") for g in groups.values()]


def band(r, pair):
    u, n, k = r["unit_id"], r["signal_name"], r["restriction"]
    if u == "MAIN":
        return n
    if u.startswith("GND"):
        return "Return"
    if u == "RESERVED":
        return k
    if pair:
        if pair["family"] == "UPHY":
            return "Lanes " + ("0-3" if int(pair["lane"]) < 4 else "4-7")
        if pair["family"] == "REFERENCE_CLOCK":
            return k or ("PEX" if n.startswith("PEX") else "UPHY")
        return pair["controller"]
    if u in ("SPECIAL", "STANDBY", "SEQUENCE"):
        return k or r["functional_group"]
    if u in ("SPI", "UART", "I2C", "AUDIO", "CAN", "PCIE", "GPIO"):
        return n.split("_")[0] if not n.startswith(("GPIO", "PEX")) else n[:4]
    return r["functional_group"]


def layout(uid, pins, rows):
    """Keep atomic pairs together. Balance whole bus groups where direction is not fixed."""
    sides = {"left": [], "right": []}
    pools = defaultdict(list)
    for group in atoms(pins):
        r = group[0]
        pair = rows[r["connector_position"]]["pair"]
        label = band(r, pair)
        for p in group:
            p["band"] = label
        prefer = {"input": "left", "output": "right", "open_collector": "right"}.get(r["candidate_pin_type"])
        if r["restriction"] in ("DRIVE_HOLD", "DIRECTION_HOLD"):
            prefer = None
        order = (int(pair["lane"]) if pair and pair["lane"] is not None else -1,
                 numeric(r["signal_name"]), regional(r["connector_position"]))
        pools[label, prefer].append((order, group))
    for key in sorted(pools, key=lambda v: (not v[1], numeric(v[0]), str(v[1]))):
        label, side = key
        batch = [a for _, g in sorted(pools[key]) for a in g]
        if side:
            sides[side].extend(batch)
        elif len(batch) > 8:
            mid = (len(batch)+1)//2
            if batch[mid]["pair_polarity"] == "N":
                mid += 1
            first, last = sorted(sides, key=lambda v: len(sides[v]))
            sides[first].extend(batch[:mid])
            sides[last].extend(batch[mid:])
        else:
            sides[min(sides, key=lambda v: len(sides[v]))].extend(batch)
    spans = {}
    heights = []
    for side, contacts in sides.items():
        y, previous, run = 5, None, 0
        for i, r in enumerate(contacts, 1):
            if previous and (previous != r["band"] or (run >= 8 and r["pair_polarity"] != "N")):
                y += 1
                run = 0
            r.update(candidate_pin_side=side, candidate_pin_order=i, y_mm=mm(y))
            y, previous, run = y+1, r["band"], run+1
        heights.append(y+2)
        spans[side] = max((len(p["display_name"]) for p in contacts), default=0)
    minimum = round(1.55*sum(spans.values())+12.7, 2)
    width, height = mm(max(14, math.ceil(minimum/PITCH))), mm(max(10, *heights))
    for r in pins:
        r["x_mm"] = -5.08 if r["candidate_pin_side"] == "left" else round(width+5.08, 2)
    largest = max(spans.values())
    return dict(unit_id=uid, longest_name_chars=largest, estimated_max_label_mm=round(1.55*largest, 2),
                left_min_mm=round(1.55*spans["left"], 2), right_min_mm=round(1.55*spans["right"], 2),
                minimum_width_mm=minimum, minimum_height_mm=mm(max(heights)), width_mm=width, height_mm=height)


def partition(pins, variant):
    """Group pair atoms, including shared resources exactly once, for the alternatives."""
    output = defaultdict(list)
    for group in sorted(atoms(pins), key=lambda g: regional(g[0]["connector_position"])):
        r = group[0]
        target = r["unit_id"]
        if variant == "A":
            if target.startswith("UPHY"):
                target = {"PCIE": "PCIE_DATA", "MULTIFUNCTION": "SHARED",
                          "USB_SUPERSPEED": "USB"}[r["functional_group"]]
            if target.startswith("CAM"):
                target = "CAMERA"
        if variant == "B" and not target.startswith("GND"):
            target = "REGION_" + r["connector_position"][0]
        output[target].extend(dict(p) for p in group)
    return output


def compare_options(pins, rows):
    results = {}
    for variant in "ABC":
        groups = partition(pins, variant)
        locations = defaultdict(set)
        primary = {row[0]: row[3] for row in UNITS}
        transfers = mixed = 0
        sizes = []
        for unit, items in groups.items():
            sizes.append(layout(unit, items, rows))
            owners = Counter(r["unit_id"] for r in items)
            targets = Counter(primary[r["unit_id"]] for r in items)
            transfers += len(items) - max(targets.values())
            for owner_id in owners:
                if owner_id.startswith("UPHY"):
                    locations[owner_id].add(unit)
            kinds = {r["functional_group"] for r in items}
            if "RESERVED" in kinds and len(kinds) > 1 and unit != "SPECIAL":
                mixed += 1
        results[variant] = dict(units=len(groups), contacts=sum(map(len, groups.values())),
                                max_contacts=max(map(len, groups.values())),
                                max_width=max(d["width_mm"] for d in sizes),
                                max_height=max(d["height_mm"] for d in sizes),
                                minority_contacts=transfers,
                                split_block_excess=sum(len(s)-1 for s in locations.values()),
                                mixed_exclusions=mixed,
                                pairs=sum(bool(r["pair_polarity"] == "P") for a in groups.values() for r in a))
    return results


def build(authority):
    rows, findings, sheets = authority
    pins = make_pins(rows)
    groups = defaultdict(list)
    for r in pins:
        groups[r["unit_id"]].append(r)
    require(set(groups) == {u[0] for u in UNITS}, "unregistered functional group")
    plan = {t: [] for t in TABLES}
    plan.update(baseline=BASE, reference="U1", library="ORION-X64:Jetson_AGX_Orin_64GB",
                native_release=False, findings=findings, comparison=compare_options(pins, rows))
    shelves = defaultdict(lambda: [0, 0, 0])
    for i, (uid, name, description, sub, others) in enumerate(UNITS, 1):
        items = groups[uid]
        dims = layout(uid, items, rows)
        plan["unit_dimensions"].append(dims)
        w, h = dims["width_mm"], dims["height_mm"]
        sid = f"SUB-{sub:02}"
        sheet = sheets[sid]
        target = sheet["schematic_filename"]
        cnt = Counter(p["review_disposition"] for p in items)
        held = sum(bool(p["restriction"]) for p in items)
        sides = Counter(p["candidate_pin_side"] for p in items)
        plan["unit_registry"].append(dict(unit_id=uid, unit_index=i, display_identifier=address(i),
            functional_name=name, functional_description=description, primary_subsystem=sid,
            secondary_subsystem=" ".join("SUB-"+s for s in others.split()), physical_contact_count=len(items),
            differential_pair_count=sum(r["pair_polarity"] == "P" for r in items),
            restricted_contact_count=held, left_pin_count=sides["left"], right_pin_count=sides["right"],
            top_pin_count=0, bottom_pin_count=0, proposed_width_mm=w, proposed_height_mm=h,
            target_sheet=target, engineering_status="REVIEW_REQUIRED"))
        plan["unit_review_status"].append(dict(unit_id=uid, preliminary=cnt[STATUS[0]], changes=cnt[STATUS[1]],
            needs_review=cnt[STATUS[2]], blocked=cnt[STATUS[3]], isolated=held, native_release="DENIED"))
        for category, number in sorted(Counter(r["functional_group"] for r in items).items()):
            plan["unit_interfaces"].append(dict(unit_id=uid, interface=category, contacts=number,
                context="Resource only" if uid.startswith("UPHY") else "Review only"))
        # Top-left of a reserved schematic envelope, with independent pin and wiring clearance.
        shelf = shelves[sid]
        ew, eh = round(w+25.4, 2), round(h+15.24, 2)
        if shelf[0]+ew > (378.46 if sheet["paper"] == "A3" else 254):
            shelf[:] = [0, shelf[1]+shelf[2], 0]
        plan["unit_sheet_mapping"].append(dict(unit_id=uid, target_sheet=target, page=sheet["page"],
            sheet_uuid=sheet["schematic_uuid"], hierarchical_path=sheet["hierarchical_path"],
            origin_x_mm=round(20.32+shelf[0], 2), origin_y_mm=round(71.12+shelf[1], 2),
            envelope_width_mm=ew, envelope_height_mm=eh))
        shelf[:] = [shelf[0]+ew, shelf[1], max(shelf[2], eh)]
        for p in sorted(items, key=lambda r: (r["candidate_pin_side"], r["candidate_pin_order"])):
            plan["contact_ownership"].append(p)
            if p["restriction"]:
                plan["unit_exceptions"].append(dict(contact_id=p["contact_id"], unit_id=uid,
                    restriction=p["restriction"], disposition=p["review_disposition"],
                    finding_ids=p["related_finding_ids"], permission="DENIED"))
    plan["unit_pair_mapping"] = pair_table(pins, rows)
    return plan


def output_csv(path, data, keys=None):
    with path.open("w", newline="", encoding="utf8") as stream:
        out = csv.DictWriter(stream, keys or list(data[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(data)


def dump(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True)+"\n", encoding="utf8")


def export(plan, authority, private, publish=False):
    require(not private.resolve().is_relative_to(ROOT), "Place private results outside the repository")
    private.mkdir(mode=0o700, parents=True, exist_ok=True)
    audit = validate(plan, authority)
    plan["audit"] = audit
    stage = private / "public"
    stage.mkdir(exist_ok=True)
    con = sqlite3.connect(":memory:")
    con.executescript((ARCH/"schema.sql").read_text())
    for table in TABLES:
        records = plan[table]
        fields = [r[1] for r in con.execute(f"pragma table_info({table})")]
        con.executemany(f"insert into {table} values ({','.join(':'+k for k in fields)})", records)
        output_csv(private / (table+".csv"), records, fields)
        public = [] if table in ("contact_ownership", "unit_pair_mapping", "unit_exceptions") else records
        output_csv(stage / (table+".csv"), public, fields)
    require(not con.execute("pragma foreign_key_check").fetchall(), "relationships")
    con.commit()
    with sqlite3.connect(private / "architecture.sqlite") as db:
        con.backup(db)
    con.close()
    dump(private / "architecture.json", plan)
    digest = hashlib.sha256((private / "architecture.json").read_bytes()).hexdigest()
    disposition = Counter(r["review_disposition"] for r in plan["contact_ownership"])
    holds = Counter(r["restriction"] for r in plan["unit_exceptions"])
    public = {k: plan[k] for k in ("baseline", "reference", "library", "native_release",
                                  "audit", "comparison", "unit_registry", "unit_dimensions",
                                  "unit_review_status", "unit_sheet_mapping", "findings")}
    public.update(digest=digest, dispositions=disposition, restrictions=holds)
    report = stage / "validation"
    report.mkdir(exist_ok=True)
    dump(report / "C02A_architecture.json", {k: v for k, v in public.items()
         if not k.startswith("unit_") and k != "findings"} | {
             "pairs_by_unit": {u["unit_id"]: u["differential_pair_count"] for u in plan["unit_registry"]
                               if u["differential_pair_count"]}, "status": "VERIFIED_PLANNING_ONLY"})
    output_csv(report/"C02A_unit_summary.csv", plan["unit_registry"])
    output_csv(report/"C02A_contact_conservation.csv", [audit])
    output_csv(report/"C02A_restriction_summary.csv", [
        dict(axis=axis, classification=k, contacts=v) for axis, dist in
        (("disposition", disposition), ("isolation", holds)) for k, v in sorted(dist.items())])
    from symbol_report import render
    visual = render(plan, public, private, stage)
    dump(report / "C02A_visual_validation.json", visual)
    if publish:
        import shutil
        for table in TABLES:
            shutil.copyfile(stage / (table+".csv"), ARCH / (table+".csv"))
        for file in report.glob("C02A_*"):
            shutil.copyfile(file, VAL/file.name)
        for ext in ("pdf", "html"):
            filename = "ORION_Symbol_Architecture."+ext
            shutil.copyfile(stage / filename, ROOT/"documentation/architecture"/filename)
    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review", type=Path, required=True)
    parser.add_argument("--private", type=Path, required=True)
    parser.add_argument("--database", type=Path, default=DB)
    parser.add_argument("--publish", action="store_true", help="Refresh safe repository summaries only")
    args = parser.parse_args()
    inputs = evidence(args.review, args.database)
    export(build(inputs), inputs, args.private, args.publish)
