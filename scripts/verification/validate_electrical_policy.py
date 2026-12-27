"""Check C02-V against the unchanged C02-A plan, A06-V evidence and current link graph."""
import json
import sqlite3
import sys
from collections import Counter
from contextlib import closing
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "generation"))
import build_electrical_policy as build
from validate_symbol_architecture import LEGACY, STATUS, csv_rows, reader, require

CRITICAL = {"E26", "E27", "A61", "J60", "L52", "L55"}
LOOP = {"A3", "L63"}


def verify_rows(records, plan, evidence):
    rows = {r["connector_position"]: r for r in records}
    require(len(rows) == len(records) == len(evidence) and rows.keys() == evidence.keys(), "classification coverage")
    owners = {p["connector_position"]: p for p in plan["contact_ownership"]}
    reserved = {k for k, v in evidence.items() if v["unused"] == "RESERVED_OPEN"}
    require(len(reserved) == 37 and LEGACY | {"L53"} <= reserved, "reserved roster")
    dispositions = {status: {k for k, v in evidence.items() if v["decision"]["status"] == status}
                    for status in STATUS}
    accepted, changes, pending, blocked = (dispositions[s] for s in STATUS)
    require(changes == reserved | LOOP | {"J62"} and blocked == CRITICAL, "change roster")
    quarantine = {k for k, v in evidence.items() if v["outside"]}
    require(quarantine <= accepted, "overlapping dispositions")
    isolated = changes | pending | blocked | quarantine
    require(isolated == {k for k, p in owners.items() if p["restriction"]}, "isolation union")
    for k, r in rows.items():
        x, p = evidence[k], owners[k]
        require(r["contact_id"] == p["contact_id"] and r["unit_id"] == p["unit_id"]
                and r["module_signal_name"] == x["name"] and r["legacy_signal_name"] == x["legacy"]
                and r["variant"] == "JAO_64GB" and r["pair_id"] == p["pair_id"]
                and r["polarity"] == p["pair_polarity"], k+" identity")
        require(r["source_reference"] and r["finding_id"] == p["related_finding_ids"], k+" evidence")
        refs = json.loads(r["source_reference"])
        require(all(refs.get(t) == value for t, value in x["sources"].items()), k+" citation")
        require(r["original_disposition"] == x["decision"]["status"] and
                r["original_candidate_type"] == x["candidate"], k+" history")
        expected = "no_connect" if k in reserved else "passive" if k in LOOP | {"J62"} else x["candidate"]
        require(r["reviewed_candidate_type"] == expected, k+" type")
        status = ("APPROVED_FOR_ARCHITECTURE" if k in accepted else "REVIEW_REQUIRED" if k in pending else
                  "ELECTRICAL_BLOCKED" if k in blocked else "APPROVED_FOR_RESTRICTED_SYMBOL")
        require(r["approval_status"] == status, k+" approval")
        require(r["connection_eligibility"] == r["hardware_release"] == "DENIED"
                and r["operating_mode"] == r["protocol_role"] == "UNSELECTED"
                and r["firmware_qualification"] == "UNQUALIFIED", k+" release")
        require(r["isolation"] == p["restriction"] and r["representation"] ==
                ("VISIBLE_ISOLATED" if k in isolated else "VISIBLE"), k+" visibility")
        domain = "GND" if x["name"] == "GND" else (x["voltage"] or [None])[0]
        require(r["voltage_domain"] == domain, k+" voltage")
        rules = set(r["connection_policy"].split())
        require("NO_RELEASE" in rules and ("REVIEW_HOLD" in rules) == (k in isolated)
                and ("MUST_REMAIN_UNCONNECTED" in rules) == (k in reserved)
                and ("ELECTRICAL_BLOCKED" in rules) == (k in blocked), k+" rules")
        require(("QUARANTINE" in rules) == (k in quarantine) == (r["pinmux_status"] == "QUARANTINED"),
                k+" quarantine")
        if k in LOOP:
            require({"INTERNAL_CONNECTION", "CONDITIONAL_CONNECTION"} <= rules, k+" continuity")
        if k == "J62":
            require({"MUST_CONNECT", "MUST_CONNECT_THROUGH_COMPONENT"} <= rules, "J62 path")
        if k == "L55":
            require("ACTIVE_HIGH" in r["prohibited_connections"].split(), "L55 drive")
        if k in ("E26", "E27"):
            require(r["electrical_direction"] == "DISPUTED", k+" direction")
        if k == "L52":
            require(r["electrical_direction"] == "Output" and r["output_topology"] == "UNVERIFIED", "L52")
    return dict(isolated=len(isolated), nonaccepted=len(changes | pending | blocked),
                quarantine=Counter(owners[k]["functional_group"] for k in quarantine),
                overlap=len(quarantine & (changes | pending | blocked)),
                changed_types=len(changes), review_groups=Counter(rows[k]["review_group"] for k in pending))


def verify(args):
    inputs = build.load(args)
    plan, evidence, pins, links, parents, hashes = inputs
    file = args.private/"electrical_policy.sqlite"
    with closing(reader(file)) as db, closing(sqlite3.connect(":memory:")) as replay:
        records = [dict(r) for r in db.execute("SELECT * FROM electrical_policy")]
        summary = verify_rows(records, plan, evidence)
        paths = {r["contact_id"]: tuple(r)[1:] for r in db.execute("SELECT * FROM mandatory_connections")}
        expected = {p["contact_id"]: ("DIRECT", p["signal_name"], None, None) for p in plan["contact_ownership"]
                    if p["signal_name"] in ("GND", "SYS_VIN_MV", "SYS_VIN_HV")}
        expected["ORIN-PIN-J62"] = ("SERIES_ONLY", "GND", "RESISTOR", 0)
        require(paths == expected, "mandatory path inventory")
        require(not db.execute("SELECT 1 FROM requirement_links WHERE requirement_id='REQ-ETH-0202' "
                               "AND scope!='CONDITIONAL'").fetchall(), "line rate applied directly")
        replay.executescript((build.POLICY/"schema.sql").read_text())
        build.populate(replay, inputs, args.review)
        for name in build.TABLES + ("requirement_links",):
            sql = "SELECT * FROM "+name+" ORDER BY rowid"
            data = [tuple(r) for r in db.execute(sql)]
            require(data == replay.execute(sql).fetchall(), "regeneration "+name)
            if name != "requirement_links":
                keys = build.columns(db, name)
                csv_path = args.private/(name+".csv")
                require(csv_rows(csv_path) == [dict(zip(keys, ("" if v is None else str(v) for v in row)))
                                               for row in data], "CSV drift "+name)
                require((build.POLICY/csv_path.name).read_text().splitlines() == [",".join(keys)], "public schema")
    old = csv_rows(args.review/"links.csv")
    selected = [r for r in plan["unit_registry"] if r["unit_id"].startswith("GND")]
    report = dict(summary, baseline="f8fc2ed3c808ab10c1b69c62b1ecfe1249e05839", hashes=hashes,
                  architecture_sha256=build.digest(args.architecture/"architecture.json"),
                  architecture=plan["audit"], targets=len({r["target_sheet"] for r in plan["unit_registry"]}),
                  ground_banks=[u["physical_contact_count"] for u in selected],
                  mandatory=Counter(v[0]+"_"+v[1] for v in paths.values()),
                  previous=Counter(r["original_candidate_type"] for r in records),
                  revised=Counter(r["reviewed_candidate_type"] for r in records),
                  dispositions=Counter(r["approval_status"] for r in records),
                  blocked=sorted(r["connector_position"] for r in records if r["approval_status"]=="ELECTRICAL_BLOCKED"),
                  traceability=dict(before=len(old), after=len(links), scopes=Counter(r[2] for r in links),
                                    distinct_requirements=len({r[1] for r in links}),
                                    targeted=len({r[0] for r in links if r[2] != "INVENTORY"}),
                                    line_rate_remaining=Counter(s for _, rid, s in links if rid=="REQ-ETH-0202")),
                  policy_sha256=build.digest(file), production_netlist="UNAVAILABLE",
                  physical_tests=False, hardware_release=False, native_generation=False)
    out = args.private/"reports"
    out.mkdir(exist_ok=True)
    (out/"C02V_electrical_summary.json").write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")
    fields = ("original_candidate_type", "reviewed_candidate_type", "original_disposition",
              "approval_status", "pinmux_status", "review_group")
    grouped = Counter(tuple(r[f] for f in fields) for r in records)
    build.write_csv(out/"C02V_pin_type_summary.csv", (*fields, "contacts"),
                    [(*key, count) for key, count in sorted(grouped.items())])
    print(json.dumps(report, indent=2, sort_keys=True))
    return report


if __name__ == "__main__":
    verify(build.parse())
