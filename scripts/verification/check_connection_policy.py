"""C02-V fail-closed connection checks. A structural fixture can never release a design."""
import argparse
import hashlib
import json
import re
from collections import defaultdict
from contextlib import closing
from pathlib import Path
from xml.etree import ElementTree as ET

from validate_symbol_architecture import VAL, reader, require

RAILS = {"SYS_VIN_HV", "SYS_VIN_MV"}
DRIVERS = {"output", "power_out", "tri_state", "open_emitter", "bidirectional"}
FIELDS = {"function", "role", "mode", "firmware", "pinmux", "eligibility", "type", "direction",
          "voltage_domain", "drive", "evidence", "approval", "source", "range_v", "legacy_alias"}


def policies(path):
    """Use only the exact snapshot accepted by the published verification report."""
    expected = json.loads((VAL/"C02V_electrical_summary.json").read_text())["policy_sha256"]
    require(hashlib.sha256(path.read_bytes()).hexdigest() == expected, "Revalidate changed policy before use")
    with closing(reader(path)) as db:
        records = {r["connector_position"]: dict(r) for r in db.execute("SELECT * FROM electrical_policy")}
        for r in db.execute("SELECT * FROM mandatory_connections"):
            records[r["contact_id"].removeprefix("ORIN-PIN-")]["path"] = dict(r)
    return records


def read_xml(path):
    """Normalize KiCad kicadxml. Keep node multiplicity, types and DNP information."""
    root = ET.parse(path).getroot()
    require(root.tag == "export", "Expected KiCad XML netlist")
    parts, nets = {}, {}
    for c in root.findall("components/comp"):
        ref = c.attrib["ref"]
        require(ref not in parts, "duplicate component")
        source = c.find("libsource")
        part = source.get("part", "") if source is not None else ""
        kind = ("RESISTOR" if part in {"R", "R_Small", "R_US", "R_Small_US"} else
                "SWITCH" if part in {"SW_Push", "SW_SPST"} else "UNKNOWN")
        props = {p.get("name", "").lower() for p in c.findall("property")}
        parts[ref] = dict(kind=kind, value=c.findtext("value", ""),
                          fitted=not bool(props & {"dnp", "exclude_from_board", "exclude_from_bom"}))
    for net in root.findall("nets/net"):
        name = net.attrib["name"]
        require(name and name not in nets, "missing or duplicate net name")
        nets[name] = [dict(ref=n.attrib["ref"], pin=n.attrib["pin"], type=n.get("pintype", ""),
                           function=n.get("pinfunction", "")) for n in net.findall("node")]
    return dict(nets=nets, components=parts)


def audit(policy, graph, *, synthetic=False, erc=None):
    """In synthetic mode the provided policy subset defines the test scope."""
    errors, unknown = set(), set()

    def issue(k, code):
        errors.add((k, code))

    if graph is None:
        return dict(result="INSUFFICIENT_EVIDENCE", unavailable=["PRODUCTION_NETLIST"], errors=[],
                    electrical_design_verified=False)
    require(policy and set(graph) <= {"nets", "components", "assignments", "variant"}, "input schema")
    nets, parts = graph["nets"], graph["components"]
    assignments = graph.get("assignments", {})
    index, module, seen = defaultdict(dict), {}, set()
    if not synthetic:
        unknown.update(("PHYSICAL_ASSEMBLY", "ELECTRICAL_RELEASE", "MODE_AND_FIRMWARE_EVIDENCE"))
        if "U1" not in parts:
            issue("U1", "MODULE_ABSENT")
        if graph.get("variant") is None:
            unknown.add("VARIANT_EVIDENCE")
        if erc is None:
            unknown.add("SOURCE_ERC_REQUIRED")
        else:
            require(erc.get("kicad_version") == "10.0.9" and erc.get("sheets")
                    and {"error", "warning"} <= set(erc.get("included_severities", [])), "Incomplete ERC")
            for s in erc["sheets"]:
                for v in s["violations"]:
                    issue("ERC", v["type"])
            if any(i["key"] in {"no_connect_connected", "pin_to_pin", "pin_not_connected"}
                   for i in erc["ignored_checks"]):
                issue("ERC", "DISABLED_CHECK")
    if graph.get("variant", "JAO_64GB") != "JAO_64GB":
        issue("U1", "VARIANT_MIX")
    for key in set(assignments)-policy.keys():
        issue(key, "UNKNOWN_POSITION")
    for name, nodes in nets.items():
        require(name.strip() and isinstance(nodes, list) and nodes, "invalid net")
        if name.rsplit("/", 1)[-1].upper() == "SYS_VIN_SV":
            issue(name, "INDUSTRIAL_SUPPLY")
        for n in nodes:
            ref, pin = n["ref"], n["pin"]
            if pin in index[ref]:
                issue(ref+"."+pin, "DUPLICATE_TERMINAL")
            index[ref][pin] = name
            if ref != "U1":
                if ref not in parts:
                    issue(ref, "UNKNOWN_COMPONENT")
                continue
            if pin not in policy:
                issue(pin, "UNKNOWN_POSITION")
                continue
            seen.add(pin)
            p = policy[pin]
            declared = n.get("type", "").split("+")[0]
            if declared and declared != p["reviewed_candidate_type"]:
                issue(pin, "TYPE_OVERRIDE")
            if not declared and not synthetic:
                unknown.add(pin+":MISSING_PIN_TYPE")
            if n.get("function") and n["function"] != p["module_signal_name"]:
                issue(pin, "PIN_FUNCTION_OVERRIDE")
            # KiCad emits standalone unconnected terminals as singleton nets.
            if len(nodes) == 1 and name.startswith("unconnected-(U1-") and name.endswith("-Pad"+pin+")"):
                continue
            module[pin] = name
            if "+no_connect" in n.get("type", ""):
                issue(pin, "MARKER_ON_NET")
    if not synthetic:
        for k in set(policy)-seen:
            issue(k, "MISSING_TERMINAL")

    def peers(k):
        return [n for n in nets.get(module.get(k), []) if (n["ref"], n["pin"]) != ("U1", k)]

    def check_strap(k):
        net = module.get(k)
        if not net:
            issue(k, "FLOATING_STRAP")
            return
        if net == "GND" or any(n["ref"] == "U1" and policy.get(n["pin"], {}).get("module_signal_name") == "GND"
                               for n in peers(k)):
            issue(k, "GROUND_BYPASS")
        if net in RAILS or net == "SYS_VIN_SV":
            issue(k, "STRAP_SIGNAL")
        if len(peers(k)) != 1:
            issue(k, "STRAP_BRANCH" if peers(k) else "MISSING_RESISTOR")
            return
        other = peers(k)[0]
        ref, pin = other["ref"], other["pin"]
        part = parts.get(ref, {})
        if part.get("kind") != "RESISTOR" or part.get("fitted") is not True:
            issue(k, "MISSING_RESISTOR")
            return
        if not re.fullmatch(r"(?:0+(?:\.0+)?\s*(?:r|Ω|ohms?)?|0+r0+)", str(part.get("value", "")).strip(), re.I):
            issue(k, "RESISTANCE")
        if set(index[ref]) != {"1", "2"}:
            issue(k, "RESISTOR_TERMINALS")
        elif index[ref]["2" if pin == "1" else "1"] != "GND" or len(nets.get("GND", [])) < 2:
            issue(k, "MISSING_GROUND_PATH")

    for k, p in policy.items():
        rules = set(p["connection_policy"].split())
        net, info = module.get(k), assignments.get(k, {})
        require(isinstance(info, dict), "invalid assignment")
        used = bool(net or set(info)-{"evidence"})
        if set(info)-FIELDS:
            issue(k, "UNKNOWN_PROPERTY")
        if not p["source_reference"] or "evidence" in info and not info["evidence"]:
            unknown.add(k+":MISSING_EVIDENCE")
        if p["connection_eligibility"] != "DENIED" or p["hardware_release"] != "DENIED":
            issue(k, "UNREVIEWED_RELEASE")
        if used and not synthetic:
            issue(k, "CONNECTION_NOT_RELEASED")
        if info.get("approval", p["approval_status"]) != p["approval_status"] or info.get("eligibility", "DENIED") != "DENIED":
            issue(k, "UNAUTHORIZED_APPROVAL")
        if info.get("type", p["reviewed_candidate_type"]) != p["reviewed_candidate_type"]:
            issue(k, "TYPE_OVERRIDE")
        if info.get("direction", p["electrical_direction"]) != p["electrical_direction"]:
            issue(k, "DIRECTION_OVERRIDE")
        if info.get("voltage_domain", p["voltage_domain"]) != p["voltage_domain"]:
            issue(k, "WRONG_DOMAIN")
        if info.get("legacy_alias") or (info.get("function") and info["function"] == p["legacy_signal_name"]
                                        and p["isolation"] == "LEGACY_OPEN"):
            issue(k, "LEGACY_PROMOTION")
        if any(info.get(f) for f in ("function", "role", "mode", "pinmux", "firmware")):
            issue(k, "UNSUPPORTED_SELECTION")
        if "QUARANTINE" in rules and used:
            issue(k, "PINMUX_QUARANTINE")
        if "ELECTRICAL_BLOCKED" in rules and used:
            issue(k, "BLOCKED_USE")
        if "MUST_REMAIN_UNCONNECTED" in rules and used:
            issue(k, "RESERVED_USE")
        path = p.get("path")
        if used and "REVIEW_HOLD" in rules and not path and k not in ("A3", "L63"):
            issue(k, "REVIEW_NOT_RELEASED")
        if path:
            if path["path"] == "SERIES_ONLY":
                check_strap(k)
            elif not net or net != path["destination"] or not peers(k):
                issue(k, "MISSING_RETURN" if path["destination"] == "GND" else "MISSING_SUPPLY")
            elif all(n["ref"] == "U1" for n in peers(k)):
                issue(k, "MODULE_ONLY_RAIL")
        if not path and k not in ("A3", "L63") and net:
            issue(k, "UNQUALIFIED_NET")
        if k in ("A3", "L63") and info.get("drive") not in (None, "HIGH_Z"):
            issue(k, "LOOP_DRIVE")
        if k == "L55" and any(parts.get(n["ref"], {}).get("kind") == "RESISTOR"
                               and any(t in RAILS for t in index[n["ref"]].values()) for n in peers(k)):
            issue(k, "ADDITIONAL_PULLUP")
        if k == "L55" and (info.get("drive") not in (None, "LOW", "HIGH_Z") or net in RAILS or
                           any(n.get("type", "").split("+")[0] in DRIVERS for n in peers(k))):
            issue(k, "ACTIVE_HIGH")
        if k == "D37":
            if info.get("source") in ("RECHARGEABLE", "SUPERCAPACITOR"):
                issue(k, "RTC_SOURCE")
            if "range_v" in info:
                lo, hi = info["range_v"]
                if not 1.85 <= lo <= hi <= 5.5:
                    issue(k, "RTC_RANGE")
    if "A3" in module or "L63" in module:
        a, b = module.get("A3"), module.get("L63")
        if a == b:
            issue("A3/L63", "LOOP_BYPASS")
        if a != "GND" or not b or b in RAILS or not peers("A3") or len(peers("L63")) != 1:
            issue("A3/L63", "LOOP_TOPOLOGY")
        elif parts.get(peers("L63")[0]["ref"], {}).get("kind") != "SWITCH":
            issue("A3/L63", "LOOP_LOAD")
        if any(n.get("type", "").split("+")[0] in DRIVERS for n in peers("L63")) or any(
                n.get("type", "").split("+")[0] in DRIVERS-{"power_out"} for n in peers("A3")):
            issue("A3/L63", "LOOP_DRIVE")
    result = "FAIL" if errors else "INSUFFICIENT_EVIDENCE" if unknown else "SYNTHETIC_PASS"
    return dict(result=result, errors=[dict(position=k, rule=c) for k, c in sorted(errors)],
                unavailable=sorted(unknown), electrical_design_verified=False)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--policy", type=Path, required=True)
    sources = cli.add_mutually_exclusive_group()
    sources.add_argument("--xml", type=Path)
    sources.add_argument("--fixture", type=Path, help="Synthetic JSON with scope and graph. No release")
    cli.add_argument("--erc", type=Path)
    cli.add_argument("--metadata", type=Path, help="JSON containing variant and assignments")
    args = cli.parse_args()
    policy = policies(args.policy)
    graph = read_xml(args.xml) if args.xml else None
    if args.fixture:
        require(not args.erc and not args.metadata, "fixture is self-contained")
        fixture = json.loads(args.fixture.read_text())
        graph = fixture["graph"]
        policy = {k: policy[k] for k in fixture["scope"]}
    if args.metadata:
        metadata = json.loads(args.metadata.read_text())
        require(graph is not None and set(metadata) <= {"variant", "assignments"}, "metadata")
        graph.update(metadata)
    result = audit(policy, graph, synthetic=bool(args.fixture),
                   erc=json.loads(args.erc.read_text()) if args.erc else None)
    print(json.dumps(result, indent=2))
    raise SystemExit(1 if result["errors"] else 0 if result["result"] == "SYNTHETIC_PASS" else 2)
