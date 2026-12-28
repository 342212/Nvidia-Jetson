"""Build source nets including physically attached NC pins omitted by exporters."""
from collections import defaultdict
from .schematic_reader import diagnostic


def contains(wire, point):
    x, y = point
    a, b = wire["xy"]
    c, d = wire["end"]
    return (x-a)*(d-b) == (y-b)*(c-a) and min(a,c) <= x <= max(a,c) and min(b,d) <= y <= max(b,d)


def connect(model):
    nodes = {n["id"]: n for n in model["objects"] if n["kind"] not in ("bus", "bus_entry")}
    parent = dict(zip(nodes, nodes))
    anchors, wires, labels = defaultdict(list), defaultdict(list), defaultdict(list)
    ports = defaultdict(set)
    segments = {}

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def join(group):
        if group:
            roots = {find(i) for i in group}
            root = min(roots)
            for i in roots:
                parent[i] = root

    for i, n in nodes.items():
        path, kind = n["sheet"], n["kind"]
        anchors[path, n["xy"]].append(i)
        if kind == "wire":
            key = path, tuple(sorted((n["xy"], n["end"])))
            if key in segments:
                model["findings"].append(diagnostic(n, "DUPLICATE_SEGMENT",
                    "Coincident conductors", "Keep one physical segment", "unsupported", [segments[key]]))
            segments[key] = i
            anchors[path, n["end"]].append(i)
            wires[path].append(i)
        if kind.endswith("label"):
            labels[path, n["name"]].append(i)
            if kind == "global_label":
                labels[None, n["name"]].append(i)
            if kind == "hierarchical_label":
                labels["port", path, n["name"]].append(i)
                ports[path, n["name"]].add(kind)
        if kind == "sheet_pin":
            labels["port", n["child"], n["name"]].append(i)
            ports[n["child"], n["name"]].add(kind)
        if kind == "pin" and n["common"]:
            labels["common", n["ref"], n["number"]].append(i)
        if kind == "pin" and n["power"]:
            labels[None, n["value"]].append(i)
        if kind == "pin" and n["hidden"] and n["type"] == "power_in":
            labels[None, n["name"]].append(i)
    for key, group in labels.items():
        join(group)
        if key[0] == "port" and len(key) == 3 and len(ports[key[1:]]) != 2:
            model["findings"].append(diagnostic(nodes[group[0]], "UNMATCHED_PORT", key[2],
                                                 "Check parent pin and child label", "unsupported"))
    for (path, xy), group in anchors.items():
        # Only actual anchors touch segment interiors. Two through segments alone
        # never create an anchor at their mathematical intersection.
        points = [i for i in group if nodes[i]["kind"] != "no_connect"]
        through = [i for i in wires[path] if i not in points and contains(nodes[i], xy)]
        if len(through) > 1 and not any(nodes[i]["kind"] == "junction" for i in points):
            model["findings"].append(diagnostic(nodes[group[0]], "AMBIGUOUS_CROSSING", str(xy),
                                                 "Inspect crossing with anchored object", "unsupported"))
        if through and not any(nodes[i]["kind"] == "junction" for i in points) and any(
                nodes[i]["kind"] in ("pin", "sheet_pin", "wire") for i in points):
            model["findings"].append(diagnostic(nodes[group[0]], "UNSPLIT_BRANCH", str(xy),
                "Split trunk or add junction before relying on branch", "unsupported", through))
            join(points)
        elif points:
            join(points+through)
        for i in set(group)-set(points):
            nodes[i]["attached"] = sorted(set(group+through)-{i})
    nets = defaultdict(list)
    for i, n in nodes.items():
        if n["kind"] != "no_connect":
            n["net"] = find(i)
            nets[n["net"]].append(i)
    # Different names at hierarchy boundaries can be intentional. Do not
    # silently pick a winner among competing net labels on one sheet.
    named = {}
    for obj in nodes.values():
        if obj["kind"] not in ("label", "global_label"):
            continue
        first = named.setdefault((obj["net"], obj["sheet"]), obj)
        if first["name"] != obj["name"]:
            model["findings"].append(diagnostic(obj, "CONFLICTING_LABELS",
                f'{first["name"]} and {obj["name"]}', "Resolve the conflicting net names",
                "unsupported", [first["id"]]))
    model["nets"] = {key: sorted(group) for key, group in sorted(nets.items())}
    return nodes
