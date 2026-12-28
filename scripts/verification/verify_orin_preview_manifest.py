"""Freeze a private commercial inspection manifest from pinned engineering records."""
import argparse
from collections import Counter
import csv
from decimal import Decimal
import json
from pathlib import Path
import re
import sqlite3

from check_preview_containment import CONTRACT, PRODUCTION, ROOT, hashfile, production_digest

REGISTRY = ROOT / "validation/C02SV_controlled_regressions.json"
PINNED = "099fa933123d47668bc9466e24107eaebfe46168044ae59728500f1812ea4ba7"
CRITICAL = set("E26 E27 A61 J60 L52 L55".split())
LEGACY = set("L41 L42 L44 L45 L47 L59".split())
TYPES = dict(power_in=295, input=119, output=88, bidirectional=149, open_collector=1,
             passive=3, no_connect=37, unspecified=7)
DISPOSITIONS = dict(ACCEPTABLE_FOR_PRELIMINARY_SYMBOL=475, CHANGE_RECOMMENDED=40,
                    REVIEW_REQUIRED=178, BLOCKED=6)
# Additional independent A06-V extracts from the restored historical run.
EXTRACTS = {"history/review/independent.json": "ecd9722111aeff68184eeb16c69f4350a3bc5e2b8d20951239c582844cd9bdd8",
            "history/review/pairs.json": "6ee607a8c2891f541e4929a4637c85284bad0ff3560cbbcda4bac6525d89791a"}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def guard():
    require(production_digest(PRODUCTION) == CONTRACT["production_sha256"], "Production drift")


def private(raw, kind, new=False):
    """All outputs are fresh, direct private children of the trusted workspace."""
    path = Path(raw)
    require(re.fullmatch(r"/workspace/c02b-" + re.escape(kind) + r"-[A-Za-z0-9]{1,32}", str(raw))
            and str(path.resolve()) == str(raw) and not path.is_symlink(), "Unapproved path")
    if new:
        path.mkdir(mode=0o700)
    require(path.is_dir() and not path.stat().st_mode & 0o077, "Expected private directory")
    return path


def checked_file(path):
    require(path.is_file() and not path.is_symlink() and path.stat().st_nlink == 1, "Aliased file")
    return path


def db(path):
    return sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)


def records(con, table):
    con.row_factory = sqlite3.Row
    return [dict(row) for row in con.execute("SELECT * FROM " + table)]


def index(con, table):
    items = records(con, table)
    result = {r["contact_id"]: r for r in items}
    require(len(result) == len(items), "Duplicate " + table)
    return result


def validate(pins):
    require(len(pins) == len({p["id"] for p in pins}) == 699, "Contact conservation")
    require(Counter(p["type"] for p in pins) == TYPES, "Type distribution")
    require(Counter(p["disposition"] for p in pins) == DISPOSITIONS, "Disposition counts")
    require(sum(bool(p["hold"]) for p in pins) == 279, "Hold count")
    require(sum(p["quarantine"] for p in pins) == 55, "Pinmux count")
    require(sum(p["type"] != p["candidate"] for p in pins) == 40, "Revisions")
    for p in pins:
        n = p["id"]
        require((n in CRITICAL) == (p["approval"] == "ELECTRICAL_BLOCKED") ==
                (p["disposition"] == "BLOCKED"), n + " block")
        require((n in LEGACY) == (p["hold"] == "LEGACY_OPEN"), n + " legacy")
        require(p["quarantine"] == (p["hold"] == "TEMPLATE_QUARANTINE"), n + " quarantine")
        require((p["type"] == "no_connect") == (p["unit"] == "RESERVED"), n + " open")
        require((p["type"] == "passive") == (n in {"A3", "L63", "J62"}), n + " passive")
        require(p["type"] != "no_connect" or p["name"] == "RSVD", n + " alias")
        require("NO_RELEASE" in p["rules"] and p["permission"] == "DENIED", n + " release")
        if n in CRITICAL:
            require(p["type"] == ("input" if n == "L55" else "unspecified"), n + " critical type")
    by_id = {p["id"]: p for p in pins}
    for n, hold in dict(L53="COMMERCIAL_OPEN", J62="MANDATORY_0R_GROUND", D37="RTC_LIMIT_HOLD",
                        A3="PRESENCE_LOOP", L63="PRESENCE_LOOP").items():
        require(by_id[n]["hold"] == hold, n + " exception")
    require("A06V-003" in by_id["D37"]["findings"] and by_id["D37"]["name"] == "PMIC_BBATT"
            and by_id["D37"]["unit"] == "STANDBY", "RTC separation")
    require(by_id["J62"]["path"]["resistance_ohms"] == 0 and
            by_id["J62"]["path"]["destination"] == "GND", "Series path")
    grounds = sorted((p for p in pins if p["name"] == "GND"),
                     key=lambda p: (p["id"][0], int(p["id"][1:])))
    require(len(grounds) == 245 and all(p["unit"] == f"GND{i//49+1}" for i,p in enumerate(grounds)),
            "Ground ownership")


def build(root):
    guard()
    reg = json.loads(REGISTRY.read_bytes())
    hashes = {"files/"+f: h for f,h in reg["original_sources_sha256"].items()}
    hashes.update(reg["private_snapshots_sha256"])
    hashes.update(EXTRACTS)
    for name, digest in hashes.items():
        require(hashfile(root/name) == digest, "Controlled hash mismatch " + name)
    hist = root/"history/review"
    baseline, independent, pairs, fields = [json.loads((hist/(n+".json")).read_bytes())
                                           for n in ("baseline", "independent", "pairs", "fields")]
    review = {(r["position"], r["field"]): r["result"] for r in fields}
    connector = db(root/"current/hardware/pinmux/connector/orion_connector.sqlite")
    plan = db(root/"architecture/architecture.sqlite")
    policy = db(root/"policy/electrical_policy.sqlite")
    registry = index(connector, "contact_registry")
    owners = index(plan, "contact_ownership")
    candidates = index(connector, "kicad_pin_type_candidates")
    electrical = index(policy, "electrical_policy")
    decisions = index(policy, "pin_type_decisions")
    paths = index(policy, "mandatory_connections")
    holds = index(plan, "unit_exceptions")
    require(registry.keys() == electrical.keys() == owners.keys() == candidates.keys()
            == decisions.keys(), "Source key drift")
    require({r["connector_position"] for r in registry.values()} == baseline.keys() ==
            independent.keys(), "Review coverage")
    with (hist/"links.csv").open() as fp:
        old = {("ORIN-PIN-"+r["position"], r["requirement"], r["scope"]) for r in csv.DictReader(fp)}
    current = set(map(tuple, connector.execute("select * from contact_requirements")))
    linked = set(map(tuple, policy.execute("select contact_id,requirement_id,scope from requirement_links")))
    require(len(old) == 3419 and len(current) == 3417 and current == linked and
            old-current == {("ORIN-PIN-"+p, "REQ-ETH-0202", "SIGNAL") for p in ("H51","K49")},
            "Historical/current graph mismatch")
    pairing = {r["pair_id"]: {"P":r["positive_contact"][9:], "N":r["negative_contact"][9:]}
               for r in records(connector, "differential_pairs")}
    require(len(pairs) == 93 and pairs == pairing, "Independent polarity")
    units = []
    for row in sorted(records(plan, "unit_registry"), key=lambda r:r["unit_index"]):
        uid = row["unit_id"]
        unit = dict(unit=row["unit_index"], ref=row["display_identifier"], key=uid,
                    title=row["functional_name"], description=row["functional_description"], pins=[])
        members = sorted((o for o in owners.values() if o["unit_id"] == uid),
                         key=lambda o:(o["candidate_pin_side"], o["candidate_pin_order"]))
        for o in members:
            key = o["contact_id"]
            r, e = registry[key], electrical[key]
            n = r["connector_position"]
            name = r["module_signal_name"]
            require(key == "ORIN-PIN-"+n and n == e["connector_position"] == o["connector_position"]
                    and uid == e["unit_id"] and e["variant"] == "JAO_64GB", n+" identity")
            require(name == o["signal_name"] == e["module_signal_name"] == independent[n]["name"]
                    == baseline[n]["name"] and re.fullmatch("[A-Z0-9_]+", name), n+" name")
            require(review[n,"position"] == "EXACT_MATCH" and
                    review[n,"name"] == ("DOCUMENTED_EXCEPTION" if n=="L53" else "EXACT_MATCH"),
                    n+" independent review")
            require(e["original_candidate_type"] == o["candidate_pin_type"] == candidates[key]["candidate_type"]
                    and e["reviewed_candidate_type"] == decisions[key]["reviewed"]
                    and e["original_disposition"] == o["review_disposition"]
                    and e["isolation"] == o["restriction"] == holds.get(key,{}).get("restriction","")
                    and e["finding_id"] == o["related_finding_ids"], n+" policy")
            require(e["connection_eligibility"] == e["hardware_release"] == o["connection_permission"]
                    == "DENIED" and e["protocol_role"] == "UNSELECTED", n+" release")
            pid, leg = e["pair_id"], e["polarity"]
            require((pid, leg) == (o["pair_id"], o["pair_polarity"]), n+" pair")
            if pid:
                require(pairs[pid][leg] == n and independent[n]["pair"]["side"] == leg, n+" polarity")
            offset = Decimal(str(o["y_mm"]))/Decimal("1.27") - 10
            require(offset >= 0 and offset == int(offset) and o["candidate_pin_side"] in ("left","right"),
                    n+" grid")
            unit["pins"].append(dict(id=n, name=name, unit=uid, group=o["functional_group"], band=o["band"],
                side=o["candidate_pin_side"], slot=int(offset), candidate=e["original_candidate_type"],
                type=e["reviewed_candidate_type"], disposition=e["original_disposition"], approval=e["approval_status"],
                hold=e["isolation"], findings=e["finding_id"].split(), rules=e["connection_policy"].split(),
                quarantine=e["pinmux_status"]=="QUARANTINED", permission=e["connection_eligibility"],
                prohibited=e["prohibited_connections"], condition=e["release_conditions"], path=paths.get(key),
                pair=pid, polarity=leg, sources=json.loads(e["source_reference"]), direction=e["electrical_direction"]))
        pins = unit["pins"]
        require(len(pins) == row["physical_contact_count"] and
                len({(p["side"],p["slot"]) for p in pins}) == len(pins), uid+" slots")
        for i,pin in enumerate(pins):
            if pin["polarity"] == "P":
                other = pins[i+1]
                require(other["pair"] == pin["pair"] and other["polarity"] == "N" and
                        other["side"] == pin["side"] and other["slot"] == pin["slot"]+2, uid+" adjacency")
        units.append(unit)
    pins = [p for u in units for p in u["pins"]]
    require(len(units)==30 and sum(bool(p["pair"]) for p in pins)==186, "Inventory")
    validate(pins)
    return dict(profile="C02-B.1", variant="JAO_64GB", hashes=hashes, historical=len(old),
                corrected=len(current), documents=records(connector,"documents"), units=units)


def encode(data):
    return (json.dumps(data, sort_keys=True, separators=(",",":"))+"\n").encode()


def load(folder):
    f = checked_file(private(folder, "manifest")/"manifest.json")
    require(hashfile(f) == PINNED, "Unverified manifest")
    return json.loads(f.read_bytes())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("sources", type=Path)
    cli.add_argument("destination")
    args = cli.parse_args()
    payload = encode(build(args.sources))
    file = private(args.destination, "manifest", new=True)/"manifest.json"
    file.write_bytes(payload)
    file.chmod(0o400)
    require(hashfile(file) == PINNED, "Unreviewed manifest digest")
    print(hashfile(file))
