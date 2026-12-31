"""Private C04-B3 audit plates. All calculations originate in the linked evidence."""

import os, csv, json
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from PIL import Image

o = Path(os.environ["O"])
P = os.environ["P"]
for font, style in [("body", "Regular"), ("bold", "Bold")]:
    fm.registerFont(
        TTFont(font, "/usr/share/fonts/truetype/open-sans/OpenSans-" + style + ".ttf")
    )
c = Canvas(str(o / (P + "-Mating-Audit.pdf")), pagesize=(900, 630), invariant=0)
c.setTitle("ORION-X64   /   C04-B3   /   Mechanical qualification")
c.setAuthor("ORION-X64 engineering")
navy = "#152f45"
ink = "#254356"
sub = "#496275"
green = "#00796e"
orange = "#b55b0a"
red = "#aa392e"
soft = "#edf3f5"
rule = "#cbd9df"
blue = "#286da3"


def box(x, y, w, h, color):
    c.setFillColor(HexColor(color))
    c.rect(x, 630 - y - h, w, h, stroke=0, fill=1)


def txt(x, y, s, size=11, color=ink, font="body", end=False):
    width = fm.stringWidth(s, font, size)
    assert (x - width if end else x) > 0 and (x if end else x + width) < 899, (s, width)
    c.setFillColor(HexColor(color))
    c.setFont(font, size)
    (c.drawRightString if end else c.drawString)(x, 630 - y, s)


def para(x, y, s, width, size=11, limit=577, color=ink):
    for line in simpleSplit(s, "body", size, width):
        assert y <= limit, (line, y)
        txt(x, y, line, size, color)
        y += size * 1.49
    return y


def tag(x, y, s, color=green):
    txt(x, y, s, 10, color, "bold")


def fig(name, x, y, w, h):
    path = o / (name + ".png")
    iw, ih = Image.open(path).size
    k = min(w / iw, h / ih)
    c.drawImage(
        str(path), x + (w - k * iw) / 2, 630 - y - (h + k * ih) / 2, iw * k, ih * k
    )


def page(n, section, title):
    if n > 1:
        c.showPage()
    c.bookmarkPage(str(n))
    c.addOutlineEntry(title, str(n))
    box(0, 0, 900, 6, green)
    tag(40, 34, "ORION-X64    /    REV-A      +      C04-B3     /     " + section)
    txt(860, 34, "PRIVATE     /     GATE 9 HOLD", 10, red, "bold", True)
    txt(39, 78, title, 26, navy, "bold")
    box(40, 95, 820, 1, rule)
    box(40, 591, 820, 1, rule)
    txt(
        40,
        611,
        "ABDERRAHIM AKABL"
        + "     /     ENGINEERING REVIEW ONLY     •     DIMENSIONS IN mm     •     NO RELEASE",
        8.8,
        sub,
        "bold",
    )
    txt(860, 611, f"{n:02d}    /    09", 10, navy, "bold", True)


def pair(y, left, right):
    for (heading, s), x in zip((left, right), (40, 465)):
        tag(x, y, heading)
        para(x, y + 22, s, 388)


def table(x, y, widths, rows, dy=29, size=10):
    for i, row in enumerate(rows):
        box(x, y, sum(widths), dy, navy if i == 0 else soft if i % 2 else "#ffffff")
        u = x
        for word, width in zip(row, widths):
            font = "bold" if i == 0 else "body"
            assert fm.stringWidth(word, font, size) < width - 12, word
            txt(u + 7, y + dy / 2 + 3, word, size, "#ffffff" if i == 0 else ink, font)
            u += width
        y += dy


motion = json.loads((o / "motion.json").read_text())["sweep"][:6]
page(
    1, "MECHANICAL QUALIFICATION", "Carrier registered. Installed mating remains open."
)
fig("isometric", 20, 111, 523, 405)
tag(562, 139, "THE AVAILABLE ASSEMBLY")
para(
    562,
    165,
    "The Molex 203456-0003 catalogue solid fits the verified J3 projection in one proper orientation. The original NVIDIA SKU0 module moves on the existing four-axis reference.",
    292,
    12,
)
tag(562, 292, "THE LIMIT OF THE EVIDENCE", red)
para(
    562,
    317,
    "Only 314 solder-ball centers are present. The module-side connector is simplified. The fixed support example exceeds the upper comparison limit by 0.38 mm.",
    292,
    12,
)
box(558, 431, 302, 66, soft)
tag(570, 453, "NEXT EVIDENCE")
para(
    570,
    474,
    "Obtain the installed pair, seating limits and A05 hole disposition before design release.",
    277,
    10,
)
tag(40, 539, "01    /    ASSEMBLED VIEW FROM BELOW     •     d = 8.00")
para(
    40,
    560,
    "Amber shows the carrier connector at free ball tangency. The green edge is the module PCB. No carrier board, mounting holes or supports were added.",
    810,
    10,
)

page(2, "SOURCE QUALIFICATION", "One solid contains two different feature populations")
fig("balls", 38, 113, 400, 206)
fig("upper", 465, 113, 395, 206)
pair(
    344,
    (
        "BOARD FACE    /    314 BALLS",
        "628 spherical patches form 314 distinct R0.30 centers. The central omission is in the exchange model. The board retains all 699 lands.",
    ),
    (
        "MATING FACE    /    699 BENDS",
        "Each band has paired R1.00 and R1.10 faces, 0.44 wide. The 18.8 square pickup feature remains fused into the model. No compliant motion is defined.",
    ),
)
box(40, 449, 820, 1, rule)
tag(
    40,
    474,
    "MOLEX 2034560003 PSD 000 A7    /    SHEET 1     •     TRACEPARTS 90-09042024-064679 v1.0.4",
)
para(
    40,
    495,
    "The metadata links the generic AP242 solid to the 5.50 class. FreeCAD and STEPControl agree on a single valid closed shell, 16,011 faces and 6,939.415 mm³. Envelope 64.70 × 22.00, transverse planes 20.10 apart, housing height 7.65 and free projection 7.908742. The exchange uncertainty is 0.000001 mm. These ideal dimensions establish neither installed height nor supplier release revision.",
    807,
    11,
)

page(3, "REGISTRATION", "314 centers fit directly. 385 stay unverified.")
fig("land-map", 39, 106, 820, 278)
for x, word, color in [
    (55, "Green    /    314 balls", green),
    (249, "Grey    /    385 lands only", sub),
    (479, "Red    /    38 reserved", red),
    (680, "Crosses    /    16 voids", sub),
]:
    txt(x, 407, word, 10, color, "bold")
pair(
    444,
    (
        "PROPER TRANSFORM    /    STEP TO B",
        "X = y + 15.533606475, Y = −x + 118.072271771 and Z = z + 25.258741659. Of eight signed axis combinations, one proper fit survives. A reflection also fits the balls but reverses handedness. Maximum error 5.991e−9 mm, RMS 3.935e−9 mm, numerical only.",
    ),
    (
        "CONTROLLED FOOTPRINT    /    C03-D",
        "NVIDIA L3 is Molex A3. J3 (39.500, 71.565) sits 0.200 above the array midpoint. All lands and paste are Ø0.500. Mask counts are 456 at Ø0.600 and 243 at Ø0.550. All 699 bends have distinct nearest sites. Beam offsets reach 0.18 along X and 0.25 along Y. No invented ball positions.",
    ),
)

page(4, "MODULE ALIGNMENT", "The module occurrence cannot identify the mate")
fig("exploded", 34, 116, 461, 275)
tag(514, 139, "EXPLODED VIEW    /    ILLUSTRATIVE OFFSETS")
para(
    514,
    165,
    "Blue shows the actual simplified NVIDIA occurrence. Amber is the registered TraceParts solid. The lands are lowered 7 mm and the occurrence raised 12 mm for visibility only.",
    335,
)
tag(514, 272, "PRODUCTION IDENTITY STILL REQUIRED", red)
para(
    514,
    296,
    "A05 BOM K row 1463 confirms J3. The -0002 mating label at ASCII lines 368538–39 repeats J3’s NVPN. It cannot identify the module connector.",
    335,
)
fig("alignment", 31, 400, 470, 176)
para(
    514,
    420,
    "Plan section at B.Z = 4.503, d = 8.00. The 79 × 92 mount pattern places the module notch 0.005 below J3 in Y. The 64.70 × 20.10 proxy projects 4.776992 from the PCB. Molex 2048430001 A4 sheet 1 shows 4.65 and 4.91 in the 2.50 class. Compatibility remains conditional.",
    335,
    10.6,
)

page(5, "RIGID BODY SECTIONS", "Overlap is observable. Engagement is unresolved.")
tag(40, 119, "LONGITUDINAL     /     B.Y = 63.865     •     d = 8.00")
fig("length", 35, 125, 826, 171)
tag(40, 324, "TRANSVERSE     /     B.X = 10.970     •     d = 8.00")
fig("width", 28, 337, 527, 231)
for x, word, color in [
    (550, "Carrier", orange),
    (632, "Proxy", blue),
    (708, "PCB", green),
    (777, "Cover", sub),
]:
    tag(x, 324, word, color)
para(
    554,
    359,
    "Both solids contain the point (10.970, 78.992, 6.410) at all six separations, outside the pickup pad. Two further probes also overlap. The sections use tessellations. Interior tests use the reopened native BReps.",
    305,
    10.8,
)
para(
    554,
    474,
    "Intended interleaving, contact flexibility, pickup tape, solder collapse and missing mate detail prevent a functional verdict. The sample probes do not measure total collision volume.",
    305,
    10.8,
)

page(
    6, "SEPARATION AND TOLERANCE", "The free guide crosses the board plane at 7.908742"
)
fig("intervals", 39, 110, 820, 248)
table(
    40,
    380,
    [71, 104, 108, 113],
    [["d", "Guide gap", "Proxy Z min", "Cover Z min"]]
    + [
        [
            f"{v['d']:.2f}",
            f"{v['guide_to_pcb_mm']:+.6f}",
            f"{v['proxy_to_plane_mm']:.6f}",
            f"{v['cover_to_plane_mm']:.3f}",
        ]
        for v in motion
    ],
    26,
    10,
)
tag(466, 397, "REOPENED MOTION    /    SIX STATES AND RETURN")
para(
    466,
    422,
    "Both guide ends share solid interior with the module PCB at 7.85 and 7.87. Positive values apply only to the board plane. Actual Z after reflow is unknown.",
    386,
)
para(
    466,
    498,
    "All 31,904 fixed carrier vertices and 699 projected circles stayed in place. All 3,540 module vertices followed the commanded motion. Edit Study.Separation and recompute. The disk file opens at 8.00.",
    386,
)

page(7, "SUPPORT FEASIBILITY", "No fixed spacer can guarantee the example band")
para(
    40,
    124,
    "DG-10653-001 v1.81 §3.3 Table 3-1 and Molex AS A3 §2.7 p9, Fig 15 p23. Conditional demand (4.00 ±0.20) + (4.20 ±0.13) = 7.87–8.53. Even a perfect H requires H ≥4.05 and H ≤3.95. No permitted travel follows from the standoff recommendation.",
    807,
    11,
)
table(
    40,
    192,
    [171, 308, 341],
    [
        ["Alternative", "Necessary dimensional condition", "Open issue"],
        [
            "A    Tighter tolerance",
            "At ±0.13, nominal H ≥4.18 and ≤3.82",
            "No feasible fixed height, even at zero tolerance",
        ],
        [
            "B    Change datum",
            "8.00 ±0.15 total, only 0.02 left at ±0.13",
            "Verify access and competing load paths",
        ],
        [
            "C    Sort and shim",
            "At u = 0.13, pitch ≤0.04 and range ≥0.36",
            "Metrology, graded sets, retention and tilt",
        ],
        [
            "D    Adjustable",
            "0.10 + 2u range, 0.40 to target center",
            "Lock shift, calibration, load and drift",
        ],
        [
            "E    Compliant",
            "0.38 high-side relief or ±0.18 recentered",
            "No validated elastic or force envelope",
        ],
        [
            "F    New architecture",
            "Center and reduce total spread by ≥0.36",
            "Requalify bearings, stiffness and cooling",
        ],
    ],
    34,
    10.2,
)
pair(
    465,
    (
        "SELECTIVE ASSEMBLY",
        "For measured bottom stack b, use [7.85−b+u, 8.15−b−u] as the conditional support interval. Include all remaining errors in u. At u = 0.13, ten settings from 3.82 through 4.18 at 0.04 intervals just touch the limits.",
    ),
    (
        "NO SUPPORT SELECTED",
        "All four mounting stations must share a realizable plane under load. The geometric correction to center the full example ranges from −0.53 to +0.13. Dimensional accommodation gives no spring rate, preload or torque.",
    ),
)

page(8, "MOUNTING AND EVIDENCE", "Both drill instructions survive in the A05 exports")
table(
    40,
    122,
    [146, 142, 145, 177, 210],
    [
        ["Operation", "Finished size", "Count", "Layer program", "Disposition"],
        ["T10   /   ODB 20", "2.750 ±0.050", "4 plated", "TOP to BOTTOM", "Unresolved"],
        [
            "T22   /   ODB 25",
            "6.000 ±0.080",
            "4 non-plated",
            "TOP to BOTTOM",
            "Unresolved",
        ],
    ],
    30,
    10.5,
)
pair(
    246,
    (
        "DUPLICATE DRILL RULE",
        "P3737 A05 fab.art lists both. fabnotes.art notes 12 and 15 allow duplicate removal within 0.03 and identify mechanical drilling. No survivor is specified. Of ten NC drill files, only 1–10 hits these axes. The ODB++ records show no positive controlled step depth.",
    ),
    (
        "ASSEMBLY CONFIGURATION",
        "MEC25 carries an A02 reference and no-pop2 package type. Its four unnumbered points coincide with MEC14–17. M2 155-1132-000 conflicts with Concept K sheet 37. Resolve 155-1235-000 and the separate M3 cooling interface from released sections.",
    ),
)
box(40, 393, 820, 1, rule)
pair(
    423,
    (
        "SOURCE LIMITS",
        "Five available Molex PDFs, 49 pages. Static object and stream inspection found no attached geometry. The manufacturer 3D PDF was inaccessible. The SP archive exceeded the transfer limit. Its companion EE A describes a different 11 mm electrical model.",
    ),
    (
        "REQUIRED CLOSURE",
        "Obtain the production BOM, mate geometry and supplier seating data. Obtain signed A05 CAM and duplicate-hole disposition, hardware drawings and first article. Preserve the C04-B1 correction. No inferred optional holes or counterbores.",
    ),
)

page(9, "ACCEPTANCE", "Production Gate 9 remains on hold")
with (o / "C04B3_acceptance_matrix.csv").open() as f:
    rows = list(csv.DictReader(f))
for i, row in enumerate(rows):
    y = 112 + i * 35
    if i % 2 == 0:
        box(40, y, 820, 35, soft)
    tag(50, y + 21, row["id"])
    txt(78, y + 21, row["decision"], 10, navy, "bold")
    status = row["status"]
    txt(
        315,
        y + 21,
        status,
        9,
        red if status == "FAIL" else green if status.startswith("PASS") else orange,
        "bold",
    )
    para(482, y + 14, row["basis"], 365, 8.65, y + 31)
tag(40, 523, "AUDIT BOUNDARY")
summary = json.loads((o / "regression.json").read_text())["passed"]
para(
    40,
    547,
    f"{summary} automated tests passed. No skips. FreeCAD and STEPControl share the Open CASCADE kernel. Detailed values and hashes are in the private evidence bundle. No physical mating, contact validation, procurement or manufacturing authorization.",
    806,
    10.5,
)
c.save()
