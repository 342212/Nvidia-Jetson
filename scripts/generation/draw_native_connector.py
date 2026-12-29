"""Private C03-C drawings from paired KiCad flash and SVG evidence."""

import argparse, subprocess, tempfile
from pathlib import Path
from xml.etree import ElementTree
import fitz
from connector_geometry import ROOT, ROWS, read, records, need, sha
from draw_connector_geometry import (
    Sheet,
    INK,
    TEAL,
    GREY,
    BLUE,
    COPPER,
    VIOLET,
    RED,
    WHITE,
    LIGHT,
)

N = "ORION-Footprint-Inspection"
TITLES = [
    "Native copper lands",
    "Numbered pad inventory",
    "Solder mask populations",
    "Solder paste apertures",
    "Registered layer overlay",
    "J3 origin and orientation",
    "Minimum geometric clearances",
    "Mathematical and native correspondence",
    "NVIDIA and Molex numbering",
    "Engineering acceptance",
]
WARN = "PRIVATE ENGINEERING INSPECTION   /   REFERENCE GEOMETRY ONLY   /   NOT PRODUCTION QUALIFIED   /   NOT FOR FABRICATION"


def data(project, g, contacts):
    v = project / "validation"
    m = g / "geometry_manifest.json"
    need(
        sha(m)
        == read(ROOT / "validation/C03B_geometry_summary.json")["sha256"][m.name],
        "geometry",
    )
    for file, h in read(m)["files_sha256"].items():
        need(sha(g / file) == h, file)
    plots = read(v / "native_plots.json")
    for file, h in plots["source_sha256"].items():
        need(sha(project / file) == h, file)
    need(
        read(v / "readback.json")["native_semantic_hash"]
        == "093cba47278c37783b3f61680224bde96887f232c8fe77cf1bdbbdf78ee7a079",
        "readback",
    )
    pads = {
        r["id"]: tuple(
            int(r[col]) for col in "x_nm y_nm copper_nm mask_nm paste_nm".split()
        )
        for r in records(v / "native_flashes.csv")
    }
    rows = records(g / "pad_geometry.csv")
    need(len(pads) == len(rows) == 699, "population")
    for row in rows:
        need(
            pads[row["pad_number"]]
            == tuple(
                int(row[c])
                for c in "x_local_nm y_local_nm copper_diameter_nm mask_opening_nm paste_opening_nm".split()
            ),
            "flash",
        )
    for j, layer in enumerate(["Cu", "Mask", "Paste"], 2):
        svg = ElementTree.parse(project / "evidence" / f"{N}-F_{layer}.svg")
        circles = sorted(
            tuple(round(float(q.get(c)) * 1e6) for c in ["cx", "cy", "r"])
            for q in svg.findall(".//{*}circle")
        )
        expected = sorted((x, y, p[j] // 2) for p in pads.values() for x, y in [p[:2]])
        offset = [a - b for a, b in zip(circles[0], expected[0])]
        need(
            offset[2] == 0
            and [(x - offset[0], y - offset[1], r) for x, y, r in circles] == expected,
            layer,
        )
    ground = next(r for r in records(contacts) if r["J3"] == "F31")
    need(
        ground["matrix"] == ground["Allegro_net"] == ground["ODB_net"] == "GND",
        "F31 context",
    )
    landmarks = {r["nvidia_id"] for r in records(g / "orientation_landmarks.csv")}
    mapped = {r["pad_number"]: r["manufacturer_contact_id"] for r in rows}
    held = {
        r["pad_number"] for r in rows if r["electrical_restriction"] == "RESERVED_HOLD"
    }
    return (
        {k: tuple(n / 1e6 for n in p) for k, p in pads.items()},
        mapped,
        landmarks,
        held,
    )


class NativeSheet(Sheet):
    def __init__(self):
        self.items = [
            '<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 1680 1188" font-family="DejaVu Sans">'
        ]


def page(i, pads, mapped, landmarks, held):
    d = NativeSheet()
    t = d.text
    d.box(0, 0, 1680, 1188, WHITE)
    d.box(35, 35, 1610, 1118, "none", INK, 2)
    d.box(35, 35, 1610, 64, INK)
    t(
        65,
        76,
        "ORION-X64    /    REV-A       •       MOLEX 203456-0003      /      P3737 A05    J3",
        23,
        WHITE,
        bold=True,
    )
    t(1615, 76, f"C03-C     /     {i:02}   OF   10", 22, WHITE, "end", True)
    t(65, 160, TITLES[i - 1], 40, INK, bold=True)
    t(
        65,
        199,
        "FRONT VIEW   /   H frame      •      +X right, +Y down      •      mm      •      KiCad 10.0.9      •      A3 paper at 100%     /     5.5 : 1 unless marked",
        18,
        GREY,
    )
    d.dim(1370, 1590, 161, "10 mm")
    d.line(60, 218, 1620, 218, LIGHT)

    def position(key):
        x, y = pads[key][:2]
        return 840 + x * 22, 424 + y * 22

    def land(key, x, y, s, mode):
        _, _, cu, mask, paste = pads[key]
        if mode == 3:
            d.dot(x, y, s * mask / 2, TEAL if mask == 0.6 else RED, key)
        elif mode == 4:
            d.dot(x, y, s * paste / 2, VIOLET, key)
        elif mode in (5, 7):
            d.dot(x, y, s * mask / 2, TEAL, key)
            d.dot(x, y, s * cu / 2, COPPER)
            d.dot(x, y, s * paste / 2, "none", stroke=VIOLET, w=min(2, s * 0.04))
        else:
            c = {
                1: COPPER,
                2: INK,
                6: RED if key in landmarks else GREY,
                8: TEAL,
                9: BLUE,
                10: RED if key in held else GREY,
            }.get(mode, INK)
            d.dot(x, y, s * cu / 2, c, key)

    for key in pads:
        x, y = position(key)
        land(key, x, y, 22, i)
        if i in (2, 9):
            t(x, y + 16.8, key if i == 2 else mapped[key], 8.1, INK, "middle", True)
        if i == 8:
            d.dot(x, y, 2, WHITE)
        if i == 6 and key in landmarks:
            d.dot(x, y, 8, "none", stroke=RED, w=1.2)
            t(x, y + 19, key, 8.1, RED, "middle", True)
    for row in ROWS:
        y = position(row + "3")[1]
        t(125, y + 5, row, 16, INK, "middle", True)
        t(
            1555,
            y + 5,
            mapped[row + "3"][0] if i == 9 else row,
            16,
            BLUE,
            "middle",
            True,
        )
    for k in [1, *range(5, 66, 5)]:
        t(position("F" + str(k))[0], 246, k, 15, GREY, "middle")
    if i == 6:
        d.line(840, 251, 840, 625, BLUE, 1.3)
        d.line(151, 424, 1529, 424, BLUE, 1.3)
        d.dot(840, 424, 4, RED)
    if i == 1:
        d.dim(
            position("C1")[0],
            position("D65")[0],
            650,
            "60.600   /   extreme center span",
        )
    else:
        t(
            840,
            651,
            [
                "",
                "699 unique NVIDIA identifiers     /     38 reserved physical contacts retained     /     16 unoccupied sites",
                "Teal    Ø0.600 × 456          /          Raspberry    Ø0.550 × 243          /          Nominal circles at zero minimum web",
                "Violet    Ø0.500 × 699          /          F.Paste          /          Independent absolute and ratio settings",
                "Teal    mask opening          /          Copper    land          /          Violet    coincident paste perimeter",
                "Blue    local axes          /          Red rings    12 landmarks          /          Correct orientation unique among 8 transforms",
                "243,951 unordered pairs          /          All gaps measured between nominal circular boundaries",
                "Teal    plotted copper          /          White    C03-B center          /          All layers compared by site identity",
                "Left    NVIDIA row          /          Below lands and at right    Molex carrier ID          /          Column numbers preserved",
                "Raspberry    38 reserved positions          /          All 699 contacts electrically isolated",
            ][i - 1],
            19,
            INK,
            "middle",
            True,
        )

    def card(j, title, lines=(), tone=TEAL):
        x = 65 + 525 * j
        d.box(x, 687, 500, 283, "#f2f6f7")
        d.box(x, 687, 500, 5, tone)
        t(x + 20, 730, title, 21, tone, bold=True)
        for a, l in enumerate(lines):
            t(x + 20, 776 + 36 * a, l, 18, INK)
        return x + 250

    def crop(j, title, keys, s, mode, caption, origin=False):
        cx = card(j, title)
        points = [pads[k] for k in keys]
        mx, my = [(max(v) + min(v)) / 2 for v in list(zip(*points))[:2]]
        for k in keys:
            u, v = pads[k][:2]
            x = cx + (u - mx) * s
            y = 822 + (v - my) * s
            land(k, x, y, s, mode)
            t(x, y + min(6, s * 0.065), k, min(16, s * 0.20), WHITE, "middle", True)
        if origin:
            x, y = cx - mx * s, 822 - my * s
            d.line(x, 751, x, 901, BLUE, 1.7)
            d.line(cx - 212, y, cx + 212, y, BLUE, 1.7)
            d.dot(x, y, 4, RED)
            t(x + 12, y - 9, "O", 16, RED, bold=True)
        t(cx, 946, f"{s/4:g} : 1    /    " + caption, 16, GREY, "middle", True)

    def sample(j, k, mode=5):
        m = pads[k][3]
        x = card(j, f"{k}    /    Mask Ø{m:.3f}")
        land(k, x, 831, 260, mode)
        t(x, 837, k, 23, WHITE, "middle", True)
        t(
            x,
            948,
            f"65 : 1    /    Radial expansion  +{(m-.5)/2:.3f}",
            17,
            INK,
            "middle",
        )

    def pair(j, title, keys, s, label, mode=5):
        cx = card(j, title)
        a, b = keys
        dist = pads[b][0] - pads[a][0]
        for key, x in [(a, cx - dist * s / 2), (b, cx + dist * s / 2)]:
            land(key, x, 824, s, mode)
            t(x, 830, key, 18, WHITE, "middle", True)
        d.dim(cx - dist * s / 2, cx + dist * s / 2, 931, f"{s/4:g} : 1   /   {label}")

    if i == 1:
        crop(
            0,
            "A3    /    lower-left corner",
            ["A3", "A4", "A5", "A6", "B3", "B4", "B5", "B6"],
            72,
            1,
            "A3 at −28.500, +7.700",
        )
        card(
            1,
            "Land geometry",
            [
                "699 circular front SMD pads",
                "Diameter  0.500",
                "Center span  60.600 × 15.000",
                "Row pitch  1.500",
                "No drill or assigned net",
            ],
            COPPER,
        )
        crop(
            2,
            "Central region    /    F31",
            ["F30", "F31", "F32", "F33"],
            104,
            1,
            "F31 is GND in A05 only",
        )
    if i == 2:
        pair(0, "Local pitch", ("A3", "A4"), 216, "0.900 center pitch", 2)
        pair(1, "Pitch transition", ("A12", "A13"), 200, "1.300 center pitch", 2)
        card(
            2,
            "Reading the matrix",
            [
                "Rows A through L omit I.",
                "Numbering starts at lower left.",
                "Read increasing columns rightward.",
                "Corner voids carry no pad IDs.",
                "Magnify the vector view for labels.",
            ],
        )
    if i == 3:
        sample(0, "A3", 3)
        sample(1, "F31", 3)
        card(
            2,
            "Mask web",
            [
                "Nominal minimum  0.300",
                "Keep minimum web setting at zero.",
                "Nonzero web changes contours.",
                "Membership follows NVIDIA A05.",
                "Process approval remains open.",
            ],
            RED,
        )
    if i == 4:
        pair(0, "Adjacent apertures", ("A3", "A4"), 228, "0.900 center pitch", 4)
        card(
            1,
            "Pad overrides",
            [
                "Paste distance  0.000",
                "Paste ratio  0",
                "Minimum gap  0.400",
                "Keep both fields explicit.",
                "Diameter follows copper.",
            ],
            VIOLET,
        )
        card(
            2,
            "Inheritance controls",
            [
                "Removing distance or ratio changed",
                "all sites under adverse defaults.",
                "Observed diameters  0.460 / 0.540",
                "Stencil design remains open.",
                "A05 paste Gerber unavailable.",
            ],
        )
    if i == 5:
        sample(0, "A3")
        sample(1, "F31")
        card(
            2,
            "Concentric features",
            [
                "Same center for all three layers.",
                "Copper and paste share Ø0.500.",
                "Mask expansion is radial.",
                "Only isolated lands are shown.",
                "No trace or plane interaction.",
            ],
        )
    if i == 6:
        crop(
            0,
            "J3    /    origin O",
            ["F31", "F32", "F33"],
            208,
            6,
            "F32 at −0.200, +0.200",
            True,
        )
        card(
            1,
            "Datum control",
            [
                "O on board  (100.000, 75.000)",
                "Local origin  (0.000, 0.000)",
                "Center of extents  (0, +0.200)",
                "No automatic recentering.",
                "Front side   /   rotation 0°",
            ],
        )
        crop(
            2,
            "Upper-left landmarks",
            ["L3", "L4", "L5", "L6"],
            128,
            6,
            "L3 and L4 in red",
        )
    if i == 7:
        pair(0, "Copper    /    gap 0.400", ("A3", "A4"), 252, "0.900 pitch", 1)
        pair(1, "Mask    /    gap 0.300", ("A3", "A4"), 252, "0.900 pitch", 3)
        pair(2, "Paste    /    gap 0.400", ("A3", "A4"), 252, "0.900 pitch", 4)
    if i == 8:
        card(
            0,
            "C03-B    /    frozen reference",
            [
                "699 occupied sites",
                "16 void positions",
                "2,097 layer records",
                "Integer nanometre coordinates",
                "No coordinate fitting",
            ],
        )
        card(
            1,
            "Four independent reads",
            [
                "Library and embedded source",
                "Library and board API reload",
                "Maximum |ΔX| and |ΔY|   0 nm",
                "Maximum radial error   0 nm",
                "RMS radial error   0 nm",
            ],
        )
        card(
            2,
            "Native plot replay",
            [
                "699 sites per front layer",
                "Zero diameter differences",
                "Zero mask group changes",
                "No missing or extra sites",
                "Two private builds agree",
            ],
        )
    if i == 9:
        for j, keys in enumerate(
            [
                ["A3", "A4", "A63", "L3", "L4", "L63"],
                ["C1", "C23", "C65", "J1", "J65", "G60"],
            ]
        ):
            x = card(j, ["Outer rows", "Other landmarks"][j])
            for a, k in enumerate(keys):
                t(
                    x - 192 + 217 * (a // 3),
                    790 + 56 * (a % 3),
                    f"{k}   →   {mapped[k]}",
                    22,
                    BLUE,
                    bold=True,
                )
        card(
            2,
            "NVIDIA → Molex",
            [
                "Row order reverses once.",
                "The middle row F is invariant.",
                "Keep NVIDIA IDs in KiCad.",
                "No electrical assignment follows",
                "from this physical crosswalk.",
            ],
            BLUE,
        )
    if i == 10:
        card(
            0,
            "Verified    /    private scope",
            [
                "Native geometry and identifiers",
                "Aperture groups and polarity",
                "Two builds and GUI reload",
                "Zero electrical connections",
                "Ready for independent review",
            ],
        )
        card(
            1,
            "Open    /    native DRC",
            [
                "Error   •   Board outline absent",
                "Intentional inspection fixture",
                "Warning   •   Courtyard missing",
                "Mechanical limits still required",
                "No diagnostic waived.",
            ],
            COPPER,
        )
        card(
            2,
            "HOLD    /    production Gate 9",
            [
                "Mate, engagement and stack",
                "Electrical and thermal limits",
                "Mask, stencil and assembly",
                "No integration or production use.",
                "No purchases or fabrication.",
            ],
            RED,
        )
    t(
        65,
        1014,
        "Sources    /    C03-B H ledger     •     P3737 A05 J3     •     Molex 2034560003 A7, sheet 2     •     KiCad native layer plots and independent readback",
        17,
        GREY,
    )
    d.line(35, 1033, 1645, 1033, LIGHT)
    t(
        65,
        1072,
        "ABDERRAHIM AKABL     /     ORION-X64     /     PRIVATE INSPECTION",
        19,
        INK,
        bold=True,
    )
    t(
        1615,
        1072,
        "A3     •     Dimensions govern     •     Reference geometry",
        18,
        GREY,
        "end",
    )
    d.box(36, 1092, 1608, 60, "#ffefe7")
    t(840, 1131, WARN, 19, "#8c3214", "middle", True)
    return "\n".join(d.items) + "\n</svg>\n"


def draw(out, g, contacts):
    d = out / "drawings"
    need(not d.resolve().is_relative_to(ROOT) and not d.is_symlink(), "private only")
    inputs = data(out, g, contacts)
    for sub in ["svg", "png"]:
        (d / sub).mkdir(parents=True)
    pdf = fitz.open()
    with tempfile.TemporaryDirectory() as scratch:
        for i in range(1, 11):
            svg = d / "svg" / f"{i:02}.svg"
            svg.write_text(page(i, *inputs), encoding="utf8")
            path = Path(scratch) / f"{i}.pdf"
            subprocess.run(
                ["inkscape", str(svg), "--export-filename=" + str(path)], check=True
            )
            with fitz.open(path) as sheet:
                p = sheet[0]
                need(
                    not p.get_images()
                    and len(p.get_drawings()) >= 699
                    and "NOT FOR FABRICATION" in p.get_text(),
                    "vector",
                )
                for block in p.get_text("blocks"):
                    need(p.rect.contains(fitz.Rect(block[:4])), "clipping")
                p.get_pixmap(matrix=fitz.Matrix(4, 4)).save(d / "png" / f"{i:02}.png")
                pdf.insert_pdf(sheet)
    pdf.set_metadata(
        {"title": "ORION-X64 | J3 private inspection", "author": "ABDERRAHIM AKABL"}
    )
    pdf.save(d / (N + ".pdf"), garbage=4, deflate=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for n in ("project", "geometry", "contacts"):
        p.add_argument("--" + n, type=Path, required=True)
    args = p.parse_args()
    draw(args.project.resolve(), args.geometry, args.contacts)
