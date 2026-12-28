"""Join independently computed source, XML and ERC observations without voting."""
from collections import Counter, defaultdict
import json
from xml.etree import ElementTree as ET

from . import erc_evidence as evidence
from . import library_integrity, pin_policy_checker
from .connectivity_graph import connect
from .schematic_reader import diagnostic, read, sha


def unit_name(number):
    name = ""
    while number > 0:
        number, rem = divmod(number-1, 26)
        name = chr(65+rem)+name
    return name


def partitions(model, nodes):
    groups = []
    for group in model["nets"].values():
        pins = sorted({(p["ref"], p["number"]) for i in group
                       if (p := nodes[i])["kind"] == "pin" and not p["power"]})
        if pins:
            groups.append(pins)
    return sorted(groups)


def compare_xml(path, model, nodes):
    doc = ET.parse(path).getroot()
    if doc.tag != "export" or doc.find("nets") is None:
        raise ValueError("Require KiCad XML netlist")
    differences = []
    source, exported = Counter(), Counter()
    locations = defaultdict(set)
    values = {}
    stamps = defaultdict(Counter)
    root = model["sheets"][0]["sheet"]
    units, members = defaultdict(list), defaultdict(list)
    types = {}
    for s in model["symbols"]:
        if not s.get("power"):
            source[s["ref"], s["lib"], s["uuid"]] += 1
            location = s["sheet"].removeprefix(root)+"/"
            locations[s["ref"]].add(location)
            stamps[s["ref"], location][s["ref"], s["lib"], s["uuid"]] += 1
            values[s["ref"]] = s["properties"].get("Value", "")
    for p in nodes.values():
        if p["kind"] == "pin" and not p["power"]:
            units[p["ref"], unit_name(p["unit"])].append(p["number"])
            types[p["ref"], p["number"]] = p["type"]
    projections = []
    for c in doc.findall("components/comp"):
        ref = c.attrib["ref"]
        lib = c.find("libsource").attrib
        location = c.find("sheetpath").get("tstamps")
        if location not in locations[ref]:
            differences.append(ref+" sheet path")
        if c.findtext("value") != values.get(ref):
            differences.append(ref+" component value")
        component = Counter((ref, lib["lib"]+":"+lib["part"], uid)
                            for uid in c.findtext("tstamps", "").split())
        exported.update(component)
        if len(locations[ref]) > 1 and component and component == stamps[ref, location]:
            # Native XML can list every unit but only the UUIDs from one page.
            # Record the omitted pages separately and withhold verification.
            projections.append(ref)
        for u in c.findall("units/unit"):
            members[ref, u.attrib["name"]].extend(p.attrib["num"] for p in u.findall("pins/pin"))
    omitted_pages = Counter()
    for ref in projections:
        omitted_pages.update({k: v for k, v in (source-exported).items() if k[0] == ref})
    if source != exported + omitted_pages:
        differences.append("component identity or instance UUID")
    for key in sorted(units.keys() | members.keys()):
        if sorted(units[key]) != sorted(members[key]):
            differences.append(f"{key} unit or pin membership")
    nets, marked = [], []
    for net in doc.findall("nets/net"):
        group = []
        for n in net.findall("node"):
            key = (n.attrib["ref"], n.attrib["pin"])
            group.append(key)
            typ, *flags = n.get("pintype", "").split("+")
            if typ and typ != types.get(key):
                differences.append(f"{key} electrical type")
            if "no_connect" in flags:
                marked.append(key)
        if group:
            nets.append(sorted(group))
    nets.sort()
    original = model["source_nets"]
    # Only accept the specific projection that splits NC terminals and
    # preserves all other memberships and multiplicities.
    projection = []
    for group in original:
        rest = [k for k in group if types[k] != "no_connect"]
        if rest:
            projection.append(rest)
        projection.extend([k] for k in group if types[k] == "no_connect")
    split = original != nets and sorted(projection) == nets
    if original != nets and not split:
        differences.append("terminal partition")
    markers = Counter((p["ref"], p["number"]) for p in nodes.values()
                      if p["kind"] == "pin" and p["markers"] and not p["power"])
    omitted = sorted((markers-Counter(marked)).elements())
    if Counter(marked)-markers:
        differences.append("extra XML no-connect flag")
    if any((p["ref"], p["number"]) in omitted and not p["attached"] and p["type"] != "no_connect"
           for p in nodes.values() if p["kind"] == "pin"):
        differences.append("missing isolated marker flag")
    return dict(nets=nets, marked=sorted(marked), marker_omissions=omitted, differences=differences,
                omitted_unit_uuids=sorted(omitted_pages.elements()),
                nc_split=split, singletons=[g[0] for g in nets if len(g) == 1])


def verify(schematic, project=None, libraries=None, policy_path=None, netlist=None,
           erc_report=None, manifest=None, strict=False):
    if project and (project.resolve().parent != schematic.resolve().parent or project.stem != schematic.stem):
        raise ValueError("Expected matching project and root schematic")
    model = read(schematic, project)
    root = model["sheets"][0]
    policy = pin_policy_checker.load(policy_path)
    library_integrity.inspect(model, libraries or {}, policy)
    nodes = connect(model)
    pin_policy_checker.check(model, nodes, policy)
    model["source_nets"] = partitions(model, nodes)
    model["policy_scope"] = {ref: sorted(spec.get("pins", {}))
                             for ref, spec in sorted(policy.get("symbols", {}).items())}
    model["electrically_qualified"] = False
    classes = set()
    source = model["findings"][:]

    def flag(rule, message, category="missing"):
        classes.add(rule)
        model["findings"].append(diagnostic(root, rule, message,
            "Resolve the discrepancy and rerun with fresh independent evidence", category))

    base = schematic.resolve().parent
    inputs = dict(model["files"])
    paths = list((libraries or {}).values()) + [project, policy_path, base/"sym-lib-table"]
    for path in paths:
        if path and path.is_file():
            path = path.resolve()
            key = path.relative_to(base).as_posix() if path.is_relative_to(base) else path.name
            if key in inputs and sha(path) != inputs[key]:
                raise ValueError("Ambiguous input name "+key)
            inputs[key] = sha(path)
    model["inputs"] = inputs
    if netlist:
        xml = model["xml"] = compare_xml(netlist, model, nodes)
        if xml["nc_split"] or xml["marker_omissions"]:
            classes.add("EXPECTED_EXPORT_DIFFERENCE")
        if xml["omitted_unit_uuids"]:
            classes.add("EXPECTED_EXPORT_DIFFERENCE")
            flag("REVIEW_REQUIRED", "Cross-sheet component UUID coverage incomplete")
        if xml["differences"]:
            flag("NETLIST_ONLY_DISCREPANCY", ", ".join(xml["differences"]), "violation")
    setup = evidence.configuration(project) if project else None
    model["configuration"] = setup
    model["declared_configuration"] = policy.get("erc", {})
    model["pin_matrix"] = (setup or {}).get("erc", {}).get("pin_map", "KiCad defaults (not enumerated)")
    model["suppression_fields"] = [k for k in (setup or {}).get("erc", {}) if "excl" in k]
    model["disabled_rules"] = sorted(k for k,v in (setup or {}).get("erc", {}).get(
        "rule_severities", {}).items() if v == "ignore")
    model["config_sha256"] = evidence.fingerprint(setup) if project else None
    if project and (setup != policy.get("erc", {}) or model["disabled_rules"]):
        flag("ERC_CONFIGURATION_DIFFERENCE", "Project differs from declared ERC settings", "violation")
    if erc_report:
        report = json.loads(erc_report.read_text())
        info = model["erc"] = evidence.profile(report)
        info["violations"] = [dict(v, sheet=s["uuid_path"]) for s in report["sheets"] for v in s["violations"]]
        if (set(info["included"]) != {"error", "warning", "exclusion"} or info["excluded"] or
                {c["key"] for c in info["ignored"]} != evidence.DEFAULT_IGNORED):
            flag("ERC_CONFIGURATION_DIFFERENCE", "Check ignored rules, severity filters or exclusions", "violation")
        if (report["kicad_version"] != "10.0.9" or
                sorted(s["uuid_path"] for s in report["sheets"]) != sorted(s["sheet"] for s in model["sheets"])):
            flag("STALE_EVIDENCE", "ERC version or hierarchy mismatch")
        if info["violations"]:
            classes.add("REVIEW_REQUIRED")
        cited = {(v["sheet"], item["uuid"]) for v in info["violations"] if not v.get("excluded")
                 for item in v["items"]}
        model["uncited_source_rules"] = sorted({f["rule"] for f in source if f["category"] == "violation"
                and (f["sheet"], f["uuid"]) not in cited and (f["sheet"], f["symbol_uuid"]) not in cited})
        if model["uncited_source_rules"]:
            classes.add("SOURCE_ONLY_VIOLATION")
    if all((project, manifest, erc_report, netlist)):
        record = model["evidence"] = json.loads(manifest.read_text())
        problems = evidence.validate(record, inputs, schematic, project, erc_report, netlist, setup, report)
        if problems:
            flag("STALE_EVIDENCE", ", ".join(problems))
    elif strict or manifest or erc_report or netlist:
        flag("REVIEW_REQUIRED", "Need project, XML, ERC JSON and run manifest")
    if model["symbols"] and not policy_path:
        flag("REVIEW_REQUIRED", "No electrical policy supplied")
    if strict and (not policy_path or not model["symbols"]):
        flag("REVIEW_REQUIRED", "Strict evaluation requires explicit policy and populated schematic")
    categories = {f["category"] for f in model["findings"]}
    if "unsupported" in categories:
        classes.add("UNSUPPORTED_FEATURE")
    if not erc_report or not netlist or "missing" in categories or (source and not classes):
        classes.add("REVIEW_REQUIRED")
    model["classifications"] = sorted(classes or {"CONSISTENT"})
    model["exit"] = (3 if "unsupported" in categories else 4 if "missing" in categories else
                     1 if "violation" in categories or strict and model.get("erc", {}).get("violations") else 0)
    return model
