"""C03-C only. Build the isolated J3 inspection library from frozen C03-B data."""

import argparse, csv, hashlib, json, os
from pathlib import Path
import pcbnew as k

ROOT = Path(__file__).resolve().parents[2]
PROJECT = "ORION-Footprint-Inspection"
NAME = "Molex_203456-0003_699P_PREVIEW"
LIB = "ORION_PRIVATE_FOOTPRINT"
STAMP = "c4044e5122bb0a9295362d8fdd905825da8dd68779bab916452927efa23c2245"
V = k.VECTOR2I
ATTR = (
    k.FP_SMD
    | k.FP_BOARD_ONLY
    | k.FP_EXCLUDE_FROM_BOM
    | k.FP_EXCLUDE_FROM_POS_FILES
    | k.FP_DNP
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source(g):
    manifest = g / "geometry_manifest.json"
    require(digest(manifest) == STAMP, "Unrecognized C03-B manifest")
    for n, h in json.loads(manifest.read_text())["files_sha256"].items():
        require(digest(g / n) == h, "Modified geometry " + n)
    with (g / "pad_geometry.csv").open() as f:
        return list(csv.DictReader(f))


def destination(parent):
    path = parent.expanduser().resolve() / PROJECT
    require(
        not path.is_relative_to(ROOT)
        and not any(
            (a / ".git").exists() for a in path.parents if a != Path("/workspace")
        ),
        "No repository output",
    )
    require(
        not path.exists() and not path.is_symlink(), "Use a fresh private output parent"
    )
    return path


def mark(fp):
    """Exterior origin ticks avoid F32 near the placement anchor. Units here are um."""

    def line(x, y, u, v):
        obj = k.PCB_SHAPE(fp)
        obj.SetShape(k.SHAPE_T_SEGMENT)
        obj.SetLayer(k.Dwgs_User)
        obj.SetStart(V(x * 1000, y * 1000))
        obj.SetEnd(V(u * 1000, v * 1000))
        obj.SetWidth(120000)
        fp.Add(obj)

    def label(text, x, y, size=780, field=None):
        obj = field if field is not None else k.PCB_TEXT(fp)
        obj.SetLayer(k.Dwgs_User)
        obj.SetText(text)
        obj.SetPosition(V(x * 1000, y * 1000))
        obj.SetTextSize(V(size * 1000, size * 1000))
        obj.SetTextThickness(120000)
        obj.SetVisible(True)
        if field is None:
            fp.Add(obj)

    for sign in (-1, 1):
        line(-32350, sign * 11000, 32350, sign * 11000)
        line(sign * 32350, -11000, sign * 32350, 11000)
        line(0, sign * 10300, 0, sign * 11900)
        line(sign * 31650, 0, sign * 33250, 0)
        for dx in (-450, 450):
            line(-28500 + dx, sign * 9570, -28500, sign * 8750)
    label("A3  /  MOLEX L3", -22200, 9530)
    label("L3  /  MOLEX A3", -22200, -9530)
    label("J3", 5500, -9460, 1000, fp.Reference())
    label(NAME, 16000, 9530, 660, fp.Value())
    label("O  /  X = 0", 17400, -9490)
    label("Y = 0", 35900, 0)
    label(
        "PRIVATE ENGINEERING INSPECTION   /   REFERENCE GEOMETRY ONLY", 0, -13200, 890
    )
    label("NOT PRODUCTION QUALIFIED   /   NOT FOR FABRICATION", 0, 13200, 890)


def make(out, rows):
    require(k.GetBuildVersion().split("+")[0] == "10.0.9", "Use 10.0.9 bindings")
    stock = (
        Path(os.environ["KICAD10_FOOTPRINT_DIR"])
        / "Diode_SMD.pretty/D_SOD-882.kicad_mod"
    )
    require(
        "(version 20260206)" in stock.read_text(), "Unexpected KiCad library generation"
    )
    out.mkdir(mode=0o700, parents=True)
    for folder in ["drawings", "evidence", "validation", PROJECT + ".pretty"]:
        (out / folder).mkdir(mode=0o700)
    library = out / (PROJECT + ".pretty")
    board = k.BOARD()
    fp = k.FOOTPRINT(board)
    fp.SetFPIDAsString(NAME)
    fp.SetAttributes(ATTR)
    fp.SetLibDescription(
        "Molex 203456-0003 / P3737 A05 J3 / C8 / PRIVATE GEOMETRY INSPECTION ONLY / NOT PRODUCTION APPROVED"
    )
    fp.SetKeywords("ORION_PRIVATE_FOOTPRINT REV-A 699 C03-C")
    fields = {
        "Manufacturer": "Molex",
        "Reference MPN": "203456-0003",
        "Reference carrier": "P3737 A05",
        "Reference designator": "J3",
        "Contact count": str(len(rows)),
        "Purpose": "GEOMETRY INSPECTION ONLY",
        "Qualification": "NOT PRODUCTION APPROVED",
        "Source revision": "C03-B b1ad4c4 / Molex A7 / NVIDIA DG 1.81 / A05 C8",
        "Geometry SHA256": STAMP,
    }
    for i, (name, value) in enumerate(fields.items()):
        fp.SetField(name, value)
        obj = fp.GetField(name)
        obj.SetLayer(k.Dwgs_User)
        obj.SetPosition(V(0, 16000000 + i * 1500000))
        obj.SetVisible(False)
    mark(fp)
    layers = k.LSET()
    for layer in (k.F_Cu, k.F_Mask, k.F_Paste):
        layers.AddLayer(layer)
    for r in rows:
        p = k.PAD(fp)
        p.SetNumber(r["nvidia_contact_id"])
        p.SetAttribute(k.PAD_ATTRIB_SMD)
        p.SetShape(k.PAD_SHAPE_CIRCLE)
        p.SetLayerSet(layers)
        p.SetPosition(V(int(r["x_local_nm"]), int(r["y_local_nm"])))
        d = int(r["copper_diameter_nm"])
        p.SetSize(V(d, d))
        p.SetDrillSize(V(0, 0))
        p.SetLocalSolderMaskMargin(int(r["mask_expansion_nm"]))
        p.SetLocalSolderPasteMargin(int(r["paste_expansion_nm"]))
        p.SetLocalSolderPasteMarginRatio(0.0)
        fp.Add(p)
    k.PCB_IO_KICAD_SEXPR().FootprintSave(str(library), fp)
    item = k.FootprintLoad(str(library), NAME)
    require(item and len(list(item.Pads())) == len(rows), "Incomplete native write")
    item.SetFPIDAsString(LIB + ":" + NAME)
    item.SetReference("J3")
    item.SetAttributes(ATTR)
    item.SetPosition(V(100000000, 75000000))
    board.Add(item)
    board.SetCopperLayerCount(2)
    settings = board.GetDesignSettings()
    settings.m_SolderMaskExpansion = settings.m_SolderMaskMinWidth = 0
    settings.m_SolderPasteMargin = 0
    settings.m_SolderPasteMarginRatio = 0.0
    path = out / (PROJECT + ".kicad_pcb")
    require(k.SaveBoard(str(path), board), "Board serialization failed")
    pro = out / (PROJECT + ".kicad_pro")
    if not pro.exists():
        pro.write_text(
            json.dumps(
                {
                    "meta": {"filename": pro.name, "version": 3},
                    "board": {
                        "design_settings": {
                            "rule_severities": {"missing_courtyard": "warning"}
                        }
                    },
                },
                indent=2,
            )
            + "\n"
        )
    (out / "fp-lib-table").write_text(
        '(fp_lib_table\n (version 7)\n (lib (name "'
        + LIB
        + '")(type "KiCad")(uri "$'
        + "{KIPRJMOD}/"
        + library.name
        + '")(options "")(descr "PRIVATE ENGINEERING INSPECTION"))\n)\n'
    )
    print(out, digest(library / (NAME + ".kicad_mod")), digest(path))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--geometry", type=Path, required=True)
    parser.add_argument("--parent", type=Path, required=True)
    args = parser.parse_args()
    make(destination(args.parent), source(args.geometry))
