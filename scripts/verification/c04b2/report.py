"""Vector reports. Run as c04b2.report after calculations."""

from pathlib import Path
import csv, json, os, math
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from .electrical import Q, path, share, cap
from .source import guard

out = Path(os.environ["O"])
prefix = "ORION-X64-C04B2-"


def read(name):
    return json.loads((out / (name + ".json")).read_text())


load = read("native_load")
force = read("mechanical")
limits = force["screen_um"]
inv = read("inventory")
with (out / (prefix + "Force-Analysis.csv")).open() as f:
    rows = list(csv.DictReader(f))
with (out / (prefix + "Contact-Analysis.csv")).open() as f:
    cases = list(csv.DictReader(f))
for a, b in [("r", "DejaVuSans"), ("b", "DejaVuSans-Bold")]:
    fm.registerFont(TTFont(a, "/usr/share/fonts/truetype/dejavu/" + b + ".ttf"))
ink = "#142E44"
slate = "#455E72"
muted = "#65788B"
blue = "#2457B1"
teal = "#006E66"
rust = "#AE411A"
mist = "#F1F5F8"
grid = "#CBDBE6"
white = "#FFFFFF"
gold = "#F7EDE4"


def start(name, title):
    global c
    c = Canvas(str(out / (prefix + name + ".pdf")), pagesize=(900, 580), invariant=1)
    c.setTitle(title)
    c.setAuthor("ORION-X64 engineering")


def rect(x, y, w, h, fill=mist):
    c.setFillColor(HexColor(fill))
    c.rect(x, 580 - y - h, w, h, fill=1, stroke=0)


def line(x, y, a, b, col=grid, width=1):
    c.setLineWidth(width)
    c.setStrokeColor(HexColor(col))
    c.line(x, 580 - y, a, 580 - b)


def dot(x, y, r, col):
    c.setFillColor(HexColor(col))
    c.circle(x, 580 - y, r, fill=1, stroke=0)


def t(x, y, value, size=11, col=ink, font="r", align=0):
    z = str(value)
    x -= align * fm.stringWidth(z, font, size)
    guard(4 <= x and x + fm.stringWidth(z, font, size) < 897, "label margin " + z)
    c.setFillColor(HexColor(col))
    c.setFont(font, size)
    c.drawString(x, 580 - y, z)


def mid(x, y, value, size=11, col=ink):
    t(x, y, value, size, col, "b", 0.5)


def page(n, title, desc, ref, total=10):
    if n > 1:
        c.showPage()
    rect(0, 0, 900, 6, ink)
    t(36, 34, "ORION–X64     /     REV–A      •      C04–B2", 11, teal, "b")
    t(
        864,
        34,
        (
            "PRIVATE     /     CONNECTOR QUALIFICATION"
            if total == 10
            else "DRAFT     /     UNSENT SUPPLIER INQUIRY"
        )
        + f"      {n:02}   /   {total:02}",
        10,
        slate,
        "b",
        1,
    )
    t(35, 75, title, 25, ink, "b")
    t(36, 101, desc, 12, slate)
    line(36, 519, 864, 519)
    t(36, 539, ref, 9.5, slate)
    t(
        36,
        563,
        (
            "COMPUTATIONAL SCREENING ONLY     /     ALL OPERATING REGIONS UNQUALIFIED"
            if total == 10
            else "ENGINEERING INFORMATION REQUEST     /     NO ORDER OR DESIGN AUTHORIZATION"
        ),
        9,
        ink,
        "b",
    )
    t(864, 563, "GATE 9    /    HOLD", 10, rust, "b", 1)


def wrap(x, y, width, text, size=11, leading=16):
    row = ""
    for word in text.split():
        if fm.stringWidth(row + word, "r", size) > width:
            t(x, y, row, size, slate)
            row = ""
            y += leading
        row += word + " "
    t(x, y, row, size, slate)
    return y


def card(x, y, w, h, title, txt, color=teal):
    rect(x, y, w, h, mist)
    rect(x, y, 3, h, color)
    t(x + 16, y + 24, title, 12, color, "b")
    end = wrap(x + 16, y + 45, w - 32, txt)
    guard(end <= y + h - 6, "card " + title)


def table(y, headers, items, widths, row=42):
    x = 36
    for k, h in zip(headers, widths):
        rect(x, y, h, 31, ink)
        t(x + 11, y + 20, k, 10, white, "b")
        x += h
    for j, item in enumerate(items):
        x = 36
        for k, h in zip(item, widths):
            u = y + 31 + row * j
            rect(x, u, h, row, mist if j % 2 == 0 else white)
            guard(fm.stringWidth(k, "r", 11) < h - 15, "column " + k)
            t(x + 11, u + row / 2 + 4, k, 11, ink)
            x += h


def chart(x, y, w, h, title, axis, xt, yt, curves, legends):
    # White field with numeric axes. All points and bounds are in the stated units.
    t(x, y, title, 13, ink, "b")
    u = x + 44
    v = y + 37
    right = x + w - 16
    bottom = y + h - 50

    def X(a):
        return u + (float(a) - xt[0]) * (right - u) / (xt[-1] - xt[0])

    def Y(a):
        return bottom - (float(a) - yt[0]) * (bottom - v) / (yt[-1] - yt[0])

    for a in xt:
        line(X(a), v, X(a), bottom, grid, 0.7)
        t(X(a), bottom + 17, f"{a:g}", 9, slate, "r", 0.5)
    for a in yt:
        line(u, Y(a), right, Y(a), grid, 0.7)
        t(u - 7, Y(a) + 3, f"{a:g}", 9, slate, "r", 1)
    for color, points in curves:
        pts = [(X(i), Y(j)) for i, j in points]
        guard(
            all(
                u - 0.01 <= i <= right + 0.01 and v - 0.01 <= j <= bottom + 0.01
                for i, j in pts
            ),
            "chart limit",
        )
        for p, q in zip(pts, pts[1:]):
            line(*p, *q, color, 2)
        for p in [pts[0], pts[-1]]:
            dot(*p, 2.6, color)
    for j, (label, color) in enumerate(legends):
        a = x + j * w / len(legends)
        line(a, y + 18, a + 14, y + 18, color, 2.4)
        t(a + 18, y + 21, label, 9.5, color, "b")
    mid((u + right) / 2, bottom + 37, axis, 10, slate)


start("Qualification", "ORION-X64 · Mirror Mezz qualification")
page(
    1,
    "Family coverage and installed identity",
    "The product specification applies to the two documented series. The production module mate remains unidentified.",
    "Molex PS A2 §§1–3  /  PSD 2034560003 A7 + 2048430001 A4 sheets 1–2  /  NVIDIA SCL p1  /  A05 BOM row 1463",
)
table(
    132,
    ["Molex MPN", "Drawing", "Sites", "Height class", "System evidence"],
    [
        ["203456-0003", "A7", "699", "5.50 mm", "P3737 A05 J3 and NVIDIA carrier list"],
        [
            "204843-0001",
            "A4",
            "699",
            "2.50 mm",
            "NVIDIA carrier list and conditional mate",
        ],
        [
            "203456-0002",
            "Missing",
            "Unknown",
            "Unknown",
            "Mating annotation only. Keep distinct.",
        ],
    ],
    [154, 108, 108, 132, 326],
)
card(
    36,
    308,
    399,
    92,
    "01    /    2028280001 PS 000",
    "Six sheets, revision A2, EC 641902, 18 August 2020. Drawing note 3 links both suffixes. Current revision unverified.",
)
card(
    452,
    308,
    412,
    92,
    "02    /    Nominal board separations",
    "Short + short gives 5 mm. Mixed gives 8 mm. Tall + tall gives 11 mm, outside the NVIDIA examples.",
    blue,
)
card(
    36,
    414,
    828,
    85,
    "03    /    Assembly evidence required",
    "080-1489-000 is associated with A05 J3 and repeated in the mating graphic. The SKU0 occurrence 080-1502-000_4 cannot identify the commercial module connector. Obtain the installed AML and revision crosswalk.",
    rust,
)

page(
    2,
    "Electrical limits and test boundaries",
    "The two copper conditions are discrete. Qualification stimuli are separate from operating limits.",
    "Molex PS A2 pp2–5 §§4–5.3 and EIA-364 methods   /   See C04B2 manufacturer requirements for all 75 entries",
)
table(
    124,
    ["Parameter", "Criterion", "Applicability"],
    [
        [
            "Working voltage",
            "<30 V AC RMS or DC",
            "Strict inequality. Verify actual potential differences.",
        ],
        [
            "Current per pin",
            "0.75 A at 1 oz, 1.2 A at 2 oz",
            "Trace copper conditions. No population guarantee.",
        ],
        [
            "Temperature",
            "−55 to +105 °C",
            "Confirm temperature reference and derating.",
        ],
        ["Initial LLCR", "≤30 mΩ", "Mated at ≤20 mV and 100 mA. EIA-364-23."],
        [
            "Resistance change",
            "≤10 mΩ from initial",
            "Specified stress tests only. Do not accumulate.",
        ],
        [
            "Insulation resistance",
            "≥1000 MΩ signal/signal",
            "500 V DC unmated. Confirm ground criterion.",
        ],
        [
            "Dielectric withstand",
            "No breakdown, leakage <5 mA",
            "500 V AC RMS for 1 min, mated adjacent terminals.",
        ],
        ["Continuity", "≤10 ns per item 4", "Shock and vibration require <10 ns."],
    ],
    [179, 235, 414],
    33,
)
card(
    36,
    434,
    828,
    69,
    "Temperature rise    /    30 °C maximum under item 5",
    "At 1 oz, test six adjacent outer-row GGSSGG sites and measure the two middle SS sites. The 2 oz layout is unspecified.",
    rust,
)

page(
    3,
    "One path under imposed current",
    "Voltage drop scales with I. Joule heating scales with I². Each curve holds resistance constant.",
    "PS A2 p3 item 1 and pp4–5 items 7–9, 11–17   /   R is a contact contribution only   /   no parallel capacity inferred",
)
amps = [Q(i, 100) for i in range(121)]
legend = [("10 mΩ", teal), ("30 mΩ", blue), ("40 mΩ", rust)]
for j in [0, 1]:
    chart(
        36 + 430 * j,
        145,
        398,
        251,
        ["Contact drop   /   mV", "Dissipation   /   mW"][j],
        "Single-path current   /   A",
        [0, 0.2, 0.4, 0.6, 0.8, 1, 1.2],
        list(range(0, [51, 61][j], 10)),
        [
            (clr, [(a, 1000 * path(a, R)[j]) for a in amps])
            for R, (_, clr) in zip([10, 30, 40], legend)
        ],
        legend,
    )
card(
    36,
    410,
    398,
    91,
    "At 0.75 A and 40 mΩ",
    "30 mV and 22.5 mW per path. At 1.2 A these become 48 mV and 57.6 mW. No rise prediction.",
    blue,
)
card(
    466,
    410,
    398,
    91,
    "Sensitivity values only",
    "10 mΩ is hypothetical. 40 mΩ combines initial and change limits once. Neither is a guaranteed hot value.",
    rust,
)

page(
    4,
    "Unequal sharing on SYS_VIN_MV",
    "NVIDIA’s 6 A at 5 V entry is a stress comparison. No operating current is assigned.",
    "DS-10662-001 v1.81 Table 7-1 p48   /   C03-D contact IDs and C02-V policy   /   conditional contact-only calculation",
)
ks = [Q(i, 100) for i in range(100, 201)]
colors = [teal, blue, rust]
chart(
    36,
    154,
    421,
    260,
    "Most loaded path   /   A",
    "Concentration k = peak / equal share",
    [1, 1.25, 1.5, 1.75, 2],
    [0, 0.5, 1, 1.5, 2, 2.5],
    [
        (col, [(k, share("SYS_VIN_MV", 6, n, k)[0]) for k in ks])
        for col, n in zip(colors, [10, 8, 5])
    ],
    [(f"n = {n}", col) for n, col in zip([10, 8, 5], colors)],
)
t(491, 154, "Physical adjacency on outer row L", 13, ink, "b")
for j, w in enumerate(inv["windows"]):
    y = 174 + 36 * j
    for i, (site, role) in enumerate(zip(w["positions"], w["roles"])):
        col = {"GND": slate, "SYS_VIN_MV": blue, "RSVD": rust}[role]
        rect(491 + 61 * i, y, 56, 29, col)
        mid(519 + 61 * i, y + 19, site, 10, white)
for i, (v, clr) in enumerate([("GND", slate), ("MV", blue), ("Reserved", rust)]):
    dot(500 + i * 108, 376, 4, clr)
    t(512 + i * 108, 380, v, 10, clr, "b")
t(491, 405, "Overlapping windows. No return assignment.", 10, slate)
card(
    36,
    429,
    828,
    74,
    "Four windows have two GND neighbors on both sides. The fifth ends at reserved L41.",
    "At n = 10, k = 1.5 the peak is 0.9 A. At n = 8, k = 1 the peak reaches 0.75 A. Neither case reproduces the test fixture.",
    rust,
)

page(
    5,
    "Resistance sensitivity and conditional envelope",
    "The right chart compares per-pin currents against the two rating references. Copper weight alone cannot qualify a design.",
    "PS A2 §4.2 and item 5   /   nonlinear thermal response, neighboring loads and copper process remain unbounded",
)
chart(
    36,
    147,
    398,
    249,
    "Dissipation   /   mW",
    "Assumed resistance   /   mΩ",
    [10, 15, 20, 25, 30, 35, 40],
    [0, 10, 20, 30, 40, 50, 60],
    [
        (clr, [(r, 1000 * path(Q(amp), r)[1]) for r in [10, 20, 30, 40]])
        for amp, clr in zip(["0.6", "0.9", "1.2"], colors)
    ],
    list(zip(["0.6 A", "0.9 A", "1.2 A"], colors)),
)
chart(
    466,
    147,
    398,
    249,
    "Mean share at pin limit   /   A",
    "Concentration k = peak / equal share",
    [1, 1.25, 1.5, 1.75, 2],
    [0, 0.25, 0.5, 0.75, 1, 1.25],
    [(col, [(k, cap(cu) / k) for k in ks]) for cu, col in [(1, blue), (2, teal)]],
    [("1 oz comparison", blue), ("2 oz comparison", teal)],
)
card(
    36,
    407,
    398,
    94,
    "Interpretation",
    "At k = 1.5 the mean reference falls to 0.50 A or 0.80 A. Above a curve the peak exceeds its pin rating. Below is still unqualified.",
    rust,
)
card(
    466,
    407,
    398,
    94,
    "Thermal evidence needed",
    "Obtain R(T), actual copper, duty, airflow, nearby return paths, thermal coupling and hot-contact data. No assumed derating curve.",
)

page(
    6,
    "Three supply groups under stress comparison",
    "Each group is evaluated separately at the positive DS Table 7-1 entry. The 40 mΩ cases illustrate resistance sensitivity.",
    "NVIDIA DS-10662-001 v1.81 pp48–49 Tables 7-1 and 7-2   /   C04-B2 Contact Analysis   /   no return or trace losses",
)
selected = []
for g, n, k in [
    ("SYS_VIN_HV", 39, 1),
    ("SYS_VIN_HV", 19, 1.5),
    ("SYS_VIN_MV", 10, 1),
    ("SYS_VIN_MV", 10, 1.5),
    ("SYS_VIN_MV", 8, 1.5),
    ("SYS_VIN_MV", 5, 1.5),
    ("PMIC_BBATT", 1, 1),
]:
    (a,) = [
        v
        for v in cases
        if v["scenario"].startswith("DS")
        and v["group"] == g
        and int(v["effective"]) == n
        and float(v["peak_factor"]) == k
        and v["assumed_mOhm"] == "40"
        and v["trace_oz"] == "1"
    ]
    selected.append(
        [g, a["group_A"], str(n), str(k)]
        + [
            f"{float(a[key]):.5g}"
            for key in ["peak_A", "peak_drop_mV", "peak_heat_mW", "sum_path_heat_mW"]
        ]
    )
table(
    125,
    ["Rail", "Group A", "n", "k", "Peak A", "Peak mV", "Peak mW", "Sum mW"],
    selected,
    [150, 100, 57, 55, 105, 116, 120, 125],
    33,
)
card(
    36,
    402,
    401,
    101,
    "Reading the comparison",
    "HV at 20 V and MV at 5 V are stress entries. D37 is the single optional RTC path. No normal demand or simultaneous operation is assumed.",
    blue,
)
card(
    455,
    402,
    409,
    101,
    "Return paths excluded",
    "All 245 direct GND sites retain their own restrictions. J62 is separate. Do not infer equal return sharing, a loop drop or a group current limit.",
    rust,
)

page(
    7,
    "Load cases and force definitions",
    "Force limits describe tests. No assembly torque, installed preload or axial compliance is derived.",
    "Molex PS A2 p4 items 6–10   /   EIA-364-13, -04, -09, -28 and -27   /   conditional normalization by 699 positions",
)
for j, (header, num, condition, col) in enumerate(
    [
        (
            "AVERAGE MATING",
            f"≤ {force['mate_avg_max_N']:.3f} N",
            "0.350 N/pin maximum",
            teal,
        ),
        (
            "AVERAGE UNMATING",
            f"≥ {force['unmate_avg_min_N']:.3f} N",
            "0.045 N/pin minimum",
            blue,
        ),
        ("LOCAL CONTACT NORMAL", "≥ 0.200 N/pin", "Nominal deflection", rust),
    ]
):
    x = 36 + j * 280
    rect(x, 127, 268, 110, mist)
    mid(x + 134, 151, header, 10, col)
    mid(x + 134, 189, num, 21, col)
    mid(x + 134, 217, condition, 11, slate)
card(
    36,
    251,
    405,
    111,
    "Moving averages    /    25 ±6 mm/min",
    "Assume full-connector force normalized by 699. The mating ceiling does not bound the instantaneous peak. The withdrawal floor supplies no extraction ceiling.",
)
card(
    459,
    251,
    405,
    111,
    "Deflection test    /    25.4 ±0.20 mm/min",
    "The magnitude of nominal deflection is absent. Contact normals have individual directions. Do not sum as axial load or sustained clamping force.",
    rust,
)
card(
    36,
    376,
    828,
    120,
    "Durability, vibration and shock",
    "Up to 100 mating cycles at ≤10/min. Random vibration at 3.1 g across 20–500 Hz for 15 min, three axes. Mechanical shock at 30 g, 11 ms half sine, 18 total across ±X, ±Y and ±Z. Resistance change ≤10 mΩ from initial. Vibration and shock discontinuities must remain below 10 ns. Hardware testing is outstanding.",
    blue,
)

page(
    8,
    "The eccentric fixture load",
    "Rigid statics only. Apply a hypothetical 244.650 N downward resultant at the J3 reference.",
    "Disposable FreeCAD readback + 699 KiCad sites   /   P3737 A05 axes   /   units in mm and N   /   no FEA",
)
rect(36, 126, 380, 378, mist)


def p(x, y):
    return (110 + x * 2.9, 456 - y * 2.9)


for a, b in [
    ((0, 0), (79, 0)),
    ((0, 92), (79, 92)),
    ((0, 0), (0, 92)),
    ((79, 0), (79, 92)),
]:
    line(*p(*a), *p(*b), slate, 1.2)
r = next(
    v
    for v in rows
    if v["point"] == "J3"
    and v["q_case"] == "separable"
    and v["comparison"] == "mate_mean_ceiling"
)
for pt, name in zip(load["axes"], ["17", "15", "14", "16"]):
    x, y = p(*pt)
    value = float(r["MEC" + name + "_N"])
    dot(x, y, math.sqrt(value) * 1.25, teal)
    mid(x, y + (-23 if pt[1] else 26), f"MEC{name}    {value:.2f} N", 10, teal)
x, y = p(*load["J3"])
dot(x, y, 6, rust)
mid(x, y - 14, "J3    (39.500, 71.565)", 10, rust)
line(x, y + 6, x, 322, rust, 1.4)
line(x - 11, 322, x + 11, 322, rust)
t(x + 12, 294, "25.565", 10, rust)
mid(224, 352, "79 × 92 support pattern", 11, slate)
mid(224, 371, "Illustration with q = ab", 10, slate)
card(
    432,
    126,
    432,
    118,
    "Moment balance    /    B frame",
    "About the rectangle center the load produces −6.254 N·m about X. The upper pair carries 190.31 N and the lower pair 54.34 N. Stiffness determines individual reactions.",
)
card(
    432,
    255,
    432,
    117,
    "Independent positional check",
    "With equal site loading the centroid is (39.82518, 71.365). KiCad and FreeCAD agree. The true center of pressure needs measurement.",
    blue,
)
card(
    432,
    383,
    432,
    121,
    "Support conflict",
    "Two preliminary corners lie 32.238 mm from the nearest axis. Check backside tooling and PCB strain. Conflicting carrier drill instructions prevent a verified support model.",
    rust,
)

page(
    9,
    "The fixed support still fails",
    "The product specification adds force limits. It supplies no new axial allowance for the mixed 8 mm study.",
    "Molex AS A3 §§2.6–2.9 and Fig 15   /   NVIDIA DG-10653-001 v1.81 pp10–13   /   C04-B1 integer corner audit",
)


def zx(x):
    return 211 + (x - 7.75) * 730


rect(36, 135, 828, 192, mist)
for x in [7.8, 7.9, 8, 8.1, 8.2, 8.3, 8.4, 8.5, 8.6]:
    line(zx(x), 172, zx(x), 301, grid)
    mid(zx(x), 160, f"{x:.2f}", 10, slate)
for y, title, l, h, clr in [
    (203, "Comparison", 7.85, 8.15, teal),
    (271, "Support demand", limits["low"] / 1000, limits["high"] / 1000, rust),
]:
    t(55, y + 4, title, 12, ink, "b")
    line(zx(l), y, zx(h), y, clr, 11)
    mid(zx(l), y + 23, f"{l:.2f}", 10, clr)
    mid(zx(h), y + 23, f"{h:.2f}", 10, clr)
    dot(zx((l + h) / 2), y, 3, white)
mid(453, 317, "Board separation in mm    /    white dot = nominal", 10, slate)
card(
    36,
    346,
    405,
    140,
    "+0.02 lower margin    /    −0.38 upper margin",
    "4.00 ±0.20 installed example plus 4.20 ±0.13 gives 8.20 ±0.33. Even an exact fixed spacer would need ≥4.05 and ≤3.95. The feasible intersection is empty.",
    rust,
)
card(
    459,
    346,
    405,
    140,
    "Lateral and axial limits differ",
    "AS Fig 17 gives rigid offset ±0.15 in X and Y. The −0.005 Y residual remains a datum comparison. Demand beyond the support recommendation cannot be assigned to elastic stroke.",
    blue,
)

page(
    10,
    "Evidence required before integration",
    "Ten prior evidence groups reviewed. One partially resolved, nine open, none closed.",
    "C04B2 remaining evidence register   /   restricted reference study   /   no physical tests or independent human sign-off",
)
table(
    125,
    ["Groups", "Status", "Request"],
    [
        [
            "03",
            "Partial",
            "PS A2 verified. Confirm revision, engaged count and axial limits.",
        ],
        [
            "01–02",
            "Open",
            "Assembly and FAB, AML, 203456-0002 disposition and suffix drawing.",
        ],
        [
            "04–05",
            "Open",
            "Supplier STEP, terminal datums, reflow seating and coplanarity.",
        ],
        [
            "06–07",
            "Open",
            "606 fabrication release, MEC25 disposition and standoff sections.",
        ],
        [
            "08–09",
            "Open",
            "Mounting GD&T, thread, clamp, cooling and thermal stack limits.",
        ],
        [
            "10",
            "Open",
            "Populated assembly, local support, bending and clearance evidence.",
        ],
    ],
    [109, 120, 599],
    35,
)
card(
    36,
    383,
    403,
    119,
    "No supplier STEP accepted",
    "Molex access was blocked. Retained CAD contains only the simplified NVIDIA module and project references. Authentic model registration remains open.",
    rust,
)
card(
    456,
    383,
    408,
    119,
    "Electrical data also required",
    "Request per-rail waveforms, exact Cu conditions, concurrent loading, derating, mutual heating and end-of-life path data. No purchase or production approval.",
)
c.save()

start("Supplier-Inquiry", "ORION-X64 · Engineering evidence request")
for i, (name, desc, items) in enumerate(
    [
        (
            "Molex    /    Mirror Mezz engineering",
            "Please provide controlled documents or revision-specific written limits for the following questions.",
            [
                (
                    "01    /    Part applicability",
                    "Confirm the latest 2028280001 PS 000 and AS issues, applicability to 203456-0003 and 204843-0001, and the status, drawing and any substitution record for 203456-0002.",
                ),
                (
                    "02    /    CAD and stack",
                    "Provide authentic STEP, A3 and terminal maps, seat datums, post-reflow joint and coplanarity limits. Identify permitted board separation, usable wipe, compression and overtravel for each approved pair.",
                ),
                (
                    "03    /    Current and temperature",
                    "Clarify PS item 5 return paths, loaded neighbors, the 2 oz pattern, copper geometry and ambient reference. Supply current derating versus active count, layout and temperature, and hot/path resistance boundaries.",
                ),
                (
                    "04    /    Force and service",
                    "Confirm the averaging denominator at 699 positions, peak insertion and extraction curves, nominal deflection, retention and allowable sustained load. Include qualification samples, deviations and the item 2 ground criterion.",
                ),
            ],
        ),
        (
            "NVIDIA    /    Module and carrier engineering",
            "Please identify the controlled release for the commercial Jetson AGX Orin 64GB production assembly.",
            [
                (
                    "01    /    Installed pair",
                    "Provide assembly/FAB, populated connector AML, relevant PCNs and STEP equivalence. Cross-reference 080-1489-000, 080-1502-000_4 and the P3737 A05 J3 mating annotation 203456-0002.",
                ),
                (
                    "02    /    Drilling and hardware",
                    "Provide the released A05 606 fabrication hole table and ECO for MEC25 versus MEC14–17. Resolve Ø2.75 plated and Ø6 non-plated coincidence. Include 155-1132-000 and 155-1235-000 sections and actual population.",
                ),
                (
                    "03    /    Installed support",
                    "Clarify bottom-plate and attachment tolerance, loaded support height and adjustment, TTP stack, fastener engagement, board deflection, thermal limits and accepted axial range for the DG Table 3-1 example.",
                ),
                (
                    "04    /    Electrical profiles",
                    "Provide HV and MV per-mode waveforms including transient, startup and concurrent demand. Confirm validated distribution across supplies and returns, D37 limits and the commercial J62 and L53 dispositions.",
                ),
            ],
        ),
    ],
    1,
):
    page(
        i,
        name,
        desc,
        "Please include document identifiers, applicable revisions, effective dates and any redistribution restrictions.",
        2,
    )
    for j, (title, body) in enumerate(items):
        card(36, 124 + 97 * j, 828, 87, title, body, blue if j % 2 else teal)
c.save()
