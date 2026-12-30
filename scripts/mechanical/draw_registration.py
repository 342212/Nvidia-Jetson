"""Draw dimensioned plates over true orthographic renders and OCCT sections."""

import json, sys, math
from pathlib import Path
import fitz
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit

P = "ORION-X64-C04A-"
navy, teal, red, ink, gray, light = (
    "112F45",
    "007875",
    "B0392B",
    "203D50",
    "496877",
    "EEF4F6",
)
font, bold = "DejaVu", "DejaVuBold"


def color(c):
    return HexColor("#" + c)


def text(x, y, t, size=12, fill=ink, weight=font, center=False):
    w = pdfmetrics.stringWidth(t, weight, size)
    if center:
        x -= w / 2
    if x < 0 or x + w > 1080:
        raise ValueError((x, w, t))
    c.setFillColor(color(fill))
    c.setFont(weight, size)
    c.drawString(x, y, t)


def rect(x, y, w, h, col):
    c.setFillColor(color(col))
    c.rect(x, y, w, h, fill=1, stroke=0)


def line(x, y, u, v, col=teal, lw=1):
    c.setStrokeColor(color(col))
    c.setLineWidth(lw)
    c.line(x, y, u, v)


def dot(x, y, r=3, col=teal):
    c.setFillColor(color(col))
    c.circle(x, y, r, stroke=0, fill=1)


def dim(x, y, u, v, caption, off=11):
    line(x, y, u, v)
    ang = math.atan2(v - y, u - x)
    for a, b, sign in [(x, y, 1), (u, v, -1)]:
        for d in [-0.37, 0.37]:
            line(
                a, b, a + sign * 6 * math.cos(ang + d), b + sign * 6 * math.sin(ang + d)
            )
    if abs(u - x) < 1e-4:
        c.saveState()
        c.translate(x - off, (y + v) / 2)
        c.rotate(90)
        c.setFont(bold, 12)
        c.setFillColor(color(teal))
        c.drawCentredString(0, 0, caption)
        c.restoreState()
    else:
        text((x + u) / 2, y + off, caption, 12, teal, bold, True)


def tag(x, y, u, v, t):
    w = pdfmetrics.stringWidth(t, bold, 11) + 16
    end = u + w if x > u + w / 2 else u
    line(x, y, end, v + 10, "E0832A", 1.35)
    dot(x, y, 3, "E0832A")
    rect(u, v, w, 21, navy)
    text(u + 8, v + 6, t, 11, "FFFFFF", bold)


def plate(i, title, subtitle, notes, bar=None):
    rect(0, 669, 1080, 51, navy)
    text(38, 689, "ORION-X64    /    REV-A      +      C04-A", 14, "FFFFFF", bold)
    text(476, 689, "MECHANICAL REGISTRATION     /     PRIVATE", 11, "C5E6EC", bold)
    text(966, 689, f"{i:02d}   /   10", 13, "FFFFFF", bold)
    text(37, 625, title, 26, navy, bold)
    text(38, 602, subtitle, 12, gray)
    rect(38, 97, 720, 480, light)
    y = 574
    for head, body in notes:
        line(784, y, 1041, y, teal, 2)
        text(784, y - 23, head, 14, teal, bold)
        y -= 46
        for row in simpleSplit(body, font, 12, 249):
            text(784, y, row, 12)
            y -= 17
        y -= 19
    assert y > 61, (i, y)
    line(38, 74, 1040, 74, "A4BEC9")
    text(
        38,
        50,
        "NVIDIA   /   245-13701-0000-000_ASM     •     SKU0 SIMPLIFIED     •     2023-01-31     /     P3737 A05",
        10,
        gray,
        bold,
    )
    text(
        38,
        28,
        "Millimeters   /   Orthographic reference   /   Read stated dimensions. No manufacturing scale.",
        10,
        gray,
    )
    text(788, 50, "PROVISIONAL    /    GATE 9 HOLD", 12, red, bold)
    text(788, 28, "No supplier mating or physical fit approval", 11, red)


def scale(s, n=10):
    x, y = 55, 117
    line(x, y, x + s * n, y, navy, 1.6)
    for a in [x, x + s * n]:
        line(a, y - 4, a, y + 4, navy)
    text(x + s * n + 7, y - 3, f"{n} mm", 10, navy, bold)


def cad(name):
    c.drawImage(str(raw / (P + name + ".png")), 38, 97, 720, 480)


def render_sections(data):
    for j, a in enumerate(data):
        if j == 0:
            plate(
                8,
                "Thermal plate and lower cover",
                "A–A   /   M plane Y = 35.250   /   view from −Y    /    +X right, +Z up   /   d = 8.00",
                [
                    (
                        "Section A–A",
                        "Open CASCADE intersected each imported solid with the cutting plane. Profiles retain their native proportions. Curved boundaries are sampled with 0.004 mm deflection.",
                    ),
                    (
                        "Face datums",
                        "The modeled upper face is 11.18 above the module PCB underside. The cover face is 4.11 below it. Their difference is 15.29 mm.",
                    ),
                    (
                        "Thermal limit",
                        "NVIDIA DS v1.81 Fig 7-3 gives 15.29 ±0.42 across covers. Flatness, TIM compression, cooler load and production applicability remain open.",
                    ),
                ],
            )
        else:
            plate(
                9,
                "Vertical separation and connector projection",
                "B–B   /   M plane X = 41.000   /   view from +X    /    +Y right, +Z up   /   d = 8.00",
                [
                    (
                        "Section B–B",
                        "The dashed red trace comes from the open shell. The neighboring connector solid has its own boundary. The actual carrier mate is unknown.",
                    ),
                    (
                        "Model extremes",
                        "At d = 8.00 the lowest connector solid is at 3.223 and the shell reaches 2.890 in B. Neither establishes a component allowance or guaranteed projection.",
                    ),
                    (
                        "C8 support risk",
                        "The support interval extends 0.38 beyond the upper recommendation. Axial wipe, contact travel, collapse, clamp load, bow and tilt remain unresolved.",
                    ),
                ],
            )
        s = 6.15 if j else 6.65
        X = lambda x: 398 + (x - (41.75 if j else 41)) * s
        Z = lambda z: 276 + (z + 8) * s
        for profile in a["faces"]:
            p = c.beginPath()
            for ring in profile["rings"]:
                p.moveTo(X(ring[0][0]), Z(ring[0][1]))
                for x, z in ring[1:]:
                    p.lineTo(X(x), Z(z))
                p.close()
            c.setFillColor(color(profile["fill"]))
            c.setStrokeColor(color(navy))
            c.setLineWidth(0.48)
            c.drawPath(p, fill=1, stroke=1, fillMode=0)
        c.setDash([3, 2])
        for trace in a["open_edges"]:
            for p, q in zip(trace, trace[1:]):
                line(X(p[0]), Z(p[1]), X(q[0]), Z(q[1]), red, 2)
        c.setDash([])
        line(67, 276, 732, 276, teal, 1.7)
        text(302, 255, "B plane   /   Z = 0", 12, teal, bold)
        tag(351, Z(11.18), 248, 470, "TTP side   /   Z = 19.18")
        tag(247, Z(0), 92, 208, "PCB underside   /   Z = 8.00")
        if not j:
            dim(711, Z(-4.11), 711, Z(11.18), "15.29")
            tag(451, Z(-4.11), 420, 210, "Cover   /   Z = 3.89")
        else:
            tag(X(58.11), Z(-5.11), 510, 206, "Open shell   /   section trace")
        for z in (0, -8):
            line(68, Z(z), 90, Z(z))
        dim(74, Z(-8), 74, Z(0), "d = 8.00")
        text(
            62,
            539,
            "TRUE SECTION   /   horizontal and vertical scales equal",
            11,
            navy,
            bold,
        )
        scale(s)
        c.showPage()


def draw():
    plate(
        1,
        "Module registration study",
        "Isometric   /   simplified SKU0 module over the carrier reference   /   nominal d = 8.00",
        [
            (
                "Reference position",
                "The four mounting axes align at 0° yaw. The projected connector origin remains 0.005 mm below the J3 pivot in carrier Y. This residual is retained.",
            ),
            (
                "What moves",
                "Edit Study → Separation in the FreeCAD document. The module, its occurrence markers and the thermal reference move together. The carrier and all 699 projections stay fixed.",
            ),
            (
                "Reading the geometry",
                "Teal lines show mounting axes. The translucent plane represents a datum only. The original carrier connector body is unavailable. No installed mate is modeled.",
            ),
        ],
    )
    cad("Isometric")
    text(60, 543, "B = A   /   +Z toward module", 12, navy, bold)
    text(60, 117, "AXONOMETRIC    /    nominal study position", 10, gray, bold)
    c.showPage()
    for top in (True, False):
        m = 1 if top else -1
        s = 480 / 134
        X = lambda a: 398 + (a - 39.5) * s * m
        Y = lambda b: 337 + (b - 46) * s
        if top:
            plate(
                2,
                "Four-axis reference",
                "Top   /   from +Z    /    +X right, +Y up   /   carrier frame B",
                [
                    (
                        "Axis correspondence",
                        "MEC17 is the candidate carrier origin. MEC14 lies along +X and MEC15 along +Y. The projected mounting pattern spans 79 × 92 mm.",
                    ),
                    (
                        "Rigid fit",
                        "Four-axis XY residual is zero at the recorded precision. Fitting only three axes predicts the fourth within 1.5 × 10⁻¹⁴ mm.",
                    ),
                    (
                        "Symmetry check",
                        "A 180° rotation also maps the rectangle onto itself. The off-center connector rejects it by 51.125 mm. Hole coincidence alone is insufficient.",
                    ),
                ],
            )
        else:
            plate(
                3,
                "Connector-side projection",
                "Bottom   /   from −Z    /    +X left, +Y up   /   carrier plane hidden",
                [
                    (
                        "Opposing view",
                        "The viewing direction reverses horizontal screen order. The imported solid retains its handedness. The gold overlay shows the mathematical land projection.",
                    ),
                    (
                        "Connector evidence",
                        "STEP occurrence 080-1502-000_4 has its origin at the projected notch midpoint. It cannot establish the installed production connector part number.",
                    ),
                    (
                        "Registration limit",
                        "Viewed through Z, the projected disks may conceal connector features. Use the viewer to isolate the lands and the module. No solder joint is represented.",
                    ),
                ],
            )
        cad("Top" if top else "Bottom")
        if top:
            for x in (0, 79):
                line(X(x), Y(92) + 8, X(x), 535)
            dim(X(0), 530, X(79), 530, "79.00")
            dim(210, Y(0), 210, Y(92), "92.00")
            for y in (0, 92):
                line(205, Y(y), X(0) - 9, Y(y))
            for x, y, label in [
                (0, 0, "MEC17"),
                (79, 0, "MEC14"),
                (0, 92, "MEC15"),
                (79, 92, "MEC16"),
            ]:
                tag(X(x), Y(y), 277 if x == 0 else 455, 139 if not y else 466, label)
        else:
            tag(X(39.5), Y(71.565), 590, 480, "J3 projection")
            tag(X(0), Y(0), 570, 169, "MEC17")
            tag(X(79), Y(92), 106, 500, "MEC16")
        scale(s)
        c.showPage()
    for front in (True, False):
        span = 75 if front else 78
        width = 87 if front else 100
        s = 480 / span
        plate(
            4 if front else 5,
            "Front elevation" if front else "Side elevation",
            ("From −Y   /   +X right" if front else "From +X   /   +Y right")
            + "   /   +Z up   /   d = 8.00   /   frame B",
            [
                (
                    "Reference span",
                    f"The simplified module spans {width}.00 mm along this view. The thin line at Z = 0 is a reference surface. Its extent has no board design meaning.",
                ),
                (
                    "Envelope evidence",
                    "The closed connector region extends to −4.777 in M. The additional open shell reaches −5.11. The full measured span is 16.29. The nominal data sheet lists 16.0.",
                ),
                (
                    "Height interpretation",
                    "Open shells are hidden in this elevation. Section B–B records their contribution separately. Keep imported scale and obtain the correct commercial envelope.",
                ),
            ],
        )
        cad("Front" if front else "Side")
        for x in [398 - s * width / 2, 398 + s * width / 2]:
            line(x, 429, x, 474)
        dim(398 - s * width / 2, 468, 398 + s * width / 2, 468, f"{width}.00")
        tag(406, 337 - 7 * s, 410, 196, "B   /   Z = 0")
        tag(222, 337 + (19.18 - 7) * s, 108, 522, "Top face   /   Z = 19.18")
        scale(s)
        c.showPage()
    plate(
        6,
        "J3 and the projected notch",
        "Oblique underside detail   /   projection overlay   /   measurement inset from exact coordinates",
        [
            (
                "Datum check",
                "Notch flanks lie at Y 66.56 and 68.06 in M. Their midpoint at 67.31 maps to 71.560 in B. The J3 placement is at 71.565.",
            ),
            (
                "Retained Y difference",
                "S minus J3 = −0.005 mm. Including this held-out datum with the four fitted mounting axes gives 0.002236 mm RMS.",
            ),
            (
                "Projection",
                "The gold disks belong to the carrier. The nominal mating gap remains unqualified. No terminal map follows from overlap in this view.",
            ),
        ],
    )
    cad("Connector")
    rect(52, 109, 692, 52, navy)
    text(68, 140, "PIVOT   /   B coordinates", 11, "98DFD4", bold)
    text(
        68,
        120,
        "J3   (39.500, 71.565)          S projected   (39.500, 71.560)          ΔY   −0.005 mm",
        13,
        "FFFFFF",
        bold,
    )
    c.showPage()
    plate(
        7,
        "Mounting-axis registration",
        "MEC17 detail   /   oblique orthographic projection   /   no fastener selected",
        [
            (
                "Model extraction",
                "Teal marks the axis of the PCB-like body’s cylindrical feature. In M it passes through (1.50, −4.25). In B this is (0, 0).",
            ),
            (
                "Different holes",
                "The DS v1.81 module hole is Ø3.50 ±0.20. A05 has plated Ø2.750 ±0.050 carrier holes. No carrier hole is created here.",
            ),
            (
                "Hardware conflict",
                "A05 layout M2 descriptions and DG §3.4 M3 instructions need an assembly cross-section. A single hole diameter cannot specify both hardware interfaces.",
            ),
        ],
    )
    cad("Mount")
    text(55, 542, "MEC17    /    AXIS ONLY", 12, teal, bold)
    c.showPage()
    render_sections(json.loads((work / "sections.json").read_text()))
    plate(
        10,
        "Carrier datums and land projection",
        "Vector plan   /   right-handed carrier frame B   /   +X right, +Y up",
        [
            (
                "B ← M",
                "Translation = (−1.500, +4.250, d) mm. Identity rotation. Roll and pitch assume parallelism. Axis locations do not set d.",
            ),
            (
                "H → F",
                "Lift KiCad (x, y) to (x, −y, 0). Preserve the J3 pivot 0.200 mm above the land-array midpoint. This lift applies only to 2D coordinates.",
            ),
            (
                "C8 support interval",
                "7.87 to 8.53 versus a recommended 7.85 to 8.15. The 0.38 upper excess is a screening result. The installed connector, motion and loading remain unknown.",
            ),
        ],
    )
    s = 3.65
    X = lambda a: 398 + (a - 39.5) * s
    Y = lambda b: 337 + (b - 46) * s
    for x in (0, 79):
        line(X(x), Y(0), X(x), 531, gray, 0.6)
    for y in (0, 92):
        line(206, Y(y), X(79), Y(y), gray, 0.6)
    for x in (0, 79):
        for y in (0, 92):
            dot(X(x), Y(y), 6, teal)
            dot(X(x), Y(y), 2, "FFFFFF")
    for x, y in json.loads((work / "pads.json").read_text()).values():
        dot(X(x), Y(y), s * 0.25, navy)
    line(X(7.45), Y(71.56), X(71.55), Y(71.56), red, 0.65)
    tag(X(39.5), Y(71.565), 588, 465, "F   /   J3")
    tag(X(0), Y(0), 104, 133, "B   /   MEC17")
    dim(X(0), 531, X(79), 531, "79.00")
    dim(206, Y(0), 206, Y(92), "92.00")
    dim(X(0), Y(51), X(39.5), Y(51), "39.500")
    line(X(39.5), Y(51), X(39.5), Y(71.565))
    dim(565, Y(0), 565, Y(71.565), "71.565", -16)
    for y in (0, 71.565):
        line(X(79) + 7, Y(y), 572, Y(y))
    text(311, 135, "699 lands   /   Ø0.500", 12, navy, bold)
    scale(s)
    c.showPage()


if __name__ == "__main__":
    work, raw, out, fonts = map(Path, sys.argv[1:])
    for family, suffix in [(font, ""), (bold, "-Bold")]:
        pdfmetrics.registerFont(
            TTFont(family, str(fonts / ("DejaVuSans" + suffix + ".ttf")))
        )
    dest = out / (P + "Registration.pdf")
    c = Canvas(str(dest), pagesize=(1080, 720), invariant=1)
    c.setTitle("ORION-X64 • C04-A • Mechanical registration")
    c.setAuthor("ORION-X64 engineering")
    draw()
    c.save()
    pdf = fitz.open(dest)
    for page, name in zip(
        pdf,
        (
            "Isometric",
            "Top",
            "Bottom",
            "Front",
            "Side",
            "Connector",
            "Mount",
            "Thermal-Section",
            "Stack-Section",
            "Datums",
        ),
        strict=True,
    ):
        page.get_pixmap(matrix=fitz.Matrix(2.5, 2.5)).save(out / (P + name + ".png"))
        if page.number >= 7:
            (out / (P + name + ".svg")).write_text(page.get_svg_image())
