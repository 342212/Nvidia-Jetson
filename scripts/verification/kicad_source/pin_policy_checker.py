"""Evaluate native topology separately from mode, firmware and release."""
import json
import re
from collections import Counter, defaultdict
from check_connection_policy import policies
from .schematic_reader import diagnostic

RULES = set("""MUST_CONNECT MUST_CONNECT_SUPPLY MUST_CONNECT_GROUND MUST_CONNECT_THROUGH_COMPONENT
 MUST_REMAIN_UNCONNECTED CONDITIONAL_CONNECTION OPTIONAL_CONNECTION INTERNAL_CONNECTION
 FIRMWARE_DEPENDENT MODE_DEPENDENT REVIEW_HOLD ELECTRICAL_BLOCKED QUARANTINE NO_RELEASE""".split())


def load(path):
    if not path:
        return {}
    if path.suffix == ".sqlite":
        records = policies(path)
        pins = {}
        for n, p in records.items():
            pins[n] = dict(rules=p["connection_policy"].split()+["NO_RELEASE"], type=p["reviewed_candidate_type"],
                           destination=p.get("path", {}).get("destination"))
        return {"symbols": {"U1": {"library": "ORION-X64:Jetson_AGX_Orin_64GB", "pins": pins}}}
    policy = json.loads(path.read_text())
    if not isinstance(policy.get("symbols"), dict) or policy.keys()-{"symbols", "resistors", "erc"}:
        raise ValueError("Expected symbols and optional resistors/erc policy")
    for sym in policy["symbols"].values():
        if sym.keys()-{"pins", "units", "library"}:
            raise ValueError("Unknown symbol policy field")
        for pin in sym.get("pins", {}).values():
            if pin.keys()-{"rules", "destination", "type", "forbid_drive"} or not isinstance(pin["rules"], list):
                raise ValueError("Unknown or invalid pin policy field")
    return policy


def branched(objects):
    """A dedicated series connection cannot contain a tap or a loose tail."""
    degree = Counter()
    endpoints = set()
    for obj in objects:
        key = obj["sheet"], obj["xy"]
        if obj["kind"] == "wire":
            degree[key] += 1
            degree[obj["sheet"], obj["end"]] += 1
        elif obj["kind"] in {"pin", "sheet_pin", "label", "global_label", "hierarchical_label"}:
            endpoints.add(key)
            if obj["kind"] == "pin":
                degree[key] += 1
    return any(count > 2 or count == 1 and point not in endpoints
               for point, count in degree.items())


def check(model, nodes, policy):
    symbols = policy.get("symbols", {})
    pins, terminals = {}, defaultdict(dict)
    markers = defaultdict(list)
    nets = model["nets"]
    assignments = {}
    for s in model["symbols"]:
        assignments[s["ref"]] = s
    root = model["sheets"][0]

    def populated(pin, other_than):
        return (pin["kind"] == "pin" and not pin["power"] and pin["ref"] != other_than
                and pin["type"] != "no_connect" and not assignments[pin["ref"]]["dnp"])

    def issue(obj, rule, note, related=(), category="violation"):
        model["findings"].append(diagnostic(obj, rule, note,
            "Inspect the listed source objects and enforce the approved contact rule", category, related))

    start = len(model["findings"])
    for n in nodes.values():
        if n["kind"] == "no_connect":
            attached = [nodes[i] for i in n["attached"]]
            targets = [p for p in attached if p["kind"] == "pin"]
            if not targets:
                issue(n, "ORPHAN_MARKER", "No pin at exact marker location", n["attached"])
            if any(x["kind"] not in ("pin", "no_connect") for x in attached) or len(targets) > 1:
                issue(targets[0] if targets else n, "CONNECTED_MARKER", "Marker on conductive geometry", n["attached"]+[n["id"]])
            for p in targets:
                markers[p["id"]].append(n["id"])
        if n["kind"] == "pin":
            ref, number = n["ref"], n["number"]
            key = (ref, number)
            if key in pins and not (n["common"] and pins[key]["common"]):
                issue(n, "DUPLICATE_TERMINAL", "Repeated physical number", [pins[key]["id"]])
            pins[key] = n
            terminals[ref][number] = n["net"]

    def names(net):
        return {o["value"] if o.get("power") else o.get("name") for i in nets.get(net, [])
                if (o := nodes[i]).get("power") or o["kind"].endswith("label")}

    for ref, spec in symbols.items():
        if ref not in assignments:
            issue(root, "MISSING_REFERENCE", ref)
        for num in spec.get("pins", {}):
            if (ref, num) not in pins:
                issue(assignments.get(ref, root), "MISSING_CONTACT", ref+"."+num)
    for p in (x for x in nodes.values() if x["kind"] == "pin"):
        ref, number, net = p["ref"], p["number"], p["net"]
        rule = symbols.get(ref, {}).get("pins", {}).get(number, {})
        rules = set(rule.get("rules", []))
        related = [i for i in nets[net] if i != p["id"] and not
                   (p["common"] and nodes[i].get("common") and nodes[i]["ref"] == ref and
                    nodes[i]["number"] == number)]
        peers = [nodes[i] for i in related if nodes[i]["kind"] == "pin"]
        marks = markers[p["id"]]
        p["markers"] = sorted(marks)
        p["attached"] = bool(related)
        if rules-RULES:
            issue(p, "UNKNOWN_POLICY", str(sorted(rules-RULES)), category="unsupported")
        if p["hidden"]:
            issue(p, "HIDDEN_PIN", "Hidden physical pin or implicit supply", related)
        if any(q["symbol_uuid"] == p["symbol_uuid"] and q["sheet"] == p["sheet"] and
               q["xy"] == p["xy"] for q in peers):
            issue(p, "STACKED_PIN", "Pins share an endpoint on one symbol", related)
        if len(marks) > 1:
            issue(p, "MULTIPLE_MARKERS", "Repeated no-connect markers", marks)
        mandatory = any(r.startswith("MUST_CONNECT") for r in rules)
        if mandatory and marks:
            issue(p, "MANDATORY_MARKER", "Required contact marked unused", marks)
        if mandatory and not any(populated(q, ref) for q in peers):
            issue(p, "MANDATORY_OPEN", "Missing fitted external terminal", related)
        if rule.get("type", p["type"]) != p["type"]:
            issue(p, "DIRECTION_OVERRIDE", "Electrical type differs from policy", related)
        if related and ("MUST_REMAIN_UNCONNECTED" in rules or p["type"] == "no_connect"):
            issue(p, "FORBIDDEN_CONNECTION", "Physical attachment to isolated pin", related+marks)
        if related and rules & {"REVIEW_HOLD", "ELECTRICAL_BLOCKED", "NO_RELEASE", "QUARANTINE"}:
            issue(p, "HELD_CONNECTION", "No electrical release", related)
        if related and rules & {"CONDITIONAL_CONNECTION", "MODE_DEPENDENT", "FIRMWARE_DEPENDENT"}:
            issue(p, "MODE_UNVERIFIED", "External mode or firmware evidence required", related, "missing")
        if related and "OPTIONAL_CONNECTION" in rules and len(rules) == 1:
            issue(p, "OPTIONAL_USE", "Active optional function requires approval", related, "missing")
        if related and "INTERNAL_CONNECTION" in rules:
            issue(p, "INTERNAL_PATH", "Verify internal paths independently", related, "missing")
        if rule.get("forbid_drive") and any(q["type"] in ("output", "power_out", "bidirectional",
                "open_collector", "open_emitter", "tri_state") for q in peers):
            issue(p, "FORBIDDEN_DRIVER", "Driver on restricted net", related)
        if "MUST_CONNECT_THROUGH_COMPONENT" in rules:
            destination = rule.get("destination") or "GND"
            if destination in names(net) or len(peers) > 1 or branched(nodes[i] for i in nets[net]):
                issue(p, "RESISTOR_BYPASS", "Bypass or branch on dedicated strap", related)
                if len(peers) > 1:
                    continue
            r = assignments.get(peers[0]["ref"]) if peers else None
            if not r or r["lib"] not in policy.get("resistors", ["Device:R"]) or r["dnp"]:
                issue(p, "MISSING_RESISTOR", "Require a populated series resistor", related)
                continue
            ends = terminals[r["ref"]]
            if not re.fullmatch(r"0+(?:\.0+)?(?:R|Ω)?|0+R0+", r["properties"].get("Value", ""), re.I):
                issue(p, "RESISTANCE", "Expected zero ohms", related)
            other = set(ends.values())-{net}
            if len(ends) != 2 or len(other) != 1 or names(next(iter(other))) != {destination} or not any(
                    populated(nodes[i], r["ref"])
                    for end in other for i in nets[end]):
                issue(p, "WRONG_DESTINATION", "Incorrect or missing resistor destination", related)
        elif rules & {"MUST_CONNECT_GROUND", "MUST_CONNECT_SUPPLY"}:
            destination = rule.get("destination") or ("GND" if "MUST_CONNECT_GROUND" in rules else None)
            if not destination or names(net) != {destination}:
                issue(p, "WRONG_DOMAIN", "Check supply or ground net", related)
    for finding in model["findings"][start:]:
        finding["channel"] = "policy"
