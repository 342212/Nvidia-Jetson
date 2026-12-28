"""Reproducible native runs. No production inputs or KiCad profile required."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
import json
from pathlib import Path
import sys

from .erc_evidence import capture
from .reconcile import verify

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"generation"))
import generate_kicad_test_fixtures as factory


def check_topology(name, nets):
    groups = sorted(" ".join(ref+"."+pin for ref, pin in group) for group in nets)
    if name == "single":
        return len(groups) == 1 and len(nets[0]) == 1
    if name == "joined":
        return len(groups) == 1 and len(nets[0]) > 1
    if name == "split":
        return len(groups) == 2 and all(len(g) == 1 for g in nets)
    return groups == {
        "repeat": ["X1.1 X3.1", "X2.1 X4.1"],
        "cross": ["X1.1 X2.1", "X3.1 X4.1"],
        "power": ["X1.1 X2.1"],
        "duplicate": ["X1.1", "X1.1"],
        "series": ["R1.1 X1.1", "R1.2 X2.1"],
        "common": ["X1.1 X1.2", "X1.3"],
        "branch": ["X1.1 X2.1", "X3.1"],
    }[name]


def table(path, rows):
    with path.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def describe(nets):
    return " | ".join(" ".join(".".join(key) for key in group) for group in nets)


def evaluate(folder):
    rows, comparisons, records = [], [], {}
    coverage = defaultdict(list)
    stats = Counter(dict(false_positives=0, false_negatives=0, native_rejected=0))
    for n in range(1, len(factory.ORACLE)+1):
        row = factory.expected(n)
        fid = row["fixture_id"]
        d = folder/fid
        if row != json.loads((d/"expected.json").read_text()):
            raise ValueError("Unexpected oracle "+fid)
        record = records[fid] = json.loads((d/"evidence.json").read_text())
        rows.append(row)
        if record.get("rejected"):
            stats["native_rejected"] += 1
            row.update(native="REJECTED", matched=False)
            continue
        stats["loaded"] += 1
        policy = d/"policy.json"
        result = verify(d/"test.kicad_sch", d/"test.kicad_pro", {"Lab": d/"Lab.kicad_sym"},
                        policy, d/"net.xml", d/"erc.json", d/"evidence.json", strict=True)
        (d/"verification.json").write_text(json.dumps(result, indent=2, sort_keys=True)+"\n")
        found = result["findings"]
        rules = {f["rule"] for f in found}
        policy_rules = {f["rule"] for f in found if f.get("channel") == "policy"}
        for pin in json.loads(policy.read_text())["symbols"].values():
            for spec in pin["pins"].values():
                for rule in spec["rules"]:
                    coverage[rule].append(fid)
        wanted = row["expected_diagnostic"]
        if wanted == "-":
            stats["negative_controls"] += 1
            stats["false_positives"] += bool(found)
        else:
            stats["positive_challenges"] += 1
            stats["false_negatives"] += wanted not in rules
        erc = result["erc"]
        violations = [v["type"] for v in erc["violations"]]
        stats["erc_entries"] += len(violations)
        stats["erc_clean"] += not violations
        stats["excluded"] += erc["excluded"]
        stats["uncited_cases"] += bool(result["uncited_source_rules"])
        stats["clean_erc_source_violation"] += bool(result["uncited_source_rules"]) and not violations
        erule, prule = row["expected_erc_result"], row["expected_policy_result"]
        xml = result["xml"]
        checks = dict(diagnostic=not found if wanted == "-" else wanted in rules,
                      policy=not policy_rules if prule == "-" else prule in policy_rules,
                      topology=check_topology(row["expected_netlist_result"], xml["nets"]),
                      erc=not violations if erule == "clean" else erule in violations,
                      stale=("STALE_EVIDENCE" in rules) == (n == 30),
                      config=("ERC_CONFIGURATION_DIFFERENCE" in rules) == (n in (28,29)),
                      discrepancy=bool(xml["differences"]) == (n in (14,52)),
                      nc_split=xml["nc_split"] == (n == 32),
                      unsupported=("UNSUPPORTED_FEATURE" in result["classifications"]) == (n in (9,33,55)))
        if n == 7:
            checks["marker_loss"] = xml["marker_omissions"] == [("X1", "1")]
        if n == 42:
            checks["mode"] = "MODE_UNVERIFIED" in policy_rules
        if n == 28:
            checks["severity"] = erc["counts"] == {"warning": 1}
        if n == 29:
            checks["excluded"] = erc["excluded"] > 0
        if n == 24:
            checks["hierarchy"] = any(len(f["connected"]) >= 7 for f in found)
        row.update(native="LOAD", source_rules=" ".join(sorted(rules)),
                   policy_rules=" ".join(sorted(policy_rules)), source_nets=describe(result["source_nets"]),
                   xml_nets=describe(xml["nets"]), xml_differences=" ".join(xml["differences"]),
                   erc_rules=" ".join(violations), uncited_rules=" ".join(result["uncited_source_rules"]),
                   classes=" ".join(result["classifications"]), exit=result["exit"],
                   failed_checks=" ".join(k for k, ok in checks.items() if not ok), matched=all(checks.values()))
        comparisons.append(dict(fixture_id=fid, config_sha256=result["config_sha256"],
            errors=erc["counts"].get("error", 0), warnings=erc["counts"].get("warning", 0),
            excluded=erc["excluded"], erc_exit=record["commands"][0]["exit"],
            xml_exit=record["commands"][1]["exit"], erc_report=record["report_sha256"],
            xml_export=record["netlist_sha256"], ignored=" ".join(x["key"] for x in erc["ignored"]),
            classes=row["classes"]))
        record["changed_inputs"] = {k:v for k,v in result["inputs"].items() if record["inputs"].get(k) != v}
    stats["matched"] = sum(r["matched"] for r in rows)
    stats["total"] = len(rows)
    stats["policy_classes"] = len(coverage)
    if stats["native_rejected"]:
        raise RuntimeError("Native rejection(s), see individual evidence.json and failure.txt")
    table(folder/"C02S_fixture_results.csv", rows)
    table(folder/"C02S_erc_comparison.csv", comparisons)
    table(folder/"C02S_policy_coverage.csv", [dict(policy=k, fixture_ids=" ".join(v), cases=len(v),
          scope="Synthetic topology only", matched=all(r["matched"] for r in rows if r["fixture_id"] in v))
          for k,v in sorted(coverage.items())])
    return dict(stats=stats, failed=[r["fixture_id"] for r in rows if not r["matched"]], evidence=records)


def run(folder):
    factory.generate(folder)
    with ThreadPoolExecutor(max_workers=4) as executor:
        list(executor.map(capture, sorted(folder.glob("F*"))))
    with (folder/"F30/test.kicad_sch").open("a") as file:
        file.write("\n")
    return evaluate(folder)
