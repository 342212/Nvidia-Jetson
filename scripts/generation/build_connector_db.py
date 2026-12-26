#!/usr/bin/env python3
"""Build controlled A06-C derivatives from authorized files. No network or Office automation."""
import argparse
from collections import defaultdict
import csv
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import sys
from tempfile import TemporaryDirectory

import build_requirements_db as baseline
import connector_rules as rules
from connector_rules import GRID, LEGEND, MUX, PIN, clean, require
from validate_a05r2 import workbook

ROOT = baseline.ROOT
DATA = Path("hardware/pinmux/connector")
NAME = "orion_connector.sqlite"
VIEWER = Path("documentation/architecture/ORION_Connector.html")
REPORTS = Path("validation")
PIN_FILE = "Jetson_AGX_Orin_Series_Pin_Descriptions.nvxlsx"
INIT = ROOT / DATA / "schema.sql"


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--files", type=Path, help="External directory with DG.pdf and MUX.xlsm")
    parser.add_argument("--guide", type=Path, help="Original DG PDF (extract PIN in memory)")
    parser.add_argument("--pin", type=Path, help="Previously extracted PIN 1.5 instead of or alongside DG")
    parser.add_argument("--mux", type=Path, help="Original MUX XLSM")
    parser.add_argument("--out", type=Path, default=ROOT, help="Destination tree root")
    args = parser.parse_args()
    if args.files:
        args.guide = args.guide or args.files / "DG.pdf"
        args.mux = args.mux or args.files / "MUX.xlsm"
    if not args.mux or not (args.guide or args.pin):
        parser.error("Supply --files or --mux and --guide/--pin")
    return args


def checked(blob, catalog, key):
    require(hashlib.sha256(blob).hexdigest() == catalog[key]["sha256"], key + " SHA-256 mismatch")
    return blob


def rows(cells):
    records = defaultdict(dict)
    for address, value in cells.items():
        column, number = re.fullmatch(r"([A-Z]+)([0-9]+)", address).groups()
        records[int(number)][column] = value
    return dict(records)


def read_sources(mux, guide=None, pin=None):
    with (ROOT / baseline.HISTORY["catalog"]).open(encoding="utf-8") as stream:
        catalog = {r["source_id"]: r for r in csv.DictReader(stream)}
    raw = checked(pin.read_bytes(), catalog, "PIN") if pin else None
    power = {}
    if guide:
        import fitz
        with fitz.open(stream=checked(guide.read_bytes(), catalog, "DG"), filetype="pdf") as doc:
            raw = doc.embfile_get(PIN_FILE)
            notes = " ".join(doc[31].get_text().split())
            for rail in ("SYS_VIN_HV", "SYS_VIN_MV"):
                listed = notes.split(rail+" pin #s: ")[1].split(".")[0]
                power[rail] = listed.split(", ")
    tabs = workbook(checked(raw, catalog, "PIN"))[2]
    meta, _, data = workbook(checked(mux.read_bytes(), catalog, "MUX"))
    require(float(tabs[LEGEND]["C23"]) == 1.5 and float(data["Customer-Readme"]["C25"]) == 2.2,
            "workbook revision")
    require("unless otherwise directed" in tabs[LEGEND]["D31"] and
            "Output is from Module" in tabs[LEGEND]["C33"], "PIN legend")
    table, matrix, config = rows(tabs[PIN]), rows(tabs[GRID]), rows(data[MUX])
    require(config[8]["A"] == "Pin #" and config[6]["BK"] == "Ball Location" and
            table[1]["C"] == "Pin #", "worksheet headings")
    # All hashes are checked before parsing. Workbook() returns only non-formula literals.
    return catalog, table, matrix, config, meta["broken_names"], power


def position(text):
    match = re.fullmatch(r"([A-Z])([1-9][0-9]*)", text)
    require(match, f"invalid contact position {text!r}")
    return match[1], int(match[2])


def indexed(sheet, column, minimum):
    result = {}
    for row, item in sheet.items():
        if row < minimum or not item.get(column):
            continue
        if column == "A" and row == 1102 and item[column] == "Non-Tegra Signals":
            continue
        pos = item[column]
        position(pos)
        require(pos not in result, "duplicate contact " + pos)
        result[pos] = (row, item)
    return result


def reconcile(table, matrix, config, power):
    pins = indexed(table, "C", 2)
    mux = indexed(config, "A", 9)
    grid = {}
    for row, item in matrix.items():
        if row == 1:
            continue
        for col, label in item.items():
            if col == "A" or not label:
                continue
            pos = matrix[1][col] + item["A"]
            position(pos)
            require(pos not in grid, "duplicate matrix position")
            grid[pos] = (row, col, label)
    require(len(pins) == 699 and pins.keys() == grid.keys(), "PIN inventory differs from matrix")
    require(len(mux) == 389 and mux.keys() <= pins.keys(), "MUX contact set")
    delta = {pos: t[2] for pos, t in grid.items() if pins[pos][1]["D"] != t[2]}
    require(delta == rules.EXCEPTIONS, "unresolved matrix annotation")
    require({pos for pos, (_, m) in mux.items() if m["B"] != pins[pos][1]["D"]} == rules.LEGACY,
            "unexpected pinmux alias")
    for k in rules.LEGACY:
        require(mux[k][1]["B"] == pins[k][1]["E"], "unresolved legacy label " + k)
    for k, label in rules.CRITICAL.items():
        require(pins[k][1]["D"] == label, "critical signal " + k)
    require("H48" not in mux and mux["F51"][1]["BK"] == "H48", "package coordinate confusion")
    with (ROOT / baseline.HISTORY["contacts"]).open(encoding="utf-8") as stream:
        old = {r["contact"]: r for r in csv.DictReader(stream)}
    require(set(old) == rules.CRITICAL.keys() - {"J62", "L53"}, "A05-R2 contact audit")
    for k, r in old.items():
        require((str(pins[k][0]), pins[k][1]["D"], str(mux.get(k, ("absent",))[0])) ==
                (r["PIN_row"], r["module_label"], r["MUX_row"]), "A05-R2 mismatch " + k)
    for name, positions in power.items():
        require(sorted(positions) == sorted(k for k, (_, p) in pins.items() if p["D"] == name),
                "DG Table 5-1 supply list " + name)
    return pins, grid, mux


def pair_rows(pairs):
    for key, members in sorted(pairs.items()):
        require(set(members) == {"P", "N"}, "missing pair member " + key)
        positive, meta, options, prow = members["P"]
        negative, other, alt, nrow = members["N"]
        require(meta[:3] == other[:3] and options == alt, key + " controller/lane mismatch")
        direction, status = meta[3], "SOURCE_MATCH_ONLY"
        if key == "UPHY_REFCLK1":
            require((positive, negative, direction, other[3]) ==
                    ("ORIN-PIN-E27", "ORIN-PIN-E26", "Input", "Output"), "clock conflict changed")
            direction, status = None, "DIRECTION_HOLD"
        else:
            require(direction == other[3], key + " direction mismatch")
        pid = "PAIR-" + key
        yield (pid, positive, negative, *meta[:3], direction, "MODULE", "P/N",
               f"PIN D/J/K/L rows {prow},{nrow}", status), options


def normalize(sources):
    catalog, table, matrix, config, broken, power = sources
    pins, grid, mux = reconcile(table, matrix, config, power)
    records, pairs, groups = defaultdict(list), defaultdict(dict), set()
    for src in ("DG", "PIN", "MUX", "DS"):
        doc = catalog[src]
        records["documents"].append((src, doc["title"], doc["revision"], doc["sha256"]))
    for pos, (i, pin) in sorted(pins.items()):
        j, m = mux.get(pos, (None, {}))
        row, col, label = grid[pos]
        cid = "ORIN-PIN-" + pos
        name = "RSVD" if pos == "L53" else pin["D"]
        category, config_class = rules.classify(pin, m, name)
        reserved = category == "RESERVED"
        properties = rules.electrical(pin, m, name)
        pair = rules.pair_member(pin, m)
        if pair:
            key, side, info, options = pair
            # Describe the published option set, never a selected protocol or lane.
            if info[0] == "UPHY":
                families = {option[0] for option in options}
                category = next(iter(families)) if len(families) == 1 else "MULTIFUNCTION"
            require(side not in pairs[key], "duplicate pair member")
            pairs[key][side] = cid, info, options, i
        links = rules.requirement_links(pin, m, name, category, pair[3] if pair else [])
        records["contact_requirements"].extend((cid, key, links[key]) for key in sorted(links))

        def source(role, doc, tab, cell, number, locator):
            records["contact_sources"].append((cid, role, doc, tab, cell, number, locator))

        def issue(kind, evidence, action, status="REVIEW_REQUIRED"):
            records["contact_discrepancies"].append((cid, kind, status, evidence, action))

        source("PIN", "PIN", PIN, f"C{i}", i, f"A{i}:N{i}")
        source("MATRIX", "PIN", GRID, col+str(row), row, f"{col}1 / A{row}")
        source("LEGEND", "PIN", LEGEND, "D31" if reserved else "C33", 31 if reserved else 33,
               "Direction and reserved exceptions, POR legend rows 37–41")
        roles = [("PIN", i, pin)]
        if m:
            source("MUX", "MUX", MUX, f"A{j}", j, f"A{j}:BL{j} literals only")
            roles.append(("MUX", j, m))
        for role, number, item in roles:
            for field, value in sorted(item.items()):
                if value:
                    records["source_cells"].append((cid, role, field+str(number), value))
        if pos in rules.EXCEPTIONS:
            issue("MATRIX_NOTE", f"PIN D{i} and matrix {col}{row}", "Retain both annotations", "RECONCILED")
        if pos in rules.LEGACY:
            issue("LEGACY_ALIAS", f"PIN E{i}, MUX B{j}, DG p7", "Keep reserved pending NVIDIA confirmation")
        if pos in rules.HOLDS:
            issue("SOURCE_CONFLICT", rules.HOLDS[pos], "Confirm physical revision and vendor interpretation")
        if pos == "L55":
            issue("C021", "PIN J202 vs DG 5-1 p16", "Review release timing. Never assume active high drive.")
        if m and m.get("AS") and m["AS"] not in [m.get(c) for c in "EFGHIJ"]:
            issue("TEMPLATE_OUTSIDE_CHOICES", f"MUX AS{j} outside E:J", "Excluded from design", "QUARANTINED")
        if name in rules.POWER:
            source("RAIL", "DS", None, None, None, "pp17,48–49 §3.1 Tables 7-1 and 7-2 via A06-P")
        if name in rules.POWER or pin["H"] == "SYSTEM" or pos in ("L53", "A3", "L63", "H40", "K40"):
            source("CONTROL", "DG", None, None, None, "pp16–20 Table 5-1 and §5.1.1")
        if pos == "J62":
            source("STRAP", "DG", None, None, None, "p112 §19 grounding exception")
        if pos in ("H6", "L6", "L48", "L49", "L5", "L4"):
            locator = {"H6": "p61 Table 8-1", "L6": "p86 Table 11-1"}.get(pos, "p102 Table 15-1")
            source("ROLE", "DG", None, None, None, locator)
        if pos in rules.LEGACY or pos == "H48":
            source("RESERVED", "DG", None, None, None, "p7 matrix")
        if properties[12] and properties[12].startswith("DG"):
            source("UNUSED", "DG", None, None, None, "pp116–117 Tables 21-1 and 21-2")
        if pair:
            source("PAIR", "DG", None, None, None, {
                "UPHY":"p37 Tables 7-4 to 7-6", "REFERENCE_CLOCK":"p45 Table 7-14",
                "USB_2":"p38 §7.1", "CSI_DPHY":"pp78–81 §10",
                "DISPLAY_TX":"p65 Table 9-1", "DISPLAY_AUX":"pp65,95 Tables 9-1 and 13-2"
            }[info[0]])
        notes = {"L53": "SV is Industrial only. No commercial supply role.",
                 "J62": "Grounding exception per DG p112 and PIN J395.",
                 "L48": "DG p102 UART input. PIN K describes general pad capability.",
                 "L49": "DG p102 UART input. PIN K describes general pad capability.",
                 "E27": "Hold pair direction pending E26 reconciliation.",
                 "L55": "DG p16 open-drain release after both rails valid. C021 open."}.get(pos)
        if name in ("PEX_CLK2_P", "PEX_CLK2_N", "PEX_CLK3_P", "PEX_CLK3_N",
                    "UPHY_REFCLK3_P", "UPHY_REFCLK3_N", "UPHY_REFCLK4_P", "UPHY_REFCLK4_N"):
            notes = "Clock marked unused in DG p45 Table 7-14. Do not allocate."
        if pos in rules.LEGACY:
            notes = "C020 legacy label quarantined."
        if pos in rules.HOLDS:
            notes = rules.HOLDS[pos]
        match = "LEGACY_ONLY" if pos in rules.LEGACY else "EXACT" if m else "ABSENT"
        status = "SOURCE_CONFLICT" if pos in rules.LEGACY or pos in rules.HOLDS or pos == "L55" else "SOURCE_CHECKED"
        group = "COMMERCIAL_RESERVED" if reserved else re.sub(r"_[0-9]+$", "", pin["A"])
        if group.startswith("GPIO"):
            group = "GPIO"
        groups.add(group)
        records["contact_registry"].append((
            cid, pos, *position(pos), name, pin["D"], clean(pin.get("E")), clean(m.get("BK")),
            clean(pin["G"]), clean(m.get("F")) if not reserved else None,
            "RESERVED" if reserved else "NOT_RESERVED", "RESERVED" if reserved else "MODULE_REFERENCE",
            "SV_INPUT" if pos == "L53" else None, status, "REVIEW_REQUIRED", "NOT_APPROVED", notes))
        records["connector_matrix"].append((cid, col+str(row), row, ord(col)-64, matrix[row]["A"],
                                            matrix[1][col], label, "EXCEPTION" if label != pin["D"] else "EXACT"))
        records["contact_classification"].append((cid, group, category, config_class, match,
                                                   f"PIN A/D/H:I/K:L row {i}, commercial overrides"))
        records["contact_electrical_properties"].append((cid, *properties))
        kind, confidence, reason = rules.candidate(pos, category, properties[0], properties[6])
        records["kicad_pin_type_candidates"].append((cid, kind, "MODULE", f"PIN K{i}:L{i}", confidence,
                                                       "INDEPENDENT_REVIEW", reason))
        for col in "HI":
            if clean(pin.get(col)):
                records["contact_functions"].append((cid, "PIN", col+str(i), "PIN_"+col,
                    pin[col], None, None, "QUARANTINED" if reserved else "REFERENCE_ONLY"))
        for n, column in enumerate(("F", "G", "H", "I", "J", "AS")):
            if not clean(m.get(column)):
                continue
            disposition = "QUARANTINED" if reserved else "TEMPLATE_ONLY" if n == 5 else "REFERENCE_ONLY"
            records["contact_functions"].append((cid, "MUX", column+str(j),
                ("GPIO", "SFIO0", "SFIO1", "SFIO2", "SFIO3", "TEMPLATE")[n], m[column],
                clean(m.get("KLMNO"[n])) if n < 5 else None,
                clean(m.get("PQRS"[n-1])) if 1 <= n <= 4 else None, disposition))
    records["contact_groups"] = [(g, g.replace("_", " ")) for g in sorted(groups)]
    for row, options in pair_rows(pairs):
        records["differential_pairs"].append(row)
        records["pair_options"].extend((row[0], *o) for o in options)
    return records


def requirements(tmp):
    """Always revalidate A06-P from text. Never change its published artifacts."""
    path = tmp / baseline.NAME
    baseline.build(path)
    conn = sqlite3.connect(path)
    try:
        return conn.execute("SELECT requirement_id,title,engineering_status,acceptance_criteria "
                            "FROM commercial_baseline ORDER BY 1").fetchall()
    finally:
        conn.close()


def build(path, sources):
    from validate_connector_db import validate
    records = normalize(sources)
    with TemporaryDirectory() as tmp:
        records["requirements"] = requirements(Path(tmp))
    with path.open("xb"):
        pass
    conn = sqlite3.connect(path)
    try:
        with conn:
            conn.executescript(INIT.read_text(encoding="utf-8"))
            for (table,) in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY rowid"):
                fields = conn.execute(f"PRAGMA table_info({table})").fetchall()
                conn.executemany(f"INSERT INTO {table} VALUES ({','.join('?' for _ in fields)})",
                                 records[table])
            return validate(conn, sources)
    finally:
        conn.close()


def reports(conn, folder, report):
    def write(name, query):
        baseline.export(conn, folder / ("A06C_"+name+".csv"), query)

    write("contact_summary", """
        SELECT 'category' AS dimension,signal_category AS label,count(*) AS contacts
        FROM contacts GROUP BY signal_category
        UNION ALL SELECT 'configuration',configuration_class,count(*) FROM contacts GROUP BY configuration_class
        UNION ALL SELECT 'candidate',candidate_type,count(*) FROM contacts GROUP BY candidate_type
        UNION ALL SELECT 'power_and_ground',module_signal_name,count(*) FROM contacts
            WHERE configuration_class IN ('SUPPLY','GROUND') GROUP BY module_signal_name
        UNION ALL SELECT 'control',module_signal_name,count(*) FROM contacts
            WHERE signal_category IN ('RESET','POWER_CONTROL','THERMAL','RECOVERY') GROUP BY module_signal_name
        ORDER BY 1,2""")
    write("pair_validation", """
        SELECT 'physical' AS scope,interface_family,signal_direction,verification_status,count(*) AS pairs
        FROM differential_pairs GROUP BY 2,3,4
        UNION ALL SELECT 'option',o.interface_family,d.signal_direction,d.verification_status,count(*)
        FROM pair_options o JOIN differential_pairs d USING(pair_id) GROUP BY 2,3,4 ORDER BY 1,2,3,4""")
    write("discrepancies", """
        SELECT issue,status,CASE WHEN issue='TEMPLATE_OUTSIDE_CHOICES' THEN NULL ELSE connector_position END
            AS position, count(*) AS contacts,
            CASE WHEN issue='TEMPLATE_OUTSIDE_CHOICES' THEN 'MUX AS outside E:J' ELSE evidence END AS finding,
            action FROM contact_discrepancies JOIN contact_registry USING(contact_id)
        GROUP BY 1,2,3,5,6 ORDER BY 1,3""")
    write("requirement_coverage", """
        WITH coverage AS (SELECT contact_id,count(*) AS total,
             sum(scope!='INVENTORY') AS targeted FROM contact_requirements GROUP BY 1)
        SELECT signal_category,count(*) AS contacts,sum(total) AS links,sum(targeted>0) AS targeted_contacts,
            sum(targeted=0) AS inventory_only,sum(electrical_direction IS NULL) AS direction_blank,
            sum(nominal_voltage IS NULL) AS nominal_blank,
            sum(unused_pin_instruction IS NULL) AS unused_instruction_blank,
            sum(evidence_status='SOURCE_CONFLICT') AS holds
        FROM contacts JOIN coverage USING(contact_id) GROUP BY 1 ORDER BY 1""")
    (folder / "A06C_connector_validation.json").write_text(
        json.dumps(report, sort_keys=True, indent=2)+"\n", encoding="utf-8")


def viewer(conn, local, public):
    def fetch(sql):
        return [dict(r) for r in conn.execute(sql)]

    model = {
        "docs": fetch("SELECT source_id,document,revision FROM documents ORDER BY 1"),
        "contacts": fetch("SELECT c.*,m.matrix_cell,m.matrix_row,m.matrix_column,m.matrix_label "
                          "FROM contacts c JOIN connector_matrix m USING(contact_id) ORDER BY 1"),
        "requirements": fetch("SELECT * FROM requirements ORDER BY 1"),
        "links": fetch("SELECT * FROM contact_requirements ORDER BY 1,2"),
        "sources": fetch("SELECT * FROM contact_sources ORDER BY 1,2"),
        "issues": fetch("SELECT * FROM contact_discrepancies ORDER BY 1,2"),
        "functions": fetch("SELECT * FROM contact_functions ORDER BY 1,2,3"),
        "pairs": fetch("SELECT * FROM differential_pairs ORDER BY 1"),
        "options": fetch("SELECT * FROM pair_options ORDER BY 1,2,3"),
    }
    data = json.dumps(model, separators=(",", ":"), ensure_ascii=False).replace("<", r"\u003c")
    digest = hashlib.sha256(data.encode()).hexdigest()
    template = Path(__file__).with_name("connector.html").read_text(encoding="utf-8")
    template = template.replace("__DIGEST__", digest)
    public.write_text(template.replace("__LOCAL__", ""), encoding="utf-8")
    (local / "connector.json").write_text(data, encoding="utf-8")
    (local / "ORION_Connector.local.html").write_text(template.replace("__LOCAL__", data),
                                                      encoding="utf-8")


def generate(root, sources):
    local = root / DATA
    for folder in (local, root / REPORTS, (root / VIEWER).parent):
        folder.mkdir(parents=True, exist_ok=True)
    path = local / NAME
    report = build(path, sources)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        for (name,) in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
            columns = conn.execute(f"PRAGMA table_info({name})")
            keys = sorted((r["pk"], r["name"]) for r in columns if r["pk"])
            order = ",".join(key for _, key in keys)
            baseline.export(conn, local / (name+".csv"), f"SELECT * FROM {name} ORDER BY {order}")
        baseline.export(conn, local / "contacts.csv", "SELECT * FROM contacts ORDER BY 1")
        reports(conn, root / REPORTS, report)
        viewer(conn, local, root / VIEWER)
    finally:
        conn.close()
    return report


if __name__ == "__main__":
    args = arguments()
    sources = read_sources(args.mux, args.guide, args.pin)
    directory = args.out / DATA
    directory.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=directory) as tmp:
        temp = Path(tmp)
        report = generate(temp, sources)
        for item in sorted(temp.rglob("*")):
            if item.is_file():
                target = args.out / item.relative_to(temp)
                target.parent.mkdir(exist_ok=True, parents=True)
                item.replace(target)
        print(json.dumps(report, sort_keys=True, indent=2))
