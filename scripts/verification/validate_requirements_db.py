#!/usr/bin/env python3
"""A06-P integrity checks. No vendor files, network access or third-party modules."""
from collections import defaultdict
from decimal import Decimal
from graphlib import TopologicalSorter
import json
from pathlib import Path
import re
import sqlite3
import sys
from tempfile import TemporaryDirectory

TARGET = "JAO commercial 64GB"
DOMAINS = set("SYS PWR SEQ MOD CON PCIE USB ETH CAM DSP CAN GPIO I2C SPI UART AUD CLK THM MEC PCB TEST".split())
UNITS = set("V A uA mV ms us ns MHz °C W %RH years V/ns GB GB/s pins pF VC/link ports kΩ mm".split())
NUMBER = re.compile(r"-?\d+(?:\.\d+)?")
EVIDENCE = ["SOURCE_VERIFIED", "SOURCE_PARTIAL", "SOURCE_CONFLICT", "SOURCE_MISSING"]


def check(condition, message):
    if not condition:
        raise ValueError(message)


def values(row):
    return tuple(row[k] for k in ("minimum_value", "typical_value", "maximum_value"))


def numeric(row, electrical):
    key = row["requirement_id"]
    bounds = [s for s in values(row) if s is not None]
    if not bounds:
        check(row["value_class"] == "UNKNOWN" and not row["unit"] and not row["tolerance"],
              f"{key}: classification without value")
        return
    check(row["unit"] in UNITS, f"{key}: invalid unit")
    check(row["parameter"] and row["value_class"] != "UNKNOWN", f"{key}: unclassified value")
    if row["tolerance"]:
        check(re.fullmatch(r"±\d+(?:\.\d+)?", row["tolerance"]), f"{key}: tolerance")
    # Only compare scalar bounds in this one condition. Non-scalars must match EL verbatim.
    scalars = [Decimal(v) for v in bounds if NUMBER.fullmatch(v)]
    check(electrical or len(scalars) == len(bounds), f"{key}: unsupported expression")
    check(sorted(scalars) == scalars, f"{key}: invalid range")
    if row["value_class"] == "ABSOLUTE_MAXIMUM":
        check(electrical and not row["typical_value"] and
              row["requirement_type"] in ("MANDATORY", "REFERENCE_ONLY") and
              "stress" in (row["notes"] or "").lower(), f"{key}: stress rating misuse")
    if row["value_class"] == "MEASURED":
        check(row["verification_method"] == "CAD comparison" and
              row["applicable_variant"] == "SKU0 model only", f"{key}: unsupported measurement")
    if row["value_class"] in ("NOMINAL", "MEASURED"):
        check(row["typical_value"] is not None, f"{key}: missing center value")


def electrical_record(r, ref, el):
    key = el["limit_id"]
    expected = {"ABSOLUTE": "ABSOLUTE_MAXIMUM", "RECOMMENDED": "RECOMMENDED_OPERATING",
                "DOMAIN": "NOMINAL", "HANDLING": "TYPICAL", "OPERATING": "RECOMMENDED_OPERATING"
                if key == "EL025" else "INTERFACE_LIMIT"}.get(el["class"], "INTERFACE_LIMIT")
    if el["verification_status"] == "FIGURE_REVIEW":
        check(r["requirement_type"] == "REFERENCE_ONLY" and r["engineering_status"] == "BLOCKED",
              f"{key}: unreviewed timing")
    check(r["value_class"] == expected, f"{key}: wrong limit class")
    check(values(r) == tuple(el[k] for k in ("minimum", "typical", "maximum")) and
          r["unit"] == el["unit"] and r["operating_condition"] == el["test_conditions"] and
          r["applicable_variant"] == el["applicable_variant"], f"{key}: changed limit or context")
    status = "SOURCE_VERIFIED" if el["verification_status"] == "SOURCE_CHECKED" else "SOURCE_PARTIAL"
    check(ref["printed_page"] == el["printed_page"] and ref["revision"] == el["document_revision"]
          and ref["source_id"] == el["source_id"] and ref["evidence_status"] == status
          and el["table_number"] in (ref["table"], ref["figure"], ref["section"]),
          f"{key}: altered source reference")


def validate(conn, hierarchy):
    conn.row_factory = sqlite3.Row
    query = conn.execute

    def count(sql):
        return query("SELECT count(*) FROM " + sql).fetchone()[0]

    def index(table, key):
        return {r[key]: r for r in query("SELECT * FROM " + table)}

    def distribution(table, field):
        return dict(query(f"SELECT {field},count(*) FROM {table} GROUP BY {field} ORDER BY {field}"))

    check(query("PRAGMA integrity_check").fetchone()[0] == "ok", "SQLite integrity")
    check(not query("PRAGMA foreign_key_check").fetchall(), "foreign key violation")
    check(count("requirements") == count("inventory") > 0, "missing verification")
    check(count("requirements") == count("(SELECT DISTINCT requirement_id FROM requirements)"),
          "duplicate requirement")
    check(not count("engineering_gaps g LEFT JOIN gap_categories c USING(gap_id) "
                    "LEFT JOIN coverage v ON g.coverage_id=v.requirement_id "
                    "WHERE c.gap_id IS NULL OR v.requirement_id IS NULL"), "unclassified gap")
    check(not count("conflicts LEFT JOIN requirement_conflicts USING(conflict_id) "
                    "WHERE requirement_id IS NULL"), "unlinked historical conflict")
    check(not count("subsystem_registry s WHERE requirement_count != "
                    "(SELECT count(*) FROM requirement_subsystems m WHERE m.subsystem_id=s.subsystem_id) "
                    "OR blocking_requirement_count != (SELECT count(*) FROM requirement_subsystems m "
                    "JOIN requirements USING(requirement_id) WHERE m.subsystem_id=s.subsystem_id "
                    "AND engineering_status='BLOCKED')"), "stale subsystem counts")
    registry = query("SELECT * FROM subsystem_registry ORDER BY subsystem_id")
    check([tuple(r)[:-2] for r in registry] == [r[:-2] for r in hierarchy],
          "registry differs from the native hierarchy")
    graph = defaultdict(set)
    for a, b, _ in query("SELECT * FROM requirement_dependencies"):
        graph[a].add(b)
    TopologicalSorter(graph).prepare()  # raises CycleError on a prerequisite cycle

    catalog = index("catalog", "source_id")
    limits = index("limits", "limit_id")
    guide = index("guide", "rule_id")
    old = index("a04", "requirement_id")
    coverage = set(map(tuple, query("SELECT requirement_id,source_id FROM coverage")))
    reqs = index("inventory", "requirement_id")
    linked = defaultdict(list)
    imported = defaultdict(list)
    topics = set()
    for ref in query("SELECT * FROM requirement_sources"):
        key, source, record = ref["requirement_id"], ref["source_id"], ref["original_record_id"]
        linked[key].append(ref)
        doc = catalog[source]
        identifier = ("Orin_Jetson_Series_Pinmux_Config_Template.xlsm" if source == "MUX"
                      else doc["document_number"])
        check(ref["revision"] == doc["revision"] and ref["document_identifier"] == identifier,
              f"{key}: catalog mismatch")
        if record in limits:
            electrical_record(reqs[key], ref, limits[record])
            imported[record].append(reqs[key]["parameter"])
        elif record in guide:
            check(source == "DG" and ref["section"] == guide[record]["section"],
                  f"{key}: guide provenance")
            topics.add(record)
        elif record in old:
            original = old[record]
            check(original["document"] == identifier and original["revision"] == ref["revision"]
                  and original["printed_page"] == ref["printed_page"], f"{key}: A04 citation")
        else:
            check((record, source) in coverage, f"{key}: unknown original record {record}")
    check({key for key, row in limits.items() if row["applicable_variant"] == "JAOi only"}
          == {"EL003", "EL007", "EL014", "EL035"}, "Industrial SV scope changed")
    for key, el in limits.items():
        parts = {"EL044": ["UART4_CTS", "UART4_RX"], "EL045": ["CAN0_DIN", "CAN0_DOUT"]}
        check(sorted(imported[key]) == parts.get(key, [el["parameter"]]), f"{key}: incomplete import")
    check(topics == set(guide), "unprocessed guide topics")

    check(count("contacts WHERE status='REVIEW_REQUIRED'") == 6, "legacy pad count")
    for contact in query("SELECT * FROM contacts"):
        pin = "Jetson_AGX_Orin_DG row " + contact["PIN_row"]
        ids = [key for key in linked if any(ref["section"] == pin for ref in linked[key])]
        check(ids, f"{pin}: missing contact citation")
        if contact["status"] == "REVIEW_REQUIRED":
            mux = "Jetson_AGX_Orin row " + contact["MUX_row"]
            check(any(reqs[key]["blocking_reason"] == "MUX" and any(
                      ref["source_id"] == "MUX" and ref["section"] == mux and
                      ref["evidence_status"] == "SOURCE_CONFLICT" for ref in linked[key])
                      for key in ids), f"{pin}: unguarded legacy label")

    for key, r in reqs.items():
        for field in ("applicability_condition", "requirement_statement", "verification_method",
                      "acceptance_criteria"):
            check((r[field] or "").strip(), f"{key}: missing {field}")
        check(r["category"] in DOMAINS and re.fullmatch(r"REQ-"+r["category"]+r"-[0-9]{4}", key),
              f"{key}: invalid identifier")
        check(r["engineering_status"] in ("PRELIMINARY", "REVIEW_REQUIRED", "BLOCKED"),
              f"{key}: unauthorized state")
        check(linked[key], f"{key}: missing source")
        status = max((ref["evidence_status"] for ref in linked[key]), key=EVIDENCE.index)
        check(status == r["source_status"], f"{key}: contradictory evidence state")
        sheets = {x[0] for x in query("SELECT subsystem_id FROM requirement_subsystems "
                                      "WHERE requirement_id=?", (key,))}
        check((not sheets and r["subsystem_id"] is None) or r["subsystem_id"] in sheets,
              f"{key}: missing primary schematic")
        gaps = {x[0] for x in query("SELECT gap_id FROM requirement_gaps WHERE requirement_id=?", (key,))}
        check(gaps == set((r["blocking_reason"] or "").split()) and
              bool(gaps) == (r["engineering_status"] == "BLOCKED"), f"{key}: blocker mismatch")
        if status in ("SOURCE_CONFLICT", "SOURCE_MISSING"):
            check(r["engineering_status"] != "PRELIMINARY", f"{key}: unresolved evidence")
        if status == "SOURCE_CONFLICT":
            check(query("SELECT 1 FROM requirement_conflicts JOIN conflicts USING(conflict_id) "
                        "WHERE requirement_id=? AND resolution_status<>'RESOLVED'", (key,)).fetchone(),
                  f"{key}: missing conflict record")
        if r["applicable_variant"] != TARGET:
            check(not sheets and r["requirement_type"] == "REFERENCE_ONLY",
                  f"{key}: non-commercial mapping")
        else:
            check("SYS_VIN_SV" not in (r["parameter"] or "") + r["requirement_statement"] and
                  all(reqs[d]["applicable_variant"] == TARGET for d in graph[key]),
                  f"{key}: variant leakage")
        numeric(r, any(s["original_record_id"] in limits for s in linked[key]))

    return {
        "result": "PASS", "integrity_check": "ok", "foreign_key_errors": 0,
        "traceability_rows": count("traceability"),
        "requirements": len(reqs), "commercial": count("commercial_baseline"),
        "variants": distribution("requirements", "applicable_variant"),
        "types": distribution("requirements", "requirement_type"),
        "domains": distribution("requirements", "category"),
        "engineering": distribution("requirements", "engineering_status"),
        "evidence": distribution("requirements", "source_status"),
        "commercial_types": distribution("commercial_baseline", "requirement_type"),
        "commercial_engineering": distribution("commercial_baseline", "engineering_status"),
        "references": distribution("requirement_sources", "evidence_status"),
        "source_coverage": distribution("coverage WHERE coverage_status!='SUPPORT_ONLY'", "coverage_status"),
        "limits": len(imported), "atomic_limit_rows": sum(map(len, imported.values())),
        "guide_topics": len(topics), "gaps": count("engineering_gaps"),
        "conflicts": distribution("conflicts", "resolution_status"),
        "open_risks": count("risks WHERE status='OPEN'"),
        "open_critical_risks": count("risks WHERE priority='P0' AND status='OPEN'"),
        "dependency_edges": count("requirement_dependencies"), "cycles": 0,
        "sheets": count("subsystem_registry"),
        "mapped": count("subsystem_registry WHERE requirement_count>0"),
        "associations": count("requirement_subsystems"),
        "unmapped_commercial": count("commercial_baseline WHERE subsystem_id IS NULL"),
        "physical_testing": "NOT_PERFORMED"
    }


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "generation"))
    import build_requirements_db as builder

    # Read-only validation also catches missing files or stale published artifacts.
    with TemporaryDirectory() as tmp:
        out = Path(tmp)
        builder.generate(out)
        for item in sorted(out.rglob("*")):
            if item.is_file():
                target = builder.ROOT / item.relative_to(out)
                check(target.read_bytes() == item.read_bytes(), f"missing or stale artifact: {target}")
        print((out / "validation/A06P_requirements_validation.json").read_text(), end="")
