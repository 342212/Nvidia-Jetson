"""Resolve each sheet occurrence and instantiate library pins without opening KiCad."""
import hashlib
from collections import Counter
from pathlib import Path

from validate_kicad_structure import fields, one, read_tree, value
from .coordinate_transform import endpoint, point

GRAPHICS = set("text text_box polyline rectangle arc circle bezier image".split())
ROOT_TAGS = GRAPHICS | set("""version generator generator_version uuid paper title_block lib_symbols
    sheet sheet_instances symbol symbol_instances wire junction no_connect label global_label
    hierarchical_label bus bus_entry bus_alias group embedded_fonts embedded_files
    sheet_instances_intentionally_blank""".split())
OBJECTS = {"junction", "no_connect", "label", "global_label", "hierarchical_label", "bus_entry"}
SYMBOL_FIELDS = set("""symbol property power pin_names pin_numbers in_bom on_board
    exclude_from_sim embedded_fonts embedded_files units_locked extends""".split())


def unknown_fields(item, known):
    return sorted({x[0] for x in item if isinstance(x, list)} - known)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def opt(obj, key, fallback=""):
    return value(obj, key) if fields(obj, key) else fallback


def props(obj):
    items = fields(obj, "property")
    result = {p[1]: p[2] for p in items}
    if len(result) != len(items):
        raise ValueError("Duplicate property")
    return result


def definitions(symbol):
    pins = []
    for group in fields(symbol, "symbol"):
        _, unit, style = group[1].rsplit("_", 2)
        for p in fields(group, "pin"):
            at = one(p, "at")
            pins.append(dict(unit=int(unit), style=int(style), number=value(p, "number"),
                             name=value(p, "name"), type=p[1], local=point(at),
                             hidden=opt(p, "hide") == "yes" or "hide" in p,
                             alternates=sorted(tuple(a[1:]) for a in fields(p, "alternate"))))
    return pins


def diagnostic(obj, rule, detail, fix, category="violation", related=()):
    keys = ("file", "uuid", "sheet", "ref", "unit", "number", "type", "xy", "symbol_uuid")
    return dict({k: obj.get(k) for k in keys}, rule=rule, description=detail, correction=fix,
                category=category, connected=sorted(related))


def instance(obj, sheet, project):
    return [p for i in fields(obj, "instances") for group in fields(i, "project")
            if group[1] == project for p in fields(group, "path") if p[1] == sheet]


def read(root, project=None):
    root = Path(root).resolve()
    name = Path(project or root).stem
    model = dict(files={}, sheets=[], symbols=[], objects=[], findings=[], libraries={})
    cache = {}
    ids = set()

    def limit(obj, what):
        model["findings"].append(diagnostic(obj, "UNSUPPORTED_FEATURE", what,
                                            "Resolve semantics before relying on connectivity", "unsupported"))

    def add(obj):
        if obj["id"] in ids:
            raise ValueError("Duplicate object UUID at "+obj["id"])
        ids.add(obj["id"])
        model["objects"].append(obj)

    def walk(path, parent, ancestors):
        path = path.resolve()
        if path in ancestors or not path.is_relative_to(root.parent):
            raise ValueError("Recursive or external sheet: "+str(path))
        if path not in cache:
            cache[path] = read_tree(path, "kicad_sch", "20260306")
        tree = cache[path]
        file = path.relative_to(root.parent).as_posix()
        model["files"][file] = sha(path)
        sheet = parent or "/"+value(tree, "uuid")
        context = dict(file=file, sheet=sheet, uuid=value(tree, "uuid"))
        if any(s["sheet"] == sheet for s in model["sheets"]):
            raise ValueError("Duplicate sheet instance")
        model["sheets"].append(context)
        libs = {s[1]: s for s in fields(one(tree, "lib_symbols"), "symbol")}
        if len(libs) != len(fields(one(tree, "lib_symbols"), "symbol")):
            raise ValueError("Duplicate embedded symbol")
        for item in tree[1:]:
            if not isinstance(item, list):
                raise ValueError("Unexpected schematic token")
            kind = item[0]
            uuid = opt(item, "uuid", context["uuid"])
            base = dict(file=file, sheet=sheet, uuid=uuid, id=sheet+"#"+uuid, kind=kind)
            if kind not in ROOT_TAGS or kind in ("bus_entry", "bus", "bus_alias"):
                limit(base, kind)
            if kind in OBJECTS:
                obj = dict(base, xy=point(one(item, "at")))
                if kind.endswith("label"):
                    obj["name"] = item[1]
                    if any(c in item[1] for c in ("[", "{", "${")):
                        limit(base, "Bus or interpolated label")
                add(obj)
            elif kind in ("wire", "bus"):
                for tag in unknown_fields(item, {"pts", "stroke", "uuid"}):
                    limit(base, "Unknown segment field "+tag)
                if unknown_fields(one(item, "pts"), {"xy"}):
                    limit(base, "Unknown segment geometry")
                points = [point(x) for x in fields(one(item, "pts"), "xy")]
                if len(points) != 2 or points[0] == points[1]:
                    raise ValueError("Invalid segment "+base["id"])
                add(dict(base, xy=points[0], end=points[1]))
            elif kind == "sheet":
                child = sheet+"/"+uuid
                info = props(item)
                paths = instance(item, sheet, name)
                if len(paths) != 1:
                    limit(base, "Missing or ambiguous sheet instance")
                context.setdefault("children", []).append(dict(uuid=uuid, path=child,
                    name=info["Sheetname"], file=info["Sheetfile"], page=opt(paths[0], "page") if paths else None))
                for pin in fields(item, "pin"):
                    pid = value(pin, "uuid")
                    add(dict(base, kind="sheet_pin", uuid=pid, id=sheet+"#"+pid, child=child,
                             name=pin[1], type=pin[2], xy=point(one(pin, "at"))))
                walk(path.parent/info["Sheetfile"], child, ancestors | {path})
            elif kind == "symbol":
                lib = value(item, "lib_id")
                key = opt(item, "lib_name", lib)
                local = libs.get(key)
                paths = instance(item, sheet, name)
                info = props(item)
                unit = int(opt(item, "unit", 1))
                ref = info.get("Reference", "?")
                if len(paths) == 1:
                    ref = value(paths[0], "reference")
                    if int(opt(paths[0], "unit", unit)) != unit:
                        limit(base, "Instance unit conflict")
                else:
                    limit(base, "Missing or ambiguous symbol instance")
                at = one(item, "at")
                origin = point(at)
                rot, mirror = int(at[3]), opt(item, "mirror")
                sym = dict(base, ref=ref, unit=unit, lib=lib, properties=info, xy=origin,
                           rotation=rot, mirror=mirror, dnp=opt(item, "dnp") == "yes")
                model["symbols"].append(sym)
                if sym["id"] in ids or unit < 1:
                    raise ValueError("Invalid unit or duplicated symbol UUID")
                ids.add(sym["id"])
                known = set("""lib_id lib_name at mirror unit convert body_style exclude_from_sim
                    in_bom on_board dnp fields_autoplaced uuid property pin instances
                    exclude_from_erc excluded_from_erc exclude_from_bom""".split())
                for tag in sorted({x[0] for x in item if isinstance(x, list)} - known):
                    limit(sym, "Unknown instance field "+tag)
                if local is None:
                    limit(sym, "Missing embedded definition "+key)
                    continue
                for tag in unknown_fields(local, SYMBOL_FIELDS):
                    limit(sym, "Unknown embedded symbol field "+tag)
                if ref.endswith("?") or fields(local, "extends") or fields(item, "convert") or fields(item, "body_style"):
                    limit(sym, "Unannotated, inherited or alternate body")
                for tag in ("exclude_from_erc", "excluded_from_erc", "exclude_from_bom"):
                    if fields(item, tag) and one(item, tag)[1:] != ["no"]:
                        limit(sym, tag)
                for block in fields(local, "symbol"):
                    for tag in unknown_fields(block, GRAPHICS | {"pin", "unit_name"}):
                        limit(sym, "Unknown symbol unit field "+tag)
                    for pin in fields(block, "pin"):
                        keys = {x[0] for x in pin if isinstance(x, list)}
                        if keys - {"at", "length", "hide", "name", "number", "alternate", "uuid"}:
                            limit(sym, "Unknown pin field")
                definition = definitions(local)
                sym["definition"] = definition
                sym["power"] = bool(fields(local, "power"))
                if sym["power"] and (not info.get("Value") or "${" in info["Value"]):
                    limit(sym, "Missing or interpolated power reference")
                if fields(local, "pin") or not definition or any(p["style"] > 1 for p in definition):
                    limit(sym, "Unsupported pin layout or alternate body")
                active = [p for p in definition if p["unit"] in (0, unit) and p["style"] in (0, 1)]
                if not any(p["unit"] == unit for p in definition) and any(p["unit"] for p in definition):
                    model["findings"].append(diagnostic(sym, "UNIT_SELECTION", "Invalid unit", "Select the intended unit"))
                records = fields(item, "pin")
                if Counter(p[1] for p in records) != Counter(p["number"] for p in active):
                    model["findings"].append(diagnostic(sym, "PIN_MEMBERSHIP", "Instance and definition differ",
                                                         "Reconcile instance pins"))
                for index, pin in enumerate(active):
                    matches = [p for p in records if p[1] == pin["number"]]
                    rec = matches.pop(0) if matches else None
                    if rec:
                        records.remove(rec)
                    pid = value(rec, "uuid") if rec else uuid
                    alt = opt(rec, "alternate") if rec else ""
                    end = endpoint(origin, pin["local"], rot, mirror)
                    obj = dict(base, **pin, ref=ref, lib=lib, symbol_uuid=uuid, selected=alt)
                    obj.update(kind="pin", id=base["id"]+":"+str(index), uuid=pid, unit=unit, xy=end,
                               common=pin["unit"] == 0, power=sym["power"], value=info.get("Value", ""))
                    if rec:
                        if sheet+"#"+pid in ids:
                            raise ValueError("Duplicate pin UUID "+pid)
                        ids.add(sheet+"#"+pid)
                        if any(isinstance(a, list) and a[0] not in ("uuid", "alternate") for a in rec):
                            limit(obj, "Unknown instance pin field")
                    if alt:
                        obj["type"] = next((a[1] for a in pin["alternates"] if a[0] == alt), "unknown")
                    if obj["type"] not in {"passive", "input", "output", "bidirectional", "tri_state",
                            "open_collector", "open_emitter", "power_in", "power_out", "free",
                            "unspecified", "no_connect"}:
                        limit(obj, "Unknown electrical type")
                    if obj["hidden"] and obj["type"] in ("power_in", "power_out"):
                        limit(obj, "Implicit hidden supply")
                    if sym["power"] and any("local" in x for x in fields(local, "power")):
                        limit(obj, "Local power scope")
                    add(obj)
    walk(root, "", set())
    return model
