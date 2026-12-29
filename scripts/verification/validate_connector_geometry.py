"""Validate the isolated mathematical model against frozen external records."""

import sys
from pathlib import Path
from collections import Counter
from itertools import product
import jsonschema

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "generation"))
from connector_geometry import (
    A2_ZIP,
    A3_ZIP,
    DOC,
    PADS,
    ROWS,
    VOID,
    LANDMARKS,
    WARNING,
    need,
    apply,
    compose,
    inverse,
    inputs,
    mm,
    nm,
    read,
    records,
    sha,
    archived,
    matrix,
)


def external(args):
    rows = archived(args.a2 / A2_ZIP, "C03A2_contact_comparison.csv")
    return {r["J3"]: r for r in rows}


def inspect_pads(rows, ref, typed_schema=None):
    numbers = [r["pad_number"] for r in rows]
    need(len(numbers) == 699, "missing or extra physical pad")
    need(len(set(numbers)) == 699, "duplicate ID")
    need(not VOID.intersection(numbers), "occupied void")
    need(set(numbers) == ref.keys(), "unexpected contact")
    seen = set()
    for r in rows:
        need(list(r) == PADS, "unsupported pad field")
        x, y = int(r["x_local_nm"]), int(r["y_local_nm"])
        need((x, y) not in seen, "duplicate coordinate")
        seen.add((x, y))
    for r in rows:
        k = r["pad_number"]
        s = ref[k]
        need(
            k == r["nvidia_contact_id"] == r["logical_row"] + r["logical_column"],
            "identity " + k,
        )
        need(r["manufacturer_contact_id"] == s["Molex_carrier"], "Molex mapping " + k)
        x, y = int(r["x_local_nm"]), int(r["y_local_nm"])
        need(x % 1000 == y % 1000 == 0, "off reference grid " + k)
        need(
            (x, y) == (nm(s["X_mm"]) - 39500000, 71565000 - nm(s["Y_mm"])),
            "position " + k,
        )
        need(
            mm(x) == r["x_local_mm"] and mm(y) == r["y_local_mm"], "mm conversion " + k
        )
        need(
            nm(r["x_reference_mm"]) == nm(s["X_mm"])
            and nm(r["y_reference_mm"]) == nm(s["Y_mm"]),
            "board coordinate " + k,
        )
        need(int(r["copper_diameter_nm"]) == nm(s["Cu_mm"]) == 500000, "copper " + k)
        need(
            int(r["mask_opening_nm"]) == nm(s["Mask_RS274X_mm"]), "mask membership " + k
        )
        need(int(r["paste_opening_nm"]) == nm(s["Paste_mm"]) == 500000, "paste " + k)
        for layer in ("paste", "mask"):
            need(
                int(r[layer + "_expansion_nm"]) * 2
                == int(r[layer + "_opening_nm"]) - 500000,
                layer + " expansion " + k,
            )
        need(
            r["source_padstack"] == s["padstack"]
            and r["source_reference"] == "C03-A2/J3/" + k,
            "source " + k,
        )
        hold = (
            "RESERVED_HOLD" if s["commercial"] == "RSVD" else "NO_CONNECTION_AUTHORIZED"
        )
        need(r["electrical_restriction"] == hold, "electrical restriction " + k)
        if typed_schema:
            typed = {
                f: (
                    int(v)
                    if f.endswith("_nm") or f in ("logical_column", "rotation")
                    else v
                )
                for f, v in r.items()
            }
            typed_schema.validate(typed)
    need(
        Counter(r["mask_opening_nm"] for r in rows) == {"550000": 243, "600000": 456},
        "mask populations",
    )


def inspect_layers(rows, layers):
    expected = {}
    for p in rows:
        for layer, diam in [
            ("F.Cu", "copper_diameter_nm"),
            ("F.Mask", "mask_opening_nm"),
            ("F.Paste", "paste_opening_nm"),
        ]:
            expected[p["pad_number"], layer] = int(p[diam])
    roles = {
        "F.Cu": "positive_land",
        "F.Mask": "opening_not_material",
        "F.Paste": "stencil_opening",
    }
    for r in layers:
        layer = r["layer"]
        d = expected.pop((r["pad_number"], layer), None)
        need(
            d is not None and len(r) == 6,
            "unexpected or repeated isolated layer feature",
        )
        need(
            d == int(r["diameter_nm"])
            and r["shape"] == "circle"
            and r["polarity"] == roles[layer]
            and 2 * int(r["radial_margin_nm"]) == d - 500000,
            "layer geometry",
        )
    need(not expected, "missing layer")


def inspect_frames(g, rows):
    frames = read(g / "coordinate_systems.json")
    maps = read(g / "transformation_matrices.json")
    need(
        set(frames) == set("ABCDEGHU") | {"F_local", "F_board"} and len(maps) == 29,
        "frame set",
    )
    pts = {}
    for r in rows:
        x, y = nm(r["x_reference_mm"]), nm(r["y_reference_mm"])
        i, j = ROWS.index(r["logical_row"]), int(r["logical_column"]) - 1
        pts[r["pad_number"]] = dict(
            A=(j, i),
            B=(j, 10 - i),
            C=(x - 11000000, 78865000 - y),
            D=(x - 39500000, y - 71565000),
            E=(x, y),
            F_local=(x - 39500000, y - 71565000),
            F_board=(x, y),
            G=(x, y),
            H=(int(r["x_local_nm"]), int(r["y_local_nm"])),
            U=(x - 39500000, y - 71365000),
        )
    for key, t in maps.items():
        a, b = key.split("->")
        m = t["forward"]
        inv = t["inverse"]
        need(inverse(m) == inv and compose(inv, m) == matrix(), "matrix inverse " + key)
        det = m[0][0] * m[1][1] - m[0][1] * m[1][0]
        need(
            t["determinant"] == det and t["translation"] == [m[0][2], m[1][2]],
            "coefficients " + key,
        )
        for k, p in pts.items():
            need(
                apply(m, p[a]) == p[b] and apply(inv, p[b]) == p[a],
                "frame " + key + " " + k,
            )


def validate(args):
    g = args.out / "mechanical/connector/geometry"
    rows = records(g / "pad_geometry.csv")
    ref = external(args)
    inspect_pads(
        rows, ref, jsonschema.Draft202012Validator(read(DOC / "pad.schema.json"))
    )
    inspect_layers(rows, records(g / "pad_layers.csv"))
    inspect_frames(g, rows)
    voids = records(g / "void_positions.csv")
    need(
        len(voids) == 16
        and {p["id"] for p in voids if p["status"] == "PROBE_ONLY"} == VOID,
        "voids",
    )
    numbers = records(g / "pad_number_mapping.csv")
    need(len(numbers) == 699, "map count")
    for r, m in zip(rows, numbers):
        k = r["pad_number"]
        i, j = ROWS.index(k[0]), int(k[1:]) - 1
        need(
            list(m.values())
            == [k, k, ref[k]["Molex_carrier"], str(j), str(i), str(j), str(10 - i)],
            "number map " + k,
        )
    land = records(g / "orientation_landmarks.csv")
    need(
        len(land) == len(LANDMARKS)
        and {r["nvidia_id"] for r in land} == set(LANDMARKS),
        "landmarks",
    )
    for p in land:
        r = ref[p["nvidia_id"]]
        need(
            (int(p["board_x_nm"]), int(p["board_y_nm"]))
            == (nm(r["X_mm"]), nm(r["Y_mm"])),
            "landmark position",
        )
    manifest = read(g / "geometry_manifest.json")
    need(
        manifest["source_sha256"] == args.sources and manifest["status"] == WARNING,
        "input custody",
    )
    need(
        manifest["files_sha256"]
        == {f.name: sha(f) for f in g.iterdir() if f.name != "geometry_manifest.json"},
        "private model changed",
    )
    print(
        "PASS 699 pads, 2097 layer records, 16 voids, 29 frame pairs and archive provenance"
    )


if __name__ == "__main__":
    validate(inputs(__doc__))
