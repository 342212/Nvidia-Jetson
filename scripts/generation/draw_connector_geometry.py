"""Create private A3 vector sheets from the validated geometry and comparison ledgers."""

import os, subprocess, tempfile, math
from html import escape
from pathlib import Path
import fitz
from connector_geometry import ROWS, inputs, records, need, read, WARNING
from render_connector_geometry import collect

INK = "#102f45"
BLUE = "#195293"
TEAL = "#007767"
COPPER = "#b05d1a"
ORANGE = "#c45015"
VIOLET = "#6541a1"
RED = "#a82a55"
GREY = "#466174"
LIGHT = "#d2dfe4"
WHITE = "#ffffff"
TITLES = [
    "Physical contact matrix",
    "Coordinate systems and transformations",
    "Manufacturer and NVIDIA numbering",
    "Isolated copper lands",
    "Solder mask opening populations",
    "Paste aperture geometry",
    "Reference copper and trace influence",
    "Nearest neighbors and nominal gaps",
    "Center residuals and supplier differences",
    "Proposed KiCad footprint-local frame",
]


class Sheet:
    def __init__(self, n, scale, evidence):
        self.n = n
        self.s = scale
        self.items = [
            '<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 1680 1188" font-family="DejaVu Sans">'
        ]
        self.box(0, 0, 1680, 1188, WHITE)
        self.box(34, 34, 1612, 1120, "none", INK, 2)
        self.box(34, 34, 1612, 56, INK)
        self.text(
            64,
            70,
            "ORION-X64    /    REV-A     •     J3     /     C8     •     MOLEX 203456-0003",
            21,
            WHITE,
            bold=True,
        )
        self.text(1612, 70, f"C03-B    /    {n:02}   OF   10", 22, WHITE, "end", True)
        self.text(64, 150, TITLES[n - 1], 38, INK, bold=True)
        self.text(
            64,
            188,
            "NVIDIA P3737 A05     /     Front view H     /     +X right, +Y down     /     mm unless marked",
            20,
            GREY,
        )
        self.line(55, 211, 1625, 211, LIGHT)
        length = 1 if scale > 100 else 5
        x = 1592 - length * scale
        self.dim(x, 1592, 160, f"{length} mm", tag="scale")
        self.text(64, 1009, evidence, 18, GREY)
        self.line(34, 1034, 1646, 1034)
        self.text(
            64,
            1071,
            "ABDERRAHIM AKABL     /     Engineering inspection",
            20,
            INK,
            bold=True,
        )
        self.text(
            1612,
            1071,
            f"A3  •  {scale/4:g} : 1 at full size  •  Dimensions govern  •  Private",
            19,
            GREY,
            "end",
        )
        self.box(35, 1093, 1610, 60, "#fff0e3")
        self.text(840, 1132, WARNING, 23, "#873610", "middle", True)

    def text(self, x, y, t, size=20, color=INK, anchor="start", bold=False):
        self.items.append(
            f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}">{escape(str(t))}</text>'
        )

    def box(self, x, y, w, h, c, edge="none", width=1):
        self.items.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" stroke="{edge}" stroke-width="{width}"/>'
        )

    def line(self, x, y, u, v, c=INK, w=1.7, tag=""):
        self.items.append(
            f'<line class="{tag}" x1="{x}" x2="{u}" y1="{y}" y2="{v}" stroke="{c}" stroke-width="{w}"/>'
        )

    def dim(self, x, u, y, t, tag=""):
        self.line(x, y, u, y, GREY, 2, tag)
        for a in [x, u]:
            self.line(a, y - 9, a, y + 9, GREY, 2)
        self.text((x + u) / 2, y - 14, t, 18, INK, "middle", True)

    def dot(self, x, y, r, color, key="", stroke="none", w=1):
        self.items.append(
            f'<circle data-site="{key}" cx="{x:.6f}" cy="{y:.6f}" r="{r:.6f}" fill="{color}" stroke="{stroke}" stroke-width="{w}"/>'
        )

    def notes(self, heading, subtitle):
        self.line(55, 879, 1625, 879, LIGHT)
        self.text(64, 922, heading, 25, TEAL, bold=True)
        self.text(64, 966, subtitle, 20)

    def array(self, data, cy, mode, label=False, legend=True):
        s = self.s
        if mode in ("regions", "board"):
            key = "REGION" if mode == "regions" else "PATH"
            self.items.append(
                f'<path transform="translate(840 {cy}) scale({s})" d="{data[key]}" fill="#d4b890" fill-rule="evenodd"/>'
            )
        if legend:
            for j, r in enumerate(ROWS):
                name = ROWS[-j - 1] if mode == "mx" else r
                y = cy + (7.7 - j * 1.5) * s
                self.text(840 - 31.45 * s, y + 6, name, 17, INK, "middle", True)
                self.text(840 + 31.45 * s, y + 6, name, 17, INK, "middle", True)
            for p in data["PADS"]:
                if p["k"][0] == "F" and (int(p["k"][1:]) % 5 == 0 or p["k"] == "F1"):
                    self.text(
                        840 + p["x"] * s, cy - s * 8.15, p["k"][1:], 16, GREY, "middle"
                    )
        for p in data["PADS"]:
            x = 840 + p["x"] * s
            y = cy + p["y"] * s
            key = p["k"]
            c = TEAL if p["m"] == 0.6 else ORANGE
            if mode == "board":
                c = {"full": BLUE, "partial": RED, "none": WHITE}[p["edge"]]
            elif mode == "regions":
                c = {"full": BLUE, "partial": RED, "none": WHITE}[p["region_edge"]]
            elif mode == "matrix":
                c = RED if p["hold"] == "RESERVED_HOLD" else INK
            elif mode == "errors":
                c = TEAL if p["m"] == 0.6 else RED
            else:
                c = {
                    "cu": COPPER,
                    "paste": VIOLET,
                    "mx": BLUE,
                    "nv": TEAL,
                    "axes": GREY,
                    "frames": TEAL,
                }.get(mode, c)
            r = p["m"] / 2 if mode == "mask" else 0.25
            self.dot(x, y, r * s, c, key)
            if label:
                self.text(x, y + 18, key, 8.8, INK, "middle", False)
        if mode in ("matrix", "mx", "nv", "axes"):
            for p in data["VOIDS"]:
                x = 840 + p["x"] * s
                y = cy + p["y"] * s
                for sign in (-1, 1):
                    self.line(x - 4, y - sign * 4, x + 4, y + sign * 4, ORANGE, 2)

    def save(self, folder):
        dest = folder / f"{self.n:02}-{TITLES[self.n-1].lower().replace(' ','-')}.svg"
        dest.write_text("\n".join(self.items) + "\n</svg>\n", encoding="utf8")
        return dest


def draw(out):
    data = collect(out)
    pads = {p["k"]: p for p in data["PADS"]}
    analysis = out / "analysis"
    summary = read(analysis / "metrics.json")
    transitions = summary["regions"]["transitions"]
    for r in records(analysis / "model_comparison.csv"):
        pads[r["id"]]["region_edge"] = r["region_edge"]
    errors = records(analysis / "C03B_coordinate_results.csv")
    drawings = out / "drawings"
    drawings.mkdir(exist_ok=True)
    files = []
    for i in range(1, 11):
        source = {
            1: "DG-10653-001 v1.81 Fig 3-2 and embedded matrix   /   Allegro A05 J3 pin records   /   C03-A2 ledger",
            2: "DG v1.81 Fig 3-2   /   Molex 2034560003 A7 sheet 2   /   Allegro SYM   /   ODB++ CMP and PKG   /   RS-274X 4.5",
            3: "Molex A7 and 2048430001 A4 sheet 2   /   DG v1.81 Fig 3-2   /   NVIDIA J3 correspondence ledger",
            4: "Allegro TOP   /   Valor top features   /   l1_top.art positive flashes   /   Molex A7 sheet 2",
            5: "Allegro NV_SOLDERMASK_TOP   /   ODB++ smt   /   masktop.art   /   Molex A7 sheet 2 and AS A3 §2.3",
            6: "Allegro PASTEMASK_TOP   /   ODB++ spt   /   Molex 2028280001 AS 000 A3 p15   /   No Gerber paste image",
            7: "A05 l1_top.art and masktop.art   /   C03-A3 angular samples   /   128 segments per quadrant   /   0.001 mm display simplification",
            8: "C03-B pad_geometry.csv   /   All unordered pairs, integer squared center distances   /   Radius sums by aperture",
            9: "A05 ASCII and ODB++   /   l1_top.art and masktop.art   /   Molex A7 sheet 2   /   C03-B contact_errors.csv",
            10: "A05 Allegro J3 SYM   /   Valor CAD step CMP   /   C03-B frame matrices   /   Proposed KiCad 10.0.9 convention",
        }[i]
        s = {2: 20, 3: 16, 7: 12, 8: 240, 9: 16}.get(i, 24)
        d = Sheet(i, s, source)
        t = d.text
        if i in [1, 4, 5, 6, 10]:
            cy = 531
            d.dim(
                840 - 30.3 * s, 840 + 30.3 * s, 282, "60.600   /   extreme center span"
            )
            d.array(
                data,
                cy,
                {1: "matrix", 4: "cu", 5: "mask", 6: "paste", 10: "axes"}[i],
                i == 1,
            )
            d.line(60, cy - 7.3 * s, 60, cy + 7.7 * s, GREY)
            for y in [cy - 7.3 * s, cy + 7.7 * s]:
                d.line(52, y, 68, y, GREY)
            d.items.append(
                f'<text transform="translate(52 {cy+5}) rotate(-90)" text-anchor="middle" fill="{INK}" font-size="15">15.000</text>'
            )
            if i == 10:
                d.line(62, cy, 1610, cy, BLUE, 2)
                d.line(840, 301, 840, 817, BLUE, 2)
                for sign in [-1, 1]:
                    d.line(1610, cy, 1597, cy + sign * 6, BLUE, 2)
                    d.line(840, 817, 840 + sign * 6, 804, BLUE, 2)
                t(1605, cy - 13, "+X", 18, BLUE)
                t(858, 813, "+Y", 18, BLUE)
                d.dot(840, cy, 4, BLUE)
                d.dot(840, cy + 0.2 * s, 4, RED)
                d.line(840, cy + 0.2 * s, 880, cy + 0.2 * s, RED, 2)
            tags = {
                1: (
                    "Navy • occupied     /     Rose • reserved hold     /     Cross • empty logical probe",
                    "715 positions    ·    699 individual lands    ·    38 reserved    ·    16 omissions",
                    "Carrier row L is uppermost. Columns increase to the right. Outer four rows omit columns 1, 2, 64 and 65. No holes or nets.",
                ),
                4: (
                    "Copper • Ø0.500     /     699 distinct circular SMD lands",
                    "0.900 and 1.300 horizontal pitches    ·    1.500 row pitch    ·    0.200 stagger",
                    "No traces, planes or inter-pad links. Minimum nominal edge gap 0.400. Total isolated disk area 137.24833 mm².",
                ),
                5: (
                    "Teal • 456 × Ø0.600     /     Orange • 243 × Ø0.550",
                    "Radial openings beyond copper    ·    +0.050 and +0.025 respectively",
                    "Disk indicates an opening in mask material. Minimum nominal web 0.300. The reduced set is 0.050 below the Molex nominal diameter.",
                ),
                6: (
                    "Violet • 699 × Ø0.500     /     Radial change 0.000",
                    "Area per disk 0.196350 mm²    ·    Minimum nominal gap 0.400",
                    "Area ratio d/(4t) gives 0.984252 at 5 mil (0.127 mm) and 0.961538 at 0.130 mm. Example only. Stencil process remains open.",
                ),
                10: (
                    "Blue • placement O     /     Rose • bounding center U     /     Cross • empty probe",
                    "O = (39.500, 71.565) in E    ·    U = (0.000, +0.200) in H",
                    "H is front-local at zero placement rotation. Hx = Ex − 39.500 and Hy = 71.565 − Ey. No machine or supplier datum certification.",
                ),
            }[i]
            t(840, 851, tags[0], 21, INK, "middle", True)
            d.notes(*tags[1:])
        elif i == 2:
            d.array(data, 435, "frames")
            d.dim(234, 1446, 640, "60.600 mm across extreme centers")
            for j, (a, b, c) in enumerate(
                [
                    (
                        "A → B    /    indices",
                        "(j, i) → (j, 10 − i)",
                        "Columns unchanged. Look up by ID.",
                    ),
                    (
                        "E = F board = G    /    mm",
                        "D = F local = E − O",
                        "O = (39.500, 71.565)",
                    ),
                    (
                        "D → H    /    mm",
                        "(x, y) → (x, −y)",
                        "C zero at Molex A3 = NVIDIA L3.",
                    ),
                ]
            ):
                x = 70 + j * 522
                d.box(x, 683, 497, 156, "#edf4f6")
                t(x + 18, 725, a, 22, BLUE, bold=True)
                t(x + 18, 772, b, 21)
                t(x + 18, 811, c, 18, GREY)
            d.notes(
                "Teal centers in H    ·    29 frame pairs tested    ·    |det R| = 1",
                "U is the center of the extreme contacts. Its H ordinate is +0.200. A and B use discrete indices. Apply no metric scaling to either index.",
            )
        elif i == 3:
            for cy, name, mode, col in [
                (384, "Molex", "mx", BLUE),
                (713, "NVIDIA", "nv", TEAL),
            ]:
                d.array(data, cy, mode)
                t(67, cy - 14, name, 25, col, bold=True)
                t(67, cy + 23, "A → L" if mode == "mx" else "L → A", 20)
                t(1390, cy - 14, "First occupied", 19, GREY)
                t(1390, cy + 22, "A3" if mode == "mx" else "L3", 27, col, bold=True)
            d.notes(
                "Same carrier view    ·    Blue supplier rows    /    Teal NVIDIA rows",
                "Row identity reverses. Column identity and 1.500 row pitch stay fixed. Crosses mark voids. NVIDIA numbering is retained for all 699 sites.",
            )
        elif i == 7:
            for cy, title, mode, field in [
                (381, "B   /   Regions", "regions", "region"),
                (704, "C   /   With traces", "board", "union"),
            ]:
                d.array(data, cy, mode, legend=False)
                t(70, cy - 53, title, 26, bold=True)
                for j, (k, c) in enumerate(
                    [("full", BLUE), ("partial", RED), ("none", GREY)]
                ):
                    count = sum(r["count"] for r in transitions if r[field] == k)
                    t(70, cy + 40 * j, f"{count}  {k}", 22, c)
                t(1284, cy - 45, "Aperture edge", 21, INK, bold=True)
                for j, (k, c) in enumerate(
                    [("Full", BLUE), ("Partial", RED), ("None", WHITE)]
                ):
                    d.dot(1295, cy + j * 36 - 4, 9, c, stroke=GREY)
                    t(1318, cy + j * 36 + 3, k, 19)
            d.notes(
                "Tan copper within 64.70 × 22.00    ·    Dots classify aperture edges",
                "Strokes add partial edge coverage at 103 larger openings. Flashes alone add none. These board features are excluded from the isolated pattern.",
            )
        elif i == 8:
            origin = pads["B3"]
            pts = {}
            for k in ("A3", "A4", "B3", "B4"):
                p = pads[k]
                x = 420 + (p["x"] - origin["x"]) * s
                y = 337 + (p["y"] - origin["y"]) * s
                pts[k] = x, y
                d.dot(x, y, p["m"] * s / 2, "#cdeae7", stroke=TEAL, w=2)
                d.dot(x, y, 0.25 * s, COPPER, k)
                t(x, y + 8, k, 26, WHITE, "middle", True)
            x, y = pts["A3"]
            u, v = pts["A4"]
            d.dim(x, u, 841, f"{(u-x)/s:.3f}")
            d.dim(x + 0.3 * s, u - 0.3 * s, y - 100, "0.300")
            for r in [x, u]:
                d.line(r, y + 80, r, 823, GREY, 1)
            d.line(259, 337, 259, y)
            for r in (337, y):
                d.line(242, r, 280, r)
            t(233, 523, "1.500", 23, INK, "end")
            t(898, 295, "A3 → A4    /    minimum example", 27, INK, bold=True)
            gaps = read(analysis / "minimum_pairs.json")
            for j, (key, title) in enumerate(
                [
                    ("center", "Center distance"),
                    ("copper", "Copper edge"),
                    ("mask", "Mask web"),
                    ("paste", "Paste edge"),
                ]
            ):
                val = gaps[key]
                yy = 374 + 66 * j
                t(898, yy, title, 22)
                t(1307, yy, f'{int(val["min_nm"])/1e6:.3f}', 23, TEAL, "end", True)
                t(1558, yy, f'{val["ties"]} ties', 20, GREY, "end")
                d.line(898, yy + 18, 1558, yy + 18, LIGHT)
            for j, (k, l) in enumerate([("B3", "A3"), ("B3", "A4")]):
                dist = math.dist(pts[k], pts[l]) / s
                t(
                    898,
                    680 + 53 * j,
                    f"{k} → {l}    /    {dist:.6f} center distance",
                    22,
                    GREY,
                )
            d.notes(
                "Copper disk    /    Teal mask opening    /    Paste diameter equals copper",
                "Row offset 0.200. All 243,951 pairs include staggered and diagonal cases. Nominal edge gap = center distance − sum of radii.",
            )
        elif i == 9:
            d.array(data, 388, "errors")
            t(
                840,
                570,
                "Mask vs Molex Ø0.600    /    Teal 0 µm    •    Rose −50 µm",
                20,
                INK,
                "middle",
                True,
            )
            t(82, 629, "Center error   /   nm", 20, INK, bold=True)
            t(710, 629, "0 nm bin", 19, TEAL, bold=True)
            t(1260, 629, "Nonzero", 19, GREY, bold=True)
            t(1546, 629, "RMS", 19, GREY, "end", True)
            for j, r in enumerate(errors[:4]):
                y = 681 + 46 * j
                t(82, y, r["source"].replace("_", " "), 19)
                count = int(r["matched_positions"])
                need(
                    float(r["radial_max_abs_nm"]) == 0 and count == len(pads),
                    "Nonzero residual requires new histogram",
                )
                d.box(389, y - 18, count, 19, TEAL)
                t(1110, y, str(count), 19, TEAL)
                t(1290, y, "0", 19)
                t(1546, y, r["radial_rms_nm"], 19, GREY, "end")
            d.notes(
                "Bars count exact matches at zero    ·    699 positions per source",
                "The map shows diameter differences only. Mask RMS difference 29.480 µm. No physical residual inferred from the logical matrix or NTS drawing.",
            )
        files.append(d.save(drawings))
    pdf = fitz.open()
    with tempfile.TemporaryDirectory() as tmp:
        for svg in files:
            page = Path(tmp) / (svg.stem + ".pdf")
            subprocess.run(
                ["inkscape", str(svg), "--export-filename=" + str(page)],
                check=True,
                env={**os.environ, "SOURCE_DATE_EPOCH": "1704067200"},
            )
            with fitz.open(page) as src:
                pdf.insert_pdf(src)
    pdf.set_toc([[1, f"{i:02}   {title}", i] for i, title in enumerate(TITLES, 1)])
    pdf.save(
        out / "ORION-X64-C03-B-Geometry.pdf", garbage=4, deflate=True, no_new_id=True
    )
    pdf.close()
    print("Wrote", len(files), "SVG sheets and vector PDF")


if __name__ == "__main__":
    draw(inputs(__doc__, controlled=False).out)
