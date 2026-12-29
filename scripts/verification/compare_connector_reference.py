"""Independent readback of J3 from source formats. No generator pattern used."""

import sys, io, re, zipfile, tarfile, math
from collections import Counter
from pathlib import Path
from decimal import Decimal
import fitz
import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "generation"))
from connector_geometry import (
    ROWS,
    VOID,
    inputs,
    records,
    table,
    need,
    dump,
    apply,
    matrix,
    inverse,
)
from validate_connector_geometry import validate


def convert(s):
    value = Decimal(s) * 1000000
    need(value == int(value), "unrepresentable coordinate")
    return int(value)


def xy(v):
    return tuple(map(convert, v[:2]))


def ascii_read(a):
    pins = {}
    mask = {}
    base = {}
    paste = {}
    with zipfile.ZipFile(a / "A.zip") as z, z.open(z.namelist()[0]) as raw:
        for line in io.TextIOWrapper(raw, encoding="latin1"):
            if "!J3!" not in line:
                continue
            v = line.split("!")
            if v[1] == "PACKAGE" and v[3] == "J3":
                need(v[4:6] == ["NO", "0.000"], "unexpected J3 rotation")
                origin = xy(v[6:])
            elif v[2] == "PACKAGE" and v[4] == "J3":
                if v[6] == "NV_SOLDERMASK_TOP" and v[8] == "ARC":
                    need(v[10:12] == v[12:14], "incomplete mask arc")
                    mask[xy(v[14:])] = 2 * convert(v[16])
                if v[5] == "PIN" and v[6] in ("TOP", "SOLDERMASK_TOP", "PASTEMASK_TOP"):
                    target = {
                        "TOP": pins,
                        "SOLDERMASK_TOP": base,
                        "PASTEMASK_TOP": paste,
                    }[v[6]]
                    need(
                        v[20] not in target and v[8] == "CIRCLE" and v[12] == v[13],
                        "ASCII pin",
                    )
                    target[v[20]] = (xy(v[10:]), convert(v[12]))
    need(
        origin == (39500000, 71565000)
        and len(mask) == len(pins) == len(base) == len(paste) == 699,
        "ASCII counts",
    )
    for k, (p, d) in pins.items():
        need(base[k] == (p, 600000) and paste[k][0] == p, "ASCII layer alignment")
    return {k: (*p, d, mask[p], paste[k][1]) for k, (p, d) in pins.items()}


def odb_read(a):
    with zipfile.ZipFile(a / "O.zip") as z, tarfile.open(
        fileobj=io.BytesIO(z.read("616-13737-1000-A05.tgz"))
    ) as job:

        def read(name):
            return (
                job.extractfile("142-13737-1000-a05/steps/cad/" + name)
                .read()
                .decode("latin1")
            )

        eda = read("eda/data")
        cmp = read("layers/comp_+_top/components").split("\nCMP ")[1].splitlines()
        layers = {f: read(f"layers/{f}/features") for f in ["top", "smt", "spt"]}
    need(
        "UNITS=MM" in eda and all("UNITS=MM" in t for t in layers.values()), "ODB units"
    )
    need(cmp[0].split()[3:6] == ["0.0", "N", "J3"], "ODB orientation")
    ox, oy = xy(cmp[0].split()[1:])
    pkg = eda.split("\nPKG ")[1].splitlines()
    order = []
    locations = {}
    for i, s in enumerate(pkg):
        if s.startswith("PIN "):
            v = s.split()
            k = v[1]
            x, y = xy(v[3:])
            need(pkg[i + 1].split() == ["CR", *v[3:5], "0.25"], "package circle")
            order.append(k)
            locations[k] = (x + ox, y + oy)

    def circles(f):
        t = layers[f]
        symbols = {
            i: int(d) * 1000 for i, d in re.findall(r"^\$(\d+) r(\d+)\s", t, re.M)
        }
        return {
            (convert(x), convert(y), symbols[n])
            for x, y, n in re.findall(r"^P (\S+) (\S+) (\d+) P ", t, re.M)
            if n in symbols
        }

    top = circles("top")
    paste = circles("spt")
    sites = set(locations.values())
    mask = {
        (convert(x), convert(y)): 2 * (convert(s) - convert(x))
        for s, y, x in re.findall(
            r"OB (\S+) (\S+) I\nOC \1 \2 (\S+) \2 Y\nOE", layers["smt"]
        )
        if (Decimal(x) * 1000000, Decimal(y) * 1000000) in sites
    }
    data = {}
    for s in cmp:
        if not s.startswith("TOP "):
            continue
        v = s.split()
        k = v[8]
        p = xy(v[2:])
        need(
            order[int(v[1])] == k and locations[k] == p and k not in data,
            "ODB component " + k,
        )
        need((*p, 500000) in top and (*p, 500000) in paste, "ODB apertures " + k)
        data[k] = (*p, 500000, mask[p], 500000)
    need(len(order) == len(data) == 699, "ODB cardinality")
    return data


def gerber_read(a):
    # Explicit modal axes in 10 nm ticks, positive flashes and circular regions.
    with zipfile.ZipFile(a / "G.zip") as z:
        need(
            not any("paste" in n.lower() and n.endswith(".art") for n in z.namelist()),
            "new paste image needs review",
        )
        files = [
            z.read(name).decode("latin1") for name in ["l1_top.art", "masktop.art"]
        ]
    copper = set()
    mask = {}
    for index, text in enumerate(files):
        need(
            "%FSLAX45Y45*%" in text and "%MOMM*%" in text and "%LPC" not in text,
            "Gerber format",
        )
        apertures = {
            int(k): convert(v) for k, v in re.findall(r"%ADD(\d+)C,([\d.]+)\*%", text)
        }
        x = y = tool = None
        for s in text.splitlines():
            if m := re.fullmatch(r"(?:G54)?D([1-9]\d+)\*", s):
                tool = int(m[1])
            m = re.fullmatch(
                r"(G0[123])?(?:X(-?\d+))?(?:Y(-?\d+))?(?:I(-?\d+)J(-?\d+))?D0([123])\*",
                s,
            )
            if not m:
                continue
            before = x, y
            if m[2]:
                x = int(m[2]) * 10
            if m[3]:
                y = int(m[3]) * 10
            if index == 0 and m[6] == "3" and apertures.get(tool) == 500000:
                copper.add((x, y))
            if index == 1 and m[1] == "G02" and m[5] == "0" and before == (x, y):
                dx = int(m[4]) * 10
                mask[x + dx, y] = abs(2 * dx)
    return copper, mask


def matrix_read(path):
    with fitz.open(path) as dg:
        b = dg.embfile_get("Jetson_AGX_Orin_Series_Pin_Descriptions.nvxlsx")
    wb = openpyxl.load_workbook(io.BytesIO(b), read_only=True, data_only=True)
    values = list(wb["Jetson_AGX_Orin_Pin_Matrix"].values)
    need("".join(values[0][1:]) == ROWS, "DG orientation")
    slots = {
        letter + str(row[0]): v
        for row in values[1:]
        for letter, v in zip(values[0][1:], row[1:])
    }
    need(
        len(slots) == 715 and {k for k, v in slots.items() if not v} == VOID,
        "DG void set",
    )
    return {k for k, v in slots.items() if v}


def drawing(path, width, pads):
    # Count and order vector circles. Do not scale an NTS drawing into manufacturing data.
    with fitz.open(path) as pdf:
        centers = sorted(
            ((r.y0 + r.y1) / 2, (r.x0 + r.x1) / 2)
            for t in pdf[1].get_drawings()
            for r in [t["rect"]]
            if len(t["items"]) == 4 and round(r.width, 2) == round(r.height, 2) == width
        )
    need(len(centers) == 699, "drawing count")
    # Sort the vector rows, compare *relative* interval ordering. No length
    # is derived by scaling the PDF. Check separation between row bands.
    pitches = {900000: [], 1300000: []}
    bands = []
    starts = {}
    for r in ROWS:
        row = sorted(
            (int(p["logical_column"]), int(p["x_local_nm"]))
            for p in pads
            if p["manufacturer_contact_id"][0] == r
        )
        n = 61 if r in "ABKL" else 65
        band, centers = centers[:n], centers[n:]
        bands.append((band[0][0], band[-1][0]))
        xs = sorted(x for y, x in band)
        need(len(row) == n and len(set(xs)) == n, "drawing row")
        for (col, x), u in zip(row, xs):
            starts[r, col] = (x, u)
        for i in range(1, n):
            pitches[row[i][1] - row[i - 1][1]].append(xs[i] - xs[i - 1])
    need(
        min(b[0] - a[1] for a, b in zip(bands, bands[1:]))
        > max(y - x for x, y in bands),
        "row clustering",
    )
    need(max(pitches[900000]) < min(pitches[1300000]), "pitch ordering")
    for r, s in zip(ROWS, ROWS[1:]):
        for col in range(1, 66):
            if (r, col) in starts and (s, col) in starts:
                x, u = starts[r, col]
                y, v = starts[s, col]
                need((y - x) * (v - u) > 0, "stagger phase")


def orientations(rows, ref):
    results = []
    for mirror in [False, True]:
        for degrees, (c, s) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
            sy = -1 if mirror else 1
            m = matrix(c, -s * sy, s, c * sy, 39500000, 71565000)
            inverse(m)
            same = occupied = 0
            points = {v[:2] for v in ref.values()}
            for r in rows:
                p = apply(m, (int(r["x_local_nm"]), int(r["y_local_nm"])))
                occupied += p in points
                same += p == ref[r["pad_number"]][:2]
            results.append(
                dict(
                    rotation_deg=degrees * 90,
                    negate_y_first=mirror,
                    determinant=sy,
                    occupied_matches=occupied,
                    identifier_matches=same,
                )
            )
    need(
        [r["identifier_matches"] for r in results].count(699) == 1
        and results[4]["identifier_matches"] == 699,
        "ambiguous orientation",
    )
    return dict(
        reference="H to E about placement origin", candidates=results, selected_index=4
    )


def run(args):
    validate(args)
    dest = args.out / "analysis"
    dest.mkdir(exist_ok=True)
    g = args.out / "mechanical/connector/geometry"
    rows = records(g / "pad_geometry.csv")
    ascii_pads = ascii_read(args.a2)
    odb = odb_read(args.a2)
    cu, mask = gerber_read(args.a2)
    dg = matrix_read(args.dg)
    need(dg == ascii_pads.keys() == odb.keys(), "DG contact identities")
    for f, w in [("C8.pdf", 4.25), ("C5.pdf", 4.96)]:
        drawing(args.a2 / f, w, rows)
    for v in records(g / "void_positions.csv"):
        p = (39500000 + int(v["probe_x_nm"]), 71565000 - int(v["probe_y_nm"]))
        need(p not in cu and p not in mask, "unexpected void feature")
    tests = []
    summary = []
    for src in (
        "ASCII_NV",
        "ODB",
        "Gerber_copper",
        "Gerber_mask",
        "Gerber_paste",
        "Molex_A7",
        "Molex_A4",
        "NVIDIA_DG",
    ):
        deltas = []
        diam = [[], [], []]
        for r in rows:
            k = r["pad_number"]
            p = (39500000 + int(r["x_local_nm"]), 71565000 - int(r["y_local_nm"]))
            dx = dy = rad = "NA"
            ids = orient = "NA"
            sizes = [None] * 3
            if src in ("ASCII_NV", "ODB", "Gerber_copper", "Gerber_mask"):
                if src in ("ASCII_NV", "ODB"):
                    x, y, *sizes = (ascii_pads if src == "ASCII_NV" else odb)[k]
                    ids = orient = "MATCH"
                elif src == "Gerber_copper":
                    need(p in cu, "missing Gerber copper " + k)
                    x, y = p
                    sizes[0] = 500000
                else:
                    need(p in mask, "missing Gerber mask " + k)
                    x, y = p
                    sizes[1] = mask[p]
                dx = p[0] - x
                dy = p[1] - y
                rad = math.hypot(dx, dy)
                deltas.append((dx, dy))
            if src.startswith("Molex"):
                sizes = [500000, 600000, None]
                ids = "MATING_RULE"
                orient = "ROW_ORDER"
            if src == "NVIDIA_DG":
                ids = "MATCH"
                orient = "LOGICAL"
            diff = []
            for i, name in enumerate(
                ("copper_diameter_nm", "mask_opening_nm", "paste_opening_nm")
            ):
                v = "NA" if sizes[i] is None else int(r[name]) - sizes[i]
                diff.append(v)
                if v != "NA":
                    diam[i].append(v)
            tests.append([src, k, dx, dy, rad, *diff, ids, orient])

        def stats(values):
            if not values:
                return ["NA"] * 3
            return [
                max(map(abs, values)),
                round(sum(map(abs, values)) / len(values), 6),
                round(math.sqrt(sum(v * v for v in values) / len(values)), 6),
            ]

        radii = [math.hypot(x, y) for x, y in deltas]
        if radii:
            need(
                max(radii) == 0 and not any(any(v) for v in diam),
                "coordinate or aperture mismatch",
            )
        summary.append(
            [
                src,
                len(radii) or "NA",
                0 if radii else "NA",
                *stats(radii),
                *[x for v in diam for x in stats(v)],
            ]
        )
    table(
        dest / "contact_errors.csv",
        "source id dx_nm dy_nm radial_nm copper_error_nm mask_error_nm paste_error_nm identifier orientation",
        tests,
    )
    table(
        dest / "C03B_coordinate_results.csv",
        ["source", "matched_positions", "unmatched_positions"]
        + [
            name + "_" + stat + "_nm"
            for name in ("radial", "copper", "mask", "paste")
            for stat in ("max_abs", "mean_abs", "rms")
        ],
        summary,
    )
    dump(dest / "C03B_orientation_results.json", orientations(rows, ascii_pads))
    print(
        "PASS raw J3 readback, ODB, Gerber copper and mask, DG positions, NTS pitch and stagger order"
    )


if __name__ == "__main__":
    run(inputs(__doc__))
