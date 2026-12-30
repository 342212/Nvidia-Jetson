"""Render the private C04-B1 audit from checked measurements, lengths in mm."""

import math, json, os
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor

O = Path(os.environ["O"])


def data(name):
    return json.loads((O / (name + ".json")).read_text())


for font, file in [("R", "DejaVuSans"), ("B", "DejaVuSans-Bold")]:
    fm.registerFont(TTFont(font, "/usr/share/fonts/truetype/dejavu/" + file + ".ttf"))
prefix = "ORION-X64-C04B1-"
r = data(prefix + "Registration")
fit = r["fit"]
sites = data("kicad")["nm"]
J = r["J3"]
axes = list(fit["carrier"].values())[:4]
s = data("interval")
g = data("clearance")
c = canvas.Canvas(str(O / (prefix + "Audit.pdf")), pagesize=(860, 560), invariant=1)
c.setTitle("ORION-X64   /   Independent mechanical audit   /   REV-A")
c.setAuthor("ORION-X64 engineering · computational audit")
ink = "#102D43"
ash = "#465E70"
teal = "#007A71"
orange = "#BB421A"
blue = "#175BAD"
fog = "#F0F5F7"
light = "#C9D9E1"
white = "#FFFFFF"


def txt(x, y, z, size=11, col=ink, b=False, align="left"):
    c.setFillColor(HexColor(col))
    c.setFont("B" if b else "R", size)
    getattr(
        c,
        dict(left="drawString", mid="drawCentredString", right="drawRightString")[
            align
        ],
    )(x, 560 - y, str(z))


def line(x, y, u, v, col=light, w=1):
    c.setLineWidth(w)
    c.setStrokeColor(HexColor(col))
    c.line(x, 560 - y, u, 560 - v)


def block(x, y, w, h, col=fog):
    c.setFillColor(HexColor(col))
    c.rect(x, 560 - y - h, w, h, stroke=0, fill=1)


def circle(x, y, rad, col, fill=False, w=1.5):
    c.setStrokeColor(HexColor(col))
    c.setFillColor(HexColor(col))
    c.setLineWidth(w)
    c.circle(x, 560 - y, rad, stroke=not fill, fill=fill)


def label(x, y, t, col=ash, size=10):
    txt(x, y, t, size, col, True, "mid")


def note(y, title, text, color=teal):
    txt(552, y, title, 13, color, True)
    h = y + 19
    row = ""
    for word in text.split():
        if fm.stringWidth(row + word, "R", 11) > 264:
            txt(552, h, row, 11, ash)
            row = ""
            h += 15
        row += word + " "
    txt(552, h, row, 11, ash)
    assert h < y + 107, (title, h - y)


def page(n, title, subtitle, ref):
    if n > 1:
        c.showPage()
    block(0, 0, 860, 5, teal)
    txt(34, 32, "ORION–X64     /     REV–A      +      C04–B1", 10, teal, True)
    txt(
        826,
        32,
        f"INDEPENDENT MECHANICAL AUDIT     /     {n:02}    OF    10",
        10,
        ash,
        True,
        "right",
    )
    txt(33, 71, title, 26, ink, True)
    txt(35, 94, subtitle, 12, ash)
    block(34, 116, 492, 365, fog)
    line(34, 500, 826, 500)
    txt(34, 518, ref, 9, ash)
    txt(
        34,
        542,
        "PRIVATE     /     P3701 SKU0   ×   P3737 A05      •      DIMENSIONS IN mm      •      MODEL STUDY",
        9,
        ink,
        True,
    )
    txt(826, 542, "GATE 9   /   HOLD", 10, orange, True, "right")


def plan(x0, y0, k, pads=True):
    def point(x, y):
        return x0 + k * x, y0 - k * y

    x, y = point(-4, 96)
    block(x, y, 87 * k, 100 * k, white)
    for i, j in [(0, 1), (0, 2), (1, 3), (2, 3)]:
        line(*point(*axes[i]), *point(*axes[j]), ash, 0.8)
    for a in axes:
        u, v = point(*a)
        circle(u, v, 1.75 * k, teal)
        line(u - 8, v, u + 8, v, blue)
        line(u, v - 8, u, v + 8, blue)
    if pads:
        for dx, dy in sites.values():
            circle(*point(J[0] + dx / 1e6, J[1] - dy / 1e6), 0.25 * k, blue, True)
    return point


page(
    1,
    "Registration overlay",
    "Four measured mounting axes establish XY. The withheld connector tests orientation.",
    "STEP 600-63701-BASE-A06 + 367-0600-000A   /   Allegro PACKAGE   /   ODB++ top CMP   /   C03-B, C03-C, C03-D",
)
p = plan(146, 435, 3)
label(264, 136, "79.000   X")
txt(59, 303, "92.000   Y", 11, ash, True)
for a, n in zip(axes, ["17", "14", "15", "16"]):
    x, y = p(*a)
    txt(x + (21 if a[0] else -60), y + 4, "MEC" + n, 10, teal, True)
label(264, 463, "B plane     +X right     +Y up     +Z out")
note(
    145,
    "01    /    Reference agreement",
    "Teal rings show the module bores. The blue crosses are the carrier axes. The white extent is the 87 × 100 model envelope.",
)
note(
    267,
    "02    /    Contact field",
    "699 blue disks show reference lands lifted from KiCad. The 79 × 92 rectangle locates mounting lines only.",
    blue,
)
note(
    389,
    "03    /    Boundary",
    "The carrier outline, seating planes and production module remain unqualified. No machining geometry.",
    orange,
)

page(
    2,
    "Mounting residuals",
    "Planar Procrustes fit with proper rotation enforced. S is excluded from the four-point solve.",
    "fit.json   /   16 independent coordinate perturbations   /   errors in B   /   no production tolerances assumed",
)
p = plan(151, 425, 2.75, False)
for i, (a, e) in enumerate(zip(axes, fit["selected"]["errors"])):
    x, y = p(*a)
    circle(x, y, 13, blue)
    label(x, y + (-20 if i > 1 else 28), f"Δ {math.hypot(*e):.6f}", teal)
line(260, 247, 260, 311, light)
line(228, 279, 292, 279, light)
label(260, 272, "RMS   0.000000", ink, 13)
label(260, 300, "MAX   0.000000", ink, 13)
note(
    145,
    "01    /    Zero at model resolution",
    "Concentric markers denote zero displacement. The model center coordinates are evaluated to 0.0000001 mm.",
)
note(
    267,
    "02    /    Hold out each bore",
    "Each fit using three bores predicts the fourth. A shared shift would leave the RMS unchanged.",
    blue,
)
note(
    389,
    "03    /    Sensitivity",
    "A ±0.001 perturbation on one carrier coordinate moves the notch prediction by up to 0.000330 mm. Maximum yaw change is 0.0001793°.",
    orange,
)

page(
    3,
    "Orientation alternatives",
    "48 assignment and handedness cases. Four fit the undirected mounting rectangle.",
    "fit.json   /   blue J3   /   orange predicted S   /   green bore axes   /   views from carrier +Z",
)
for i, f in enumerate(
    sorted(
        [f for f in fit["alternatives"] if f["rms"] < 1e-6],
        key=lambda f: (f["det"] < 0, abs(f["yaw_deg"])),
    )
):
    x = 89 + 232 * (i % 2)
    y = 265 + 178 * (i // 2)
    p = plan(x, y, 1.25, False)
    u, v = p(*J)
    circle(u, v, 6, blue)
    circle(*p(J[0] + f["origin"][0], J[1] + f["origin"][1]), 3, orange, True)
    label(
        x + 50,
        y - 128,
        ("PROPER" if f["det"] > 0 else "MIRROR") + f"   {abs(f['yaw_deg']):.0f}°",
        ink,
    )
    label(x + 50, y + 21, f"S error   {math.hypot(*f['origin']):.3f}", ash)
note(
    145,
    "01    /    Proper pair",
    "Both 0° and 180° fit every bore. At 180° the connector moves to the wrong end. Its displacement is 51.125 mm.",
)
note(
    267,
    "02    /    Reflection trap",
    "The lower pair includes X reversal before yaw. One mirror also preserves the connector centerline. A mirror has determinant −1.",
    blue,
)
note(
    389,
    "03    /    Conditional uniqueness",
    "Face constraints and consistent directed axes exclude reflections. No inferred Z, tilt or supplier mate datum.",
    orange,
)

page(
    4,
    "The 5 µm discrepancy",
    "Connector location in B. The inset expands the difference between J3 and the module occurrence.",
    "DS-10662-001 v1.81 p55 Fig 7-4   /   080-1502-000_4   /   XCAF occurrence and opposed end flanks",
)
for i, (name, val, color) in enumerate(
    [
        ("J3   /   carrier placement", J[1], blue),
        ("S   /   module occurrence", J[1] + fit["selected"]["origin"][1], orange),
    ]
):
    y = 180 + i * 124
    line(80, y, 474, y, color, 2)
    txt(83, y - 10, name, 12, color, True)
    txt(474, y - 10, f"Y  {val:.6f}", 12, color, True, "right")
line(274, 181, 274, 303, ink, 1.3)
txt(286, 246, "ΔY  −0.005000", 13, ink, True)
label(280, 338, "X = 39.500000 for both datums   /   expanded Y")
block(65, 367, 430, 87, white)
for x, y in sites.values():
    circle(280 + x * 5.4e-6, 410 + (y - 200000) * 5.4e-6, 1.35, blue, True)
label(280, 471, "Separate view    /    699 sites centered at Y 71.365")
note(
    145,
    "01    /    Second witness",
    "Averaging the two end recesses independently gives −0.004999993 mm in Y. Both support the same offset.",
)
note(
    267,
    "02    /    Wrong center",
    "Using the solid box center instead gives +0.945 mm. The pad-field center also differs from the placement origin by −0.200 mm.",
    blue,
)
note(
    389,
    "03    /    Keep the residual",
    "The nominal drawing offsets explain the arithmetic. No manufactured datum conversion or acceptance tolerance follows.",
    orange,
)

page(
    5,
    "Coordinate frame graph",
    "Each solid link represents a rigid transform and its inverse. H uses a planar chart change.",
    "Registration JSON   /   B from M = (−1.500, +4.250, d)   /   rotations proper   /   d remains adjustable",
)
pos = dict(
    A=(275, 161),
    B=(275, 261),
    F=(127, 261),
    C=(127, 163),
    M=(275, 385),
    S=(441, 385),
    T=(110, 385),
    H=(442, 159),
)
pos["H"] = (54, 214)
for k in r["graphs"][0]["edges"]:
    if k[0] < k[1]:
        line(*pos[k[0]], *pos[k[1]], blue, 1.8)
line(*pos["H"], *pos["F"], orange, 2)
for key, (x, y) in pos.items():
    circle(x, y, 16, orange if key == "H" else ink, True)
    label(x, y + 4, key, white, 12)
label(281, 439, "M   STEP      B   carrier      A   assembly      T   thermal")
label(281, 459, "S   occurrence      F   footprint      C   proxy      H   KiCad")
note(
    145,
    "01    /    Graph closure",
    "Nine rigid links. Sixty directed returns per height, including backtracks. Maximum closure residual 1.78 × 10⁻¹⁵.",
)
note(
    267,
    "02    /    Lifting H",
    "H to F maps (x, y) to (x, −y, 0). All site IDs survive the inverse. S flips Y and Z together, a proper 3D rotation.",
    blue,
)
note(
    389,
    "03    /    Native verification",
    "Ten changes and reopens, seven distinct d settings. Final vertex drift below 2 × 10⁻¹⁵ mm. C and A remain conventions.",
    orange,
)

page(
    6,
    "Vertical dimensional chain",
    "The support stops at the stiffener. Measure board separation between opposed PCB surfaces.",
    "DG-10653-001 v1.81 pp10–12   /   DS-10662-001 v1.81 p54   /   Molex AS A3 §2.7   /   dimensional diagram only",
)


def z(a):
    return 425 - 28 * a


block(74, z(9.77), 410, 1.57 * 28, ink)
label(279, 181, "MODULE PCB     /     underside at d", white)
block(74, 425, 410, 36, ink)
label(279, 448, "CARRIER PCB     /     B Z = 0", white)
block(97, z(8.2), 152, 112, blue)
block(97, z(4.2), 152, 117.6, teal)
label(173, 244, "PLATE + JOINT", white)
label(173, 264, "4.00 ± 0.20", white, 14)
label(173, 360, "SPACER", white)
label(173, 380, "4.20 ± 0.13", white, 14)
block(303, z(8), 157, 224, white)
for n, h in [("2.50", 6.75), ("5.50", 2.75)]:
    label(381, z(h), n, ink, 14)
line(303, z(5.5), 460, z(5.5), ash)
line(303, z(8), 460, z(8), orange, 2)
label(279, 140, "DEMAND  8.20                  C8 CLASS  8.00", ink, 12)
note(
    145,
    "01    /    One contribution each",
    "The example combines ±0.10 cover and ±0.10 joint variation once. Board thickness and cover-to-cover span stay outside d.",
)
note(
    267,
    "02    /    Two distinct references",
    "The measured cover face is 4.11 below the STEP PCB. This is one model value. It cannot be added to the example variation.",
    blue,
)
note(
    389,
    "03    /    Unknowns",
    "Seat offsets, solder collapse, compression, bow, tilt and thermal loading lack installed bounds. Blocks denote dimensions only.",
    orange,
)

page(
    7,
    "Worst-case separation",
    "Eight independent sign combinations in the example stack. The range exceeds the effective support recommendation.",
    "interval.json   /   ±100 µm cover, ±100 µm attachment, ±130 µm spacer   /   signs below in that order",
)


def scale(d):
    return 132 + (d - 7800) * 0.47


block(scale(7850), 158, scale(8150) - scale(7850), 264, "#D2EDE9")
for x in [7850, 8000, 8150, 8300, 8450]:
    line(scale(x), 157, scale(x), 425, teal if x in [7850, 8150] else light)
    label(scale(x), 149, f"{x/1000:.2f}")
for i, (a, b, k, v, e) in enumerate(s["corners"]):
    y = 183 + i * 31
    clr = teal if 7850 <= v <= 8150 else orange
    txt(
        52,
        y + 3,
        "  ".join("+" if u > 0 else "−" for u in [a - 4000, b, k - 4200]),
        11,
        ink,
        True,
    )
    line(scale(8000), y, scale(v), y, clr, 2)
    circle(scale(v), y, 4, clr, True)
    txt(scale(v) + 8, y - 6 if v < 8000 else y + 3, f"{v/1000:.2f}", 10, clr, True)
label(280, 452, "Green band   7.85 – 8.15     /     orange   exceeds screen")
note(
    145,
    "01    /    Signed margins",
    "Demand is 8.20 ±0.33. The lower margin is +0.02 and the upper margin is −0.38. The nominal demand alone exceeds 8.15.",
)
note(
    267,
    "02    /    Separate illustration",
    "Using the DG illustration of ±0.20 still leaves a 0.33 upper excess. These two bands are alternative comparisons.",
    blue,
)
note(
    389,
    "03    /    Electrical uncertainty",
    "The DG example gives 1.50 − 0.53 = 0.97 sweep remaining. It cannot establish guaranteed wipe or retention.",
    orange,
)

page(
    8,
    "No common fixed support height",
    "Feasible spacer ranges depend on installed bottom stack B. The two extreme ranges do not intersect.",
    "DG Table 3-1   /   AS §2.7   /   fixed spacer screen   /   no probability model or hardware selection",
)


def sx(h):
    return 93 + (h - 3600) * 0.48


for h in range(3600, 4401, 200):
    line(sx(h), 168, sx(h), 411)
    label(sx(h), 158, f"{h/1000:.2f}")
for i, (key, (a, b)) in enumerate(s["conditional_shim"].items()):
    y = 211 + 82 * i
    line(sx(a), y, sx(b), y, teal, 10)
    line(sx(a + 130), y, sx(b - 130), y, ink, 10)
    label(
        (sx(a) + sx(b)) / 2,
        y - 17,
        f"B {int(key)/1000:.2f}    /    {a/1000:.2f} – {b/1000:.2f}",
        ink,
    )
for x in [3950, 4050]:
    line(sx(x), 304, sx(x), 381, orange)
line(sx(3950), 339, sx(4050), 339, orange, 2)
label(285, 331, "0.10", orange)
label(280, 437, "Teal   actual spacer interval      /      navy   nominal with ±0.13")
label(280, 459, "Orange   infeasible gap even at zero spacer variation", orange)
note(
    145,
    "01    /    Empty intersection",
    "With ±0.13 spacer variation the nominal must be at least 4.18 and at most 3.82. Even a perfect fixed spacer fails.",
)
note(
    267,
    "02    /    Revised allocation",
    "A centered design can absorb at most 0.15 total half-width. Keeping 0.13 for the spacer leaves 0.02 for all other terms.",
    blue,
)
note(
    389,
    "03    /    Conditional alternatives",
    "Measured shims or adjustment require metrology limits. A new datum or compliant mounting needs load and travel evidence.",
    orange,
)

page(
    9,
    "Two drill calls on every axis",
    "Coincident NC hits and independent layout ownership invalidate a single finished-hole interpretation.",
    "Allegro MEC14–17 + MEC25   /   ODB++ drill   /   ncdrill-1-10.tap T10 and T22   /   DS Fig 7-2   /   TDG §3.2.1",
)
p = plan(73, 380, 1.82, False)
for a in axes:
    circle(*p(*a), 5.46, orange)
for dia, col in [(6, orange), (3.5, blue), (2.75, teal)]:
    circle(379, 286, 16 * dia, col, False, 2.4)
line(273, 286, 485, 286, ash, 0.7)
line(379, 181, 379, 391, ash, 0.7)
label(379, 159, "COAXIAL OVERLAY   /   ENLARGED")
label(145, 193, "FOUR STATIONS")
for i, (title, col) in enumerate(
    [
        ("T10    Ø2.75   PTH", teal),
        ("T22    Ø6.00   NTH", orange),
        ("Module    Ø3.50", blue),
    ]
):
    label(114 + 165 * i, 446, title, col)
note(
    145,
    "01    /    Layout evidence",
    "T10 is plated ±0.05. T22 is non-plated ±0.08. A full Ø6 cut removes the smaller barrel. Obtain released fab instructions.",
    orange,
)
note(
    267,
    "02    /    Module passage",
    "Each module line clears 1.75 radially. TTP diameter is 3.70. No complete counterbore or thread definition is established.",
    blue,
)
note(
    389,
    "03    /    Separate functions",
    "DG specifies upper M3 positions. A05 uses an M2 description and conflicting identifiers. The standoff section is missing.",
    orange,
)

page(
    10,
    "What the model can establish",
    "At d = 7.85 all 19 closed solids clear the empty carrier plane. The production assembly remains unresolved.",
    "clearance.json + witness.json   /   internal solids only   /   no carrier mate or loaded cooling assembly available",
)
p = plan(110, 420, 2.7)
for i, x in enumerate([-32.35, 32.35]):
    for j, y in enumerate([-11, 11]):
        point = p(J[0] + x, J[1] + y)
        color = orange if j == 0 else teal
        line(*p(*axes[i + 2 * j]), *point, color, 2)
        circle(*point, 3, color, True)
for y in [-11, 11]:
    line(*p(J[0] - 32.35, J[1] + y), *p(J[0] + 32.35, J[1] + y), ash)
for x in [-32.35, 32.35]:
    line(*p(J[0] + x, J[1] - 11), *p(J[0] + x, J[1] + 11), ash)
label(217, 146, "11.838  /  nearest axis", teal)
label(217, 322, "32.238  /  exceeds 30", orange)
for i, (key, v) in enumerate(
    [
        ("TTP", 19.03),
        ("Cover", g["gaps"][10]["mm"]),
        ("Solid", min(a["mm"] for a in g["gaps"])),
        ("Shell", min(g["open_distances"])),
    ]
):
    txt(365, 202 + i * 49, key, 10, ash, True)
    txt(365, 222 + i * 49, f"{v:.3f}", 15, ink, True)
label(280, 456, "Corner screen   /   nominal J3 envelope          Z above B")
note(
    145,
    "01    /    Local support",
    "Two nominal corners exceed Molex guidance by 2.238. Verify lower support, compliance and deflection at mating load.",
    orange,
)
note(
    267,
    "02    /    Internal overlaps",
    "At least 17 solid pairs intersect in the simplified model. Four internal screw volumes are unreliable. Open sheets have no proven volume.",
    blue,
)
note(
    389,
    "03    /    Restricted handoff",
    "Heights rise by 0.68 at d = 8.53. No production clearance, fastener selection, procurement or manufacturing authorization.",
    orange,
)
c.save()
