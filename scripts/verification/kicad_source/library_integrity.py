"""Compare electrical signatures independently of presentation order and graphics."""
from collections import Counter
from pathlib import Path
from .schematic_reader import definitions, diagnostic, fields, read_tree, sha


def inspect(model, libraries, policy):
    catalog = {}
    for nickname, path in libraries.items():
        path = Path(path)
        lib = read_tree(path, "kicad_symbol_lib", "20251024")
        model["libraries"][nickname] = dict(file=path.name, sha256=sha(path))
        for symbol in fields(lib, "symbol"):
            key = nickname+":"+symbol[1]
            if key in catalog:
                raise ValueError("Duplicate library symbol "+key)
            catalog[key] = (definitions(symbol), bool(fields(symbol, "power")))
    seen = set()
    for sym in model["symbols"]:
        ref, unit = sym["ref"], sym["unit"]

        def issue(code, message, category="violation"):
            model["findings"].append(diagnostic(sym, code, message, "Compare with approved unit and library", category))

        if (ref, unit) in seen:
            issue("DUPLICATE_UNIT", "Reference and unit reused")
        seen.add((ref, unit))
        target = policy.get("symbols", {}).get(ref, {})
        if target.get("library", sym["lib"]) != sym["lib"]:
            issue("LIBRARY_SUBSTITUTION", "Unexpected library ID")
        if unit not in target.get("units", [unit]):
            issue("UNIT_SELECTION", "Unexpected selected unit")
        actual = sym.get("definition", [])
        if any(n > 1 for n in Counter(p["number"] for p in actual).values()):
            issue("DUPLICATE_NUMBER", "Duplicate physical number in definition")
        if sym["lib"] not in catalog:
            issue("UNKNOWN_BASELINE", "No approved baseline for "+sym["lib"], "missing")
            continue
        expected, power = catalog[sym["lib"]]
        if sym.get("power") != power:
            issue("POWER_SUBSTITUTION", "Power symbol status differs")
        a, b = ({p["number"]: p for p in pins} for pins in (actual, expected))
        if b.keys()-a.keys():
            issue("MISSING_CONTACT", str(sorted(b.keys()-a.keys())))
        if a.keys()-b.keys():
            issue("ADDITIONAL_CONTACT", str(sorted(a.keys()-b.keys())))
        for n in sorted(a.keys() & b.keys()):
            for key, rule in (("type", "TYPE_CHANGE"), ("local", "PIN_MOVED"), ("name", "PIN_RENAMED"),
                              ("hidden", "VISIBILITY_CHANGE"), ("unit", "UNIT_CHANGE"),
                              ("alternates", "ALTERNATE_CHANGE"), ("style", "STYLE_CHANGE")):
                if a[n][key] != b[n][key]:
                    issue(rule, "Pin "+n+" differs in "+key)
    for pin in model["objects"]:
        if pin["kind"] == "pin" and pin["selected"]:
            model["findings"].append(diagnostic(pin, "ALTERNATE_SELECTED", pin["selected"],
                                                 "Review alternate against authorized role"))
