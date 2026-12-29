"""C03-C exact readback. Use KiCad 10.0.9 Python with the frozen C02-C.1 library."""

import argparse, hashlib, json, math, sys
from collections import Counter
from pathlib import Path
import pcbnew as k
from validate_kicad_structure import read_tree, fields, value, one
from check_connector_clearances import circles
from connector_geometry import ROOT, records, read, need, nm, sha, dump, table, VOID

N = "ORION-Footprint-Inspection"
P = "Molex_203456-0003_699P_PREVIEW"
L = "ORION_PRIVATE_FOOTPRINT"
V = "20260206"
OFFSET = (100000000, 75000000)
HASH = read(ROOT / "validation/C03B_geometry_summary.json")["sha256"][
    "geometry_manifest.json"
]
SYMBOL = "dad1c7372ffdd9c3517a6372ae066b739e8a7b450471cd79f38be52bc9c2024b"


def model(g):
    m = g / "geometry_manifest.json"
    need(sha(m) == HASH, "manifest")
    for name, h in read(m)["files_sha256"].items():
        need(sha(g / name) == h, "ledger " + name)
    return {
        r["pad_number"]: (
            int(r["x_local_nm"]),
            int(r["y_local_nm"]),
            int(r["copper_diameter_nm"]),
            int(r["mask_opening_nm"]),
            int(r["paste_opening_nm"]),
        )
        for r in records(g / "pad_geometry.csv")
    }


def exact(tree, key):
    a = one(tree, key)[1:]
    need(
        len(a) == 2 or (key == "at" and len(a) == 3 and nm(a[2]) == 0),
        "rotation or tuple",
    )
    return tuple(map(nm, a[:2]))


def paths(out):
    return out / (N + ".pretty") / (P + ".kicad_mod"), out / (N + ".kicad_pcb")


def library(out):
    need(not out.resolve().is_relative_to(ROOT), "private project only")
    t = read_tree(out / "fp-lib-table", "fp_lib_table", "7")
    lib = one(t, "lib")
    need(
        value(lib, "type") == "KiCad"
        and value(lib, "name") == L
        and value(lib, "uri") == "$" + "{KIPRJMOD}/" + N + ".pretty",
        "project registration",
    )
    return (out / (N + ".pretty")).resolve()


def normalized(t):
    if not isinstance(t, list):
        return t
    return [normalized(i) for i in t if not isinstance(i, list) or i[0] != "uuid"]


def unpack(fp, placed=False):
    need(
        fp[1] == (L + ":" if placed else "") + P and value(fp, "layer") == "F.Cu",
        "identity or side",
    )
    need((exact(fp, "at") == OFFSET if placed else not fields(fp, "at")), "placement")
    need(
        set(one(fp, "attr")[1:])
        == set("smd board_only exclude_from_pos_files exclude_from_bom dnp".split()),
        "exclusions",
    )
    props = {x[1]: x[2] for x in fields(fp, "property")}
    need(
        props["Reference"] == "J3"
        and props["Geometry SHA256"] == HASH
        and props["Manufacturer"] == "Molex"
        and props["Reference MPN"] == "203456-0003"
        and props["Purpose"] == "GEOMETRY INSPECTION ONLY"
        and props["Qualification"] == "NOT PRODUCTION APPROVED",
        "metadata",
    )
    need(
        all(
            x[0]
            in "at uuid version generator generator_version layer descr tags attr property embedded_fonts duplicate_pad_numbers_are_jumpers fp_text fp_line pad".split()
            for x in fp[2:]
        ),
        "extra feature",
    )
    lines, texts = fields(fp, "fp_line"), fields(fp, "fp_text")
    need(
        len(lines) == 12
        and all(value(x, "layer") == "Dwgs.User" for x in lines + texts),
        "mechanical graphics",
    )
    need(
        len(texts) == 6 and any("NOT FOR FABRICATION" in x[2] for x in texts), "warning"
    )
    pads = {}
    for p in fields(fp, "pad"):
        key = p[1]
        need(key not in pads, "duplicate ID")
        need(p[2:4] == ["smd", "circle"], "technology")
        need(not fields(p, "net"), "electrical net")
        need(
            Counter(x[0] for x in p[4:])
            == Counter(
                "at size layers solder_mask_margin solder_paste_margin solder_paste_margin_ratio uuid".split()
            ),
            "extra pad feature",
        )
        need(sorted(one(p, "layers")[1:]) == ["F.Cu", "F.Mask", "F.Paste"], "layers")
        d, h = exact(p, "size")
        need(
            d == h and nm(value(p, "solder_paste_margin_ratio")) == 0,
            "size or paste ratio",
        )
        pads[key] = (
            *exact(p, "at"),
            d,
            d + 2 * nm(value(p, "solder_mask_margin")),
            d + 2 * nm(value(p, "solder_paste_margin")),
        )
    return pads


def raw(out):
    mod, pcb = paths(out)
    library(out)
    a = read_tree(mod, "footprint", V)
    b = read_tree(pcb, "kicad_pcb", V)
    need(
        all(
            x[0]
            in "version generator generator_version general paper layers setup footprint embedded_fonts net".split()
            for x in b[1:]
        ),
        "board feature",
    )
    need(all(n[1:] == ["0", ""] for n in fields(b, "net")), "board net")
    return a, one(b, "footprint")


def native(fp, placed):
    offset = OFFSET if placed else (0, 0)
    need(
        (fp.GetPosition().x, fp.GetPosition().y) == offset
        and fp.GetLayer() == k.F_Cu
        and fp.GetOrientationDegrees() == 0,
        "native registration",
    )
    pads = {}
    for pad in fp.Pads():
        key = pad.GetNumber()
        need(key not in pads and pad.GetParent() == fp, "native ownership")
        need(
            pad.GetAttribute() == k.PAD_ATTRIB_SMD
            and pad.GetShape() == k.PAD_SHAPE_CIRCLE
            and pad.GetOrientationDegrees() == 0,
            "native pad",
        )
        need(
            set(pad.GetLayerSet().Seq()) == {k.F_Cu, k.F_Mask, k.F_Paste},
            "native layers",
        )
        drill = pad.GetDrillSize()
        need(drill.x == drill.y == pad.GetNetCode() == 0, "native drill or net")
        pos = pad.GetPosition()
        d = pad.GetSize()
        paste = pad.GetSolderPasteMargin(k.F_Paste)
        mask = pad.GetSolderMaskExpansion(k.F_Mask)
        need(
            d.x == d.y
            and paste.x == paste.y == 0
            and pad.GetLocalSolderMaskMargin() == mask
            and pad.GetLocalSolderPasteMargin() == 0
            and pad.GetLocalSolderPasteMarginRatio() == 0,
            "effective margins",
        )
        pads[key] = (
            pos.x - offset[0],
            pos.y - offset[1],
            d.x,
            d.x + 2 * mask,
            d.x + 2 * paste.x,
        )
    return pads


def compare(name, actual, ref):
    delta = []
    for key in sorted(ref.keys() & actual.keys()):
        delta.append([name, key, *[v - u for v, u in zip(actual[key], ref[key])]])
    dx = [abs(r[2]) for r in delta]
    dy = [abs(r[3]) for r in delta]
    r2 = [x * x + y * y for x, y in zip(dx, dy)]
    missing = len(ref.keys() - actual.keys())
    extra = len(actual.keys() - ref.keys())
    wrong = sum(bool(d) for d in r2)
    need(
        not (missing or extra or wrong) and all(not any(r[4:]) for r in delta),
        name + " geometry",
    )
    return (
        dict(
            source=name,
            count=len(delta),
            missing=missing,
            extra=extra,
            wrong_site=wrong,
            max_x_nm=max(dx),
            max_y_nm=max(dy),
            max_radial_nm=math.sqrt(max(r2)),
            rms_nm=math.sqrt(sum(r2) / len(r2)),
        ),
        delta,
    )


def orientation(pads, g):
    results = []
    landmarks = records(g / "orientation_landmarks.csv")
    for m in (1, -1):
        for c, s in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
            score = 0
            for p in landmarks:
                x, y = pads[p["nvidia_id"]][:2]
                score += (c * x - s * m * y, s * x + c * m * y) == (
                    int(p["board_x_nm"]) - 39500000,
                    71565000 - int(p["board_y_nm"]),
                )
            results.append(score)
    need(results[0] == len(landmarks) and max(results[1:]) < results[0], "orientation")
    return results


def run(out, g, sym):
    need(k.GetBuildVersion().split("+")[0] == "10.0.9", "bindings")
    ref = model(g)
    mod, pcb = paths(out)
    a, b = raw(out)
    f = k.FootprintLoad(str(library(out)), P)
    board = k.LoadBoard(str(pcb))
    (placed,) = board.GetFootprints()
    views = {
        "library": unpack(a),
        "board": unpack(b, True),
        "library_reload": native(f, False),
        "board_reload": native(placed, True),
    }
    rows = []
    stats = []
    for name, pads in views.items():
        summary, delta = compare(name, pads, ref)
        rows.extend(delta)
        stats.append(summary)
    need(sha(sym) == SYMBOL, "C02-C.1 library")
    symbol = one(read_tree(sym, "kicad_symbol_lib", "20251024"), "symbol")
    pins = [
        value(pin, "number")
        for u in fields(symbol, "symbol")
        for pin in fields(u, "pin")
    ]
    need(Counter(pins) == Counter(pads.keys()), "symbol inventory")
    reserved = {
        r["pad_number"]
        for r in records(g / "pad_geometry.csv")
        if r["electrical_restriction"] == "RESERVED_HOLD"
    }
    need(reserved <= pads.keys() and not VOID.intersection(pads), "occupied sites")
    data = [
        dict(
            zip(
                "pad_number x_local_nm y_local_nm copper_diameter_nm mask_opening_nm paste_opening_nm".split(),
                (key, *pads[key]),
            )
        )
        for key in ref
    ]
    gaps, near, _ = circles(data)
    masks = Counter(p[3] for p in pads.values())
    n = len(pads)
    metrics = dict(
        comparisons=stats,
        unique_symbol_ids=len(set(pins)),
        reserved=len(reserved),
        voids=len(VOID),
        layer_records=len(records(g / "pad_layers.csv")),
        transforms=len(read(g / "transformation_matrices.json")),
        pair_count=n * (n - 1) // 2,
        minima_nm={k: int(r["min_nm"]) for k, r in gaps.items()},
        mask_nm=dict(masks),
        landmark_scores=orientation(pads, g),
        native_semantic_hash=hashlib.sha256(
            json.dumps(normalized([a, b])).encode()
        ).hexdigest(),
    )
    v = out / "validation"
    table(
        v / "readback.csv", "source id dx_nm dy_nm dcopper_nm dmask_nm dpaste_nm", rows
    )
    dump(v / "readback.json", metrics)
    print(metrics)
    return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ["project", "geometry", "symbol"]:
        parser.add_argument("--" + arg, type=Path, required=True)
    args = parser.parse_args()
    run(args.project, args.geometry, args.symbol)
