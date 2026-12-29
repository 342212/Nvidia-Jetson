"""Run negative controls on disposable in-memory copies, never on source files."""

import copy
from validate_connector_geometry import external, inspect_layers, inspect_pads, validate
from check_connector_clearances import circles
from connector_geometry import inputs, need, records, table, check, matrix, mm


def exercise(args):
    validate(args)
    g = args.out / "mechanical/connector/geometry"
    ref = external(args)
    base = records(g / "pad_geometry.csv")
    layers = records(g / "pad_layers.csv")
    results = []

    def reject(name, func, reason):
        try:
            func()
        except ValueError as e:
            need(str(e).startswith(reason), name + " incorrect rejection " + str(e))
            results.append((name, reason, "REJECTED"))
        else:
            raise AssertionError("Accepted " + name)

    def mutate(name, reason, index=0, **kw):
        rows = copy.deepcopy(base)
        rows[index].update(kw)
        reject(name, lambda: inspect_pads(rows, ref), reason)

    reject("missing pad", lambda: inspect_pads(base[1:], ref), "missing")
    mutate("duplicate identifier", "duplicate ID", pad_number="A4")
    mutate("duplicate site", "duplicate coordinate", x_local_nm=base[1]["x_local_nm"])
    mutate("unexpected identifier", "unexpected", pad_number="I21")
    mutate("occupied void", "occupied", pad_number="L65")
    for name, k, field, delta, reason in [
        ("incorrect pitch", "C13", "x", -400000, "position"),
        ("stagger removed", "D1", "x", -200000, "position"),
        ("row displacement", "B3", "y", 100000, "position"),
        ("incorrect units", "A3", "x", 28471500, "off reference grid"),
        ("rounded center", "A3", "y", 1, "off reference grid"),
    ]:
        rows = copy.deepcopy(base)
        for p in rows:
            if p["pad_number"] == k or (
                name in ("row displacement", "stagger removed")
                and p["logical_row"] == k[0]
            ):
                v = int(p[field + "_local_nm"]) + delta
                p[field + "_local_nm"] = str(v)
                p[field + "_local_mm"] = mm(v)
        reject(name, lambda: inspect_pads(rows, ref), reason)
    mutate("copper size", "copper", copper_diameter_nm="490000")
    mutate(
        "mask population",
        "mask membership",
        mask_opening_nm="550000",
        mask_expansion_nm="25000",
    )
    mutate("paste size", "paste", paste_opening_nm="450000")
    for name, a, b, t in [
        ("horizontal reflection", -1, 1, 0),
        ("vertical reflection", 1, -1, 0),
        ("half turn", -1, -1, 0),
        ("origin translation", 1, 1, 200000),
    ]:
        rows = copy.deepcopy(base)
        for r in rows:
            for axis, factor in [("x", a), ("y", b)]:
                v = int(r[axis + "_local_nm"]) * factor + t
                r[axis + "_local_nm"] = str(v)
                r[axis + "_local_mm"] = mm(v)
        reject(name, lambda: inspect_pads(rows, ref), "position")
    rows = copy.deepcopy(base)
    rows[0]["pad_number"], rows[1]["pad_number"] = "A4", "A3"
    reject("swapped numbers", lambda: inspect_pads(rows, ref), "identity")
    for field, label in [
        ("copper_diameter_nm", "copper"),
        ("mask_opening_nm", "mask"),
        ("paste_opening_nm", "paste"),
    ]:
        rows = copy.deepcopy(base)
        rows[0][field] = "1500000"
        reject(label + " overlap", lambda: circles(rows), label + " overlap")
    reject(
        "unexpected reference region",
        lambda: inspect_layers(base, layers + [dict(layers[0], layer="pour")]),
        "unexpected",
    )
    mutate("incorrect supplier ID", "Molex mapping", manufacturer_contact_id="A3")
    mutate("unit conversion in mm", "mm conversion", x_local_mm="-0.028500")
    rows = copy.deepcopy(base)
    alt = next(r for r in rows if r["mask_opening_nm"] == "550000")
    for field in ("mask_opening_nm", "mask_expansion_nm"):
        rows[0][field], alt[field] = alt[field], rows[0][field]
    reject(
        "exchanged population membership",
        lambda: inspect_pads(rows, ref),
        "mask membership",
    )
    mutate(
        "electrical release", "electrical restriction", electrical_restriction="ALLOW"
    )
    for name, m in [("scale", matrix(a=2)), ("shear", matrix(b=1))]:
        reject(name, lambda: check(m), "Scale or shear")
    (args.out / "analysis").mkdir(exist_ok=True)
    table(args.out / "analysis/mutations.csv", "case expected_reason result", results)
    print(len(results), "mutations rejected")


if __name__ == "__main__":
    exercise(inputs(__doc__))
