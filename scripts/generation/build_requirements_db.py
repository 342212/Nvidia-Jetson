#!/usr/bin/env python3
"""Rebuild A06-P locally from tracked evidence and the native A07-P tree."""
import csv
import json
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/verification"))
import validate_kicad_structure as cad
from validate_requirements_db import validate

DB = Path("engineering/requirements/database")
NAME = "orion_requirements.sqlite"
HTML = Path("documentation/architecture/ORION_Requirements.html")
HISTORY = {
    "catalog": "documentation/nvidia/A05_SOURCE_CATALOG.csv",
    "risks": "engineering/risks/INITIAL_RISK_REGISTER.csv",
    "risk_evidence": "engineering/risks/A05_RISK_EVIDENCE.csv",
    "conflicts": "engineering/reviews/A05R2_CONFLICT_MATRIX.csv",
    "identity": "engineering/architecture/MODULE_IDENTITY_MATRIX.csv",
    "notices": "engineering/requirements/PRODUCT_CHANGE_NOTICES.csv",
    "contacts": "engineering/requirements/A05R2_PINMUX_DISCREPANCIES.csv",
    "coverage": "engineering/requirements/SOURCE_COVERAGE.csv",
    "limits": "engineering/requirements/A05R2_ELECTRICAL_LIMITS.csv",
    "guide": "engineering/requirements/A05R2_DESIGN_RULE_SOURCES.csv",
}
A04 = ("module_specifications", "interface_capabilities", "mechanical_requirements",
       "power_requirements", "document_conflicts")
TABLES = ("engineering_gaps", "gap_categories", "requirements", "requirement_sources",
          "requirement_verification", "requirement_subsystems", "requirement_dependencies",
          "requirement_conflicts", "requirement_gaps")


def hierarchy():
    directory = ROOT / "hardware/kicad"
    cad.validate(directory)
    leaves = []

    def visit(path, ancestry="", group="", name=""):
        tree = cad.read_tree(path, "kicad_sch", "20260306")
        uid = cad.value(tree, "uuid")
        ancestry = ancestry or "/" + uid
        children = cad.fields(tree, "sheet")
        if not children:
            leaves.append(("SUB-" + path.stem[:2], name, group, str(path.relative_to(ROOT)),
                           uid, ancestry, "UNIMPLEMENTED", 0, 0))
        for sheet in children:
            props = {p[1]: p[2] for p in cad.fields(sheet, "property")}
            visit(path.parent / props["Sheetfile"], ancestry + "/" + cad.value(sheet, "uuid"),
                  name, props["Sheetname"])

    visit(directory / cad.ROOT)
    return sorted(leaves)


def load(conn, table, path):
    columns = [r[1] for r in conn.execute(f'PRAGMA table_info("{table}")')]
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, None) != columns:
            raise ValueError(f"{path}: header mismatch, expected {columns}")
        items = []
        for row in reader:
            if len(row) != len(columns) or any(v and not v.strip() for v in row):
                raise ValueError(f"{path}:{reader.line_num}: malformed row")
            items.append(row)
        sql = f'INSERT INTO "{table}" VALUES ({",".join("?" for _ in columns)})'
        conn.executemany(sql, [[s or None for s in row] for row in sorted(items)])


def build(path, inputs=ROOT / DB):
    """Only create a fresh file. Validation precedes publication."""
    with path.open("xb"):
        pass
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        with conn:
            conn.executescript((inputs / "schema.sql").read_text(encoding="utf-8"))
            for table, file in HISTORY.items():
                load(conn, table, ROOT / file)
            for file in A04:
                load(conn, "a04", ROOT / "engineering/requirements" / (file + ".csv"))
            sheets = hierarchy()
            conn.executemany("INSERT INTO subsystem_registry VALUES (?,?,?,?,?,?,?,?,?)", sheets)
            for table in TABLES:
                load(conn, table, inputs / (table + ".csv"))
            conn.execute("""UPDATE subsystem_registry AS s
                SET (requirement_count, blocking_requirement_count) =
                (SELECT count(*), count(*) FILTER (WHERE engineering_status='BLOCKED')
                 FROM requirement_subsystems m JOIN requirements USING(requirement_id)
                 WHERE m.subsystem_id=s.subsystem_id)""")
            return validate(conn, sheets)
    finally:
        conn.close()


def export(conn, path, sql):
    cursor = conn.execute(sql)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow([col[0] for col in cursor.description])
        writer.writerows(cursor)


def dashboard(conn, report):
    queries = {
        "items": "inventory ORDER BY requirement_id",
        "sheets": "subsystem_registry ORDER BY subsystem_id",
        "links": "requirement_subsystems ORDER BY 1,2",
        "refs": "requirement_sources ORDER BY 1,2,9",
        "dependencies": "open_dependencies ORDER BY 1,2,3,4",
        "risks": "risks WHERE status='OPEN' ORDER BY priority,risk_id",
        "conflicts": "conflicts ORDER BY conflict_id",
        "disputes": "requirement_conflicts ORDER BY 1,2",

    }
    payload = {name: [dict(row) for row in conn.execute("SELECT * FROM " + source)]
               for name, source in queries.items()}
    payload["stats"] = report
    template = Path(__file__).with_name("requirements.html").read_text(encoding="utf-8")
    # Keep source strings inert both inside script tags and later in the DOM.
    return template.replace("__DATA__", json.dumps(payload, ensure_ascii=False,
                                                   separators=(",", ":")).replace("<", r"\u003c"))


def generate(out):
    directory = out / DB
    validation = out / "validation"
    for folder in (directory, validation, (out / HTML).parent):
        folder.mkdir(parents=True, exist_ok=True)
    path = directory / NAME
    report = build(path)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        export(conn, directory / "subsystem_registry.csv",
               "SELECT * FROM subsystem_registry ORDER BY 1")
        export(conn, validation / "A06P_subsystem_coverage.csv", """
            SELECT subsystem_id,subsystem_name,functional_group,requirement_count,
                   blocking_requirement_count, requirement_count-blocking_requirement_count AS unblocked,
                   CASE WHEN requirement_count=0 THEN 'NO_DIRECT_EVIDENCE'
                        WHEN requirement_count=blocking_requirement_count THEN 'GAP_REVIEW_ONLY'
                        ELSE 'PRELIMINARY_REVIEW' END AS scope, implementation_status
            FROM subsystem_registry ORDER BY 1""")
        export(conn, validation / "A06P_open_dependencies.csv",
               "SELECT * FROM open_dependencies ORDER BY 1,2,3,4")
        export(conn, validation / "A06P_traceability.csv",
               "SELECT * FROM traceability ORDER BY requirement_id,source_id,original_record_id,subsystem_id")
        export(conn, validation / "A06P_source_coverage.csv", """
            SELECT c.source_id,c.title,c.revision,count(s.requirement_id) AS citations,
                   count(DISTINCT s.requirement_id) AS requirements,
                   count(*) FILTER (WHERE evidence_status='SOURCE_VERIFIED') AS verified_citations
            FROM catalog c JOIN requirement_sources s USING(source_id) GROUP BY c.source_id ORDER BY 1""")
        (out / HTML).write_text(dashboard(conn, report), encoding="utf-8")
        (validation / "A06P_requirements_validation.json").write_text(
            json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    finally:
        conn.close()
    return report


if __name__ == "__main__":
    with TemporaryDirectory(dir=ROOT / DB) as tmp:
        output = Path(tmp)
        summary = generate(output)
        for artifact in sorted(output.rglob("*")):
            if artifact.is_file():
                artifact.replace(ROOT / artifact.relative_to(output))
        print(json.dumps(summary, indent=2))
