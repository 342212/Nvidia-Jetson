"""Shared file conventions and exact frame algebra for the private J3 study."""

from pathlib import Path
from decimal import Decimal
import argparse
import csv
import hashlib
import io
import json
import zipfile

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "mechanical/connector/geometry"
ROWS = "ABCDEFGHJKL"
VOID = {f"{r}{c}" for r in "ABKL" for c in (1, 2, 64, 65)}
SITES = [r + str(c) for r in ROWS for c in range(1, 66)]
LANDMARKS = "A3 A63 L3 L63 C1 C65 J1 J65 A4 L4 C23 G60".split()
WARNING = "REFERENCE GEOMETRY • NOT PRODUCTION QUALIFIED • NOT FOR MANUFACTURING"
A2_ZIP = "ORION-X64-C03-A2-private.zip"
A3_ZIP = "ORION-X64-C03-A3-private.zip"
ARCHIVES = {
    A2_ZIP: "8dbe5a2d294855a85c4945725bcee915ea7050f080b6a410cf0a50d76e02c5a2",
    A3_ZIP: "27bf086c20020418d12e67472510b6150e1a19ae2f4892cba5c5d8eda66f03d3",
}
NVIDIA_HASH = "ec8bdadfe7a534cfe7e8eb0cd3a4cf0a103a7df5f5b09b40a2e553c4fa7726a0"
PADS = "pad_number nvidia_contact_id manufacturer_contact_id logical_row logical_column x_local_nm y_local_nm x_local_mm y_local_mm x_reference_mm y_reference_mm pad_shape copper_diameter_nm mask_opening_nm paste_opening_nm mask_expansion_nm paste_expansion_nm rotation mounting_side source_padstack source_reference geometry_status electrical_restriction manufacturing_status".split()


def need(condition, message):
    if not condition:
        raise ValueError(message)


def nm(mm):
    v = Decimal(mm) * 1_000_000
    need(v.is_finite() and v == v.to_integral_value(), f"Sub-nm input {mm}")
    return int(v)


def mm(n):
    return f"{Decimal(int(n))/1_000_000:.6f}"


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def dump(path, data):
    path.write_text(
        json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf8",
    )


def table(path, fields, rows):
    with path.open("w", encoding="utf8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(fields.split() if isinstance(fields, str) else fields)
        w.writerows(rows)


def records(path):
    with path.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def inputs(description, controlled=True):
    p = argparse.ArgumentParser(description=description)
    p.add_argument(
        "--out",
        required=True,
        type=Path,
        help="Private run directory outside the repository",
    )
    if controlled:
        for name in ("a2", "a3", "dg"):
            p.add_argument("--" + name, required=True, type=Path)
    args = p.parse_args()
    args.out = args.out.resolve()
    need(not args.out.is_relative_to(ROOT), "Keep populated output out of Git")
    if controlled:
        args.sources = verify_sources(args)
    return args


def verify_sources(args):
    sources = {}
    for line in (args.a2 / "names").read_text().splitlines():
        alias, original = line.split()
        need(Path(alias).name == alias, "Invalid alias")
        sources[original] = args.a2 / alias
    expected = read(ROOT / "validation/C03A2_sources.json")
    need(sources.keys() == expected.keys(), "C03-A2 source set changed")
    for k, v in sources.items():
        need(sha(v) == expected[k]["sha256"], f"Hash mismatch {k}")
    for f in (args.a2 / A2_ZIP, args.a3 / A3_ZIP):
        need(sha(f) == ARCHIVES[f.name], f"Hash mismatch {f.name}")
    need(sha(args.dg) == NVIDIA_HASH, "Use the controlled DG v1.81")
    return {
        **ARCHIVES,
        "DG.pdf": NVIDIA_HASH,
        **{n: x["sha256"] for n, x in expected.items()},
    }


def archived(path, name):
    with zipfile.ZipFile(path) as z:
        return list(csv.DictReader(io.StringIO(z.read(name).decode("utf8"))))


def apply(m, pt):
    x, y = pt
    return tuple(a * x + b * y + c for a, b, c in m[:2])


def compose(a, b):
    return [[sum(x * y for x, y in zip(row, col)) for col in zip(*b)] for row in a]


def matrix(a=1, b=0, c=0, d=1, x=0, y=0):
    return [[a, b, x], [c, d, y], [0, 0, 1]]


def check(m):
    need(
        len(m) == 3 and all(len(r) == 3 for r in m) and m[2] == [0, 0, 1], "Not affine"
    )
    need(
        all(type(v) is int for row in m for v in row),
        "Require exact integer coefficients",
    )
    (a, b, _), (c, d, _), _ = m
    need(a * a + c * c == b * b + d * d == 1 and a * b + c * d == 0, "Scale or shear")
    need(abs(a * d - b * c) == 1, "Non-unit determinant")


def inverse(m):
    check(m)
    (a, b, x), (c, d, y), _ = m
    return matrix(a, c, b, d, -a * x - c * y, -b * x - d * y)


def frames(origin, upper_left, center):
    """A/B are index spaces. All other translations use integer nm."""
    info = {}

    def add(k, o, y, view, source, res="1000 nm source grid", units="nm"):
        info[k] = dict(
            origin=o,
            positive_x="right",
            positive_y=y,
            view=view,
            source=source,
            units=units,
            resolution=res,
            rotation="positive X towards positive Y in coordinate space",
            reflection="none implicit, see explicit matrices",
        )

    for k, view, o in [
        ("A", "module connector face", "nominal A1 slot"),
        ("B", "carrier top", "nominal L1 slot"),
    ]:
        add(
            k,
            o,
            "down",
            view,
            "DG v1.81 pp5–9 Fig 3-2",
            "one column / row",
            "zero-based indices",
        )
    add(
        "C",
        "Molex A3 center, analytical registration",
        "down",
        "recommended layout",
        "2034560003 A7 sheet 2, registered via J3",
        "dimension callouts, NTS. No raster scale",
    )
    add("D", "J3 SYM placement", "up", "top", "ASCII SYM")
    add("E", "board zero", "up", "top", "ASCII board")
    add(
        "F_local",
        "PKG 0 origin",
        "up",
        "top",
        "Valor eda/data",
        "MM decimal records as printed",
    )
    add(
        "F_board",
        "CAD step zero",
        "up",
        "top",
        "Valor comp_+_top CMP 0",
        "MM decimal records as printed",
    )
    add("G", "RS274X image zero", "up", "top", "A05 artwork FSLAX45Y45 MOMM", "10 nm")
    add(
        "H",
        "J3 placement",
        "down",
        "front copper",
        "proposed KiCad convention",
        "1 nm internal",
    )
    add("U", "center of extreme pad centers", "up", "top", "computed bounding box")
    ox, oy = origin
    to_board = {
        "C": matrix(d=-1, x=upper_left[0], y=upper_left[1]),
        "D": matrix(x=ox, y=oy),
        "E": matrix(),
        "F_local": matrix(x=ox, y=oy),
        "F_board": matrix(),
        "G": matrix(),
        "H": matrix(d=-1, x=ox, y=oy),
        "U": matrix(x=center[0], y=center[1]),
    }
    pairs = [("A", "B", matrix(d=-1, y=10))]
    keys = list(to_board)
    for i, k in enumerate(keys):
        for l in keys[i + 1 :]:
            pairs.append((k, l, compose(inverse(to_board[l]), to_board[k])))
    maps = {}
    for k, l, m in pairs:
        inv = inverse(m)
        need(compose(m, inv) == compose(inv, m) == matrix(), "Round trip")
        maps[k + "->" + l] = dict(
            forward=m,
            inverse=inv,
            determinant=m[1][1],
            translation=[m[0][2], m[1][2]],
            rotation_deg=0,
            reflection="negate Y" if m[1][1] < 0 else "none",
            units=info[k]["units"],
            algebraic_residual=0,
            source=[info[k]["source"], info[l]["source"]],
        )
    return info, maps
