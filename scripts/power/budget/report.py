"""Compose the D01-B decision plates from retained, validated study tables."""

from pathlib import Path
import os, csv, json, math
import fitz
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor

root = Path(__file__).resolve().parents[3]
a = root / "engineering/power/budget"
w, o, x = (Path(os.environ[k]) for k in "WOX")
out = x / "art"
out.mkdir(exist_ok=True)


def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def pick(data, **criteria):
    def ok(r, k, v):
        return r[k] == v if isinstance(v, str) else float(r[k]) == v

    result = [r for r in data if all(ok(r, k, v) for k, v in criteria.items())]
    assert len(result) == 1, (criteria, len(result))
    return result[0]


budget = rows(o / "budget.csv")
thermal = rows(o / "ORION-X64-D01B-Thermal-Budget.csv")


def sample(i=12, l="high", v=24, t=25, data=budget):
    return pick(
        data,
        scenario=f"S{i:02}",
        point=l,
        voltage_V="NA" if i in (19, 20) else v,
        temperature_C=t,
    )


def num(r, k, d=2, m=1):
    return f"{float(r[k])*m:.{d}f}"


def val(r, k):
    return float(r[k])


for name, suffix in [("R", "Regular"), ("B", "Bold")]:
    fm.registerFont(
        TTFont(name, "/usr/share/fonts/truetype/open-sans/OpenSans-" + suffix + ".ttf")
    )
c = canvas.Canvas(str(out / "body.pdf"), pagesize=(1200, 840))
navy, teal, blue, amber, red, muted, rule, light, white = (
    "#102F43",
    "#007661",
    "#175F9E",
    "#9C540E",
    "#AA352D",
    "#466274",
    "#C8D9DE",
    "#EFF5F6",
    "#FFFFFF",
)


def box(x, y, w, h, col):
    c.setFillColor(HexColor(col))
    c.rect(x, 840 - y - h, w, h, stroke=0, fill=1)


def line(x, y, x2, y2, col=rule, width=1):
    c.setStrokeColor(HexColor(col))
    c.setLineWidth(width)
    c.line(x, 840 - y, x2, 840 - y2)


def txt(x, y, s, size=16, col=navy, font="R", span=1100, align="left"):
    s = str(s)
    width = fm.stringWidth(s, font, size)
    if width > span:
        size *= span / width
        width = span
    assert (
        size >= 10.9
        and x >= 0
        and y <= 824
        and (x + width <= 1199 if align == "left" else x >= width)
    ), (len(titles), s, size)
    c.setFont(font, size)
    c.setFillColor(HexColor(col))
    (c.drawString if align == "left" else c.drawRightString)(x, 840 - y, s)


def wrap(x, y, s, span, size=16, step=23, col=muted):
    text = ""
    for word in s.split():
        test = (text + " " + word).strip()
        if fm.stringWidth(test, "R", size) > span:
            txt(x, y, text, size, col)
            text = ""
            y += step
        text = (text + " " + word).strip()
    txt(x, y, text, size, col)
    return y


titles = []


def page(title, subtitle, source, state="CONDITIONAL"):
    if titles:
        c.showPage()
    titles.append(title)
    n = len(titles)
    box(0, 0, 1200, 51, navy)
    box(0, 0, 11, 51, teal)
    txt(
        44,
        33,
        "ORION-X64    /    REV-A     +     D01-B      •      POWER ENGINEERING",
        15,
        white,
        "B",
    )
    txt(
        1156,
        33,
        f"{state}     /     {n:02}",
        15,
        "#FFDCA7" if state != "FAILED" else "#FFBCAC",
        "B",
        360,
        "right",
    )
    txt(44, 104, title, 35, navy, "B")
    txt(44, 138, subtitle, 18, muted)
    line(44, 778, 1156, 778)
    txt(44, 807, source, 13, muted, "R", 780)
    txt(
        1156,
        807,
        "PRELIMINARY     /     GATE 8 FAIL     /     GATE 9 HOLD",
        13,
        navy,
        "B",
        328,
        "right",
    )


def note(x, y, w, h, title, text, col=teal, sz=16):
    box(x, y, w, h, light)
    box(x, y, 5, h, col)
    txt(x + 19, y + 30, title, 18, col, "B", w - 38)
    last = wrap(x + 19, y + 58, text, w - 38, sz, sz + 7)
    assert last < y + h - 5, (title, last, y + h)


def metrics(y, data):
    width = (1112 - 16 * (len(data) - 1)) / len(data)
    for i, (label, v, col) in enumerate(data):
        xx = 44 + i * (width + 16)
        box(xx, y, width, 96, light)
        txt(xx + 15, y + 28, label, 14, muted, "B", width - 30)
        txt(xx + 15, y + 74, v, 32, col, "B", width - 30)


def table(x, y, widths, head, data, h=38, z=16, left=(0,), alert=()):
    for i, row in enumerate([head] + data):
        yy = y + h * i
        box(
            x,
            yy,
            sum(widths),
            h,
            (
                navy
                if not i
                else ("#FBEDE7" if i - 1 in alert else (light if i % 2 else white))
            ),
        )
        assert len(widths) == len(row)
        xx = x
        for j, (s, span) in enumerate(zip(row, widths)):
            leftside = j in left
            txt(
                xx + 10 if leftside else xx + span - 10,
                yy + h * 0.5 + z * 0.34,
                s,
                z if i else min(z, 14),
                white if not i else (red if i - 1 in alert else navy),
                "B" if not i or not j else "R",
                span - 20,
                "left" if leftside else "right",
            )
            xx += span
    line(x, yy + h, x + sum(widths), yy + h)


def bars(x, y, w, values, maxval, step=52, mark=None, labels=155):
    left = x + labels
    scale = (w - labels - 87) / maxval
    for i, (label, v, col) in enumerate(values):
        yy = y + step * i
        txt(x, yy + 18, label, 15, navy, "B", labels - 12)
        box(left, yy, scale * maxval, 24, light)
        box(left, yy, scale * v, 24, col)
        txt(x + w, yy + 18, f"{v:.2f}", 16, col, "B", 82, "right")
    if mark:
        line(left + scale * mark, y - 6, left + scale * mark, yy + 31, amber, 2)


def flow(y, nodes):
    w = (1112 - 32 * (len(nodes) - 1)) / len(nodes)
    for i, (title, amount, desc) in enumerate(nodes):
        x = 44 + i * (w + 32)
        box(x, y, w, 126, navy if i == 0 else light)
        for off, s, z, col in [
            (31, title, 15, muted),
            (74, amount, 28, teal),
            (105, desc, 14, navy),
        ]:
            txt(
                x + 14,
                y + off,
                s,
                z,
                white if not i else col,
                "R" if off == 105 else "B",
                w - 28,
            )
        if i:
            for dx, dy in [(-27, 0), (-13, -6), (-13, 6)]:
                line(x + dx, y + 63 + dy, x - 6, y + 63, teal, 2)


def twin(y, h, l, r):
    note(44, y, 548, h, *l)
    note(608, y, 548, h, *r)


tiers = ["low", "mid", "high"]
hot = sample(12, "high", 19, 50)
mid = sample(12, "mid", 19, 50)
stress = sample(13, "high", 19, 50)
page(
    "How much power reaches the carrier?",
    "NVIDIA Jetson AGX Orin 64GB   /   Commercial module   •   Conditional S12 middle case at 19 V and 50 °C",
    "Owner G11–14   /   POWER_BUDGET_METHOD.md   /   budget.csv, S12 mid and high, S13 high",
    "REVIEW_REQUIRED",
)
flow(
    175,
    [
        ("Adapter terminals", num(mid, "adapter_W") + " W", "DC output plane"),
        (
            "After cable",
            f"{val(mid,'adapter_W')-val(mid,'wire_W'):.2f} W",
            "Two conductors",
        ),
        ("Protected bus", num(mid, "bus_W") + " W", "Inlet, protection, PCB"),
        ("Consumers", num(mid, "load_W") + " W", "After stages and contacts"),
    ],
)
metrics(
    334,
    [
        ("OWNER CEILING", "240 W", navy),
        ("BEFORE 25% RESERVE", "192 W", teal),
        ("S12 HIGH DEMAND", "248.50 W", red),
        ("S13 HIGH STRESS", "341.50 W", red),
    ],
)
twin(
    460,
    164,
    (
        "What the calculation verifies",
        "A single 25% reserve raises this middle estimate to 174.49 W. All 1,068 calculated rows agree with an independent numerical model. The upper sensitivity exceeds the source ceiling.",
    ),
    (
        "What remains unknown",
        "Actual simultaneous demand, supply response, cable temperature, installed connector heating and cooling are unqualified. The second short-gap interruption fails the study target.",
        amber,
    ),
)
note(
    44,
    649,
    1112,
    104,
    "How to read these plates",
    "VERIFIED refers to software checks. CONDITIONAL depends on stated inputs. HYPOTHETICAL includes unresolved integration. FAILED identifies a missed threshold. UNKNOWN inputs and REVIEW_REQUIRED decisions remain open.",
    blue,
)
page(
    "Distribution by power domain",
    "S12 high   /   19 V, 50 °C   •   All columns are watts   •   Bias and common return heat are charged once",
    "LOAD_REGISTER.csv   /   SIMULTANEITY_MATRIX.csv   /   budget.csv, S12 high",
)
rr = []
for k, desc in [
    ("INPUT", "Input housekeeping"),
    ("AO", "Always-on group"),
    ("HV", "Module HV • 12 V"),
    ("MV", "Module MV • 5 V"),
    ("IO", "Peripheral group"),
]:
    rr.append(
        [desc]
        + [num(hot, k + j + "_W", 3) for j in ("", "_contact", "_loss", "_bias", "_up")]
    )
rr.append(
    ["Total"]
    + [num(hot, k + "_W", 3) for k in ["load", "contact", "conversion", "bias", "bus"]]
)
table(
    44,
    174,
    [275, 147, 159, 173, 145, 213],
    ["Consumer boundary", "Load", "Contacts", "Conversion", "Bias", "Protected bus"],
    rr,
    43,
)
flow(
    502,
    [
        ("Terminal input", num(hot, "adapter_W") + " W", "Includes feed loss"),
        ("Protected bus", num(hot, "bus_W") + " W", "Four biased groups"),
        ("Net demand", num(hot, "load_W") + " W", "Module + local + export"),
    ],
)
txt(
    44,
    675,
    "Consumer allocation     /     60.00 W module     +     65.45 W carrier loads     +     74.50 W external loads",
    20,
    teal,
    "B",
)
wrap(
    44,
    715,
    "The 80/20 module split and 85% stage efficiencies are sensitivity inputs. No SV contribution is credited. Separate D37 backup drain, off-state leakage and actual rail demands remain unknown.",
    1096,
)
page(
    "Where the 63 register entries belong",
    "41 subsystem sheets   /   54 load envelopes, seven stages, one backup and one reserve   •   Links show shared ownership",
    "LOAD_COVERAGE.csv   /   LOAD_REGISTER.csv   •   SUB-11 and SUB-21 share existing owners. No hardware implemented.",
    "VERIFIED",
)
coverage = rows(a / "LOAD_COVERAGE.csv")
for i, chunk in enumerate([coverage[:21], coverage[21:]]):
    table(
        44 + i * 566,
        165,
        [53, 202, 291],
        ["ID", "Subsystem", "Linked entries"],
        [
            [
                r["subsystem"][-2:],
                r["name"],
                r["linked"]
                .replace("HV_STAGE MV_STAGE SOCKET", "HV/MV stages + socket")
                .replace("CPU_HV CPU_MV BACKUP", "CPUs + RTC"),
            ]
            for r in chunk
        ],
        26.4,
        14,
        (0, 1, 2),
    )
txt(610, 747, "CPUs = module HV and MV load entries. RTC = backup.", 13, muted)
page(
    "Coincident loads across 31 snapshots",
    "24 V at 25 °C except S22 at 50 °C   •   Adapter watts unless marked * for storage bus watts   •   Highlight above 240 W",
    "OPERATING_SCENARIOS.csv   /   Scenarios.csv   •   Low, mid and high are simultaneous sensitivity sets. Physical maxima are unknown.",
)
scenarios = rows(a / "OPERATING_SCENARIOS.csv")
for i, chunk in enumerate([scenarios[:16], scenarios[16:]]):
    rr = []
    for r in chunk:
        j = int(r["id"][1:])
        storage = j in (19, 20)
        rr.append(
            [r["id"] + ("*" if storage else ""), r["title"]]
            + [
                num(
                    sample(j, t, 24, 50 if j == 22 else 25),
                    "bus_W" if storage else "adapter_W",
                    1,
                )
                for t in tiers
            ]
        )
    table(
        44 + 566 * i,
        169,
        [68, 244, 78, 78, 78],
        ["ID", "Activity", "Low", "Mid", "High"],
        rr,
        29.5,
        14,
        (0, 1),
        [j for j, r in enumerate(rr) if float(r[-1]) > 240],
    )
wrap(
    44,
    712,
    "S13 is hypothetical. All other rows require integration evidence. S19 and S20 have no adapter credit. The complete matrix assigns each of 63 entries to every snapshot, including disabled loads and non-additive stages.",
    1095,
    16,
)
page(
    "Continuous demand and pulse exposure",
    "Adapter output   /   Low-line hot sweep at 19 V and 50 °C   •   The amber line marks the 192 W reserve boundary",
    "budget.csv   /   PULSES.md   /   periodic.csv   •   Loads are examples. Duty cycles remain unknown.",
)
txt(44, 190, "Demand at the adapter  /  W", 20, navy, "B")
bars(
    44,
    221,
    664,
    [
        (
            f"S{i}   {p}",
            val(sample(i, p, 19, 50), "adapter_W"),
            red if p == "high" else (teal if i == 12 else blue),
        )
        for i in (12, 13)
        for p in tiers
    ],
    360,
    49,
    192,
    118,
)
note(
    748,
    180,
    408,
    161,
    "S12   /   Conditional",
    "Concurrent storage, cameras, Ethernet, USB and display. The slot and radio are excluded. High demand exceeds 240 W.",
    teal,
)
note(
    748,
    361,
    408,
    161,
    "S13   /   HYPOTHETICAL",
    "Extra radio, slot, switch allowance, audio and SD. High demand also exceeds the 300 W stress reference.",
    amber,
)
table(
    44,
    552,
    [187] + [154] * 6,
    ["Pulse width", "1 ms", "10 ms", "20 ms", "100 ms", "1 s", "10 s"],
    [
        ["300 W energy (J)", "0.30", "3", "6", "30", "300", "3,000"],
        ["Above 240 W (J)", "0.06", "0.60", "1.20", "6", "60", "600"],
    ],
    38,
)
wrap(
    44,
    705,
    "At periods of 2, 5, 10 and 100 pulse widths, 60 of 144 replenishment cases have an energy deficit. Source overload duration, foldback, current limit, recovery and repetition remain unknown. No 300 W capability is assumed.",
    1100,
)
feed = rows(o / "feed.csv")


def path(p, v, ohm=0.01):
    return pick(feed, point_W=p, voltage_V=v, length_m=2, ohm_m=ohm, temperature_C=50)


volts = (19, 24, 28)
page(
    "A watt changes meaning across the cable",
    "50 °C conductor proxy   /   Two 2 m legs at 10 mΩ/m each at 25 °C   •   73.93 mΩ total hot path",
    "INPUT_POWER_FEASIBILITY.md   /   feed.csv   •   V refers to adapter output. The high receiving-voltage root is used.",
)
txt(44, 189, "Forward calculation    /    Hold adapter output at 240 W", 20, teal, "B")
table(
    44,
    209,
    [176, 229, 232, 217, 258],
    ["Source", "Current (A)", "Feed loss (W)", "Bus (W)", "Bus at 192 W input (W)"],
    [
        [
            f"{v} V",
            num(path(240, v), "at_source_A", 3),
            f"{240-val(path(240,v),'delivered_W'):.3f}",
            num(path(240, v), "delivered_W", 3),
            num(path(192, v), "delivered_W", 3),
        ]
        for v in volts
    ],
    40,
)
txt(
    44,
    416,
    "Inverse calculation    /    Require 240 W on the protected bus",
    20,
    blue,
    "B",
)
table(
    44,
    436,
    [176, 229, 232, 217, 258],
    ["Source", "Current (A)", "Bus voltage (V)", "Bus (W)", "Required input (W)"],
    [
        [
            f"{v} V",
            num(path(240, v), "at_load_A", 3),
            num(path(240, v), "high_V", 3),
            "240.000",
            num(path(240, v), "required_source_W", 3),
        ]
        for v in volts
    ],
    40,
)
note(
    44,
    631,
    1112,
    119,
    "Apply the reserve only at the adapter",
    "Pbus = I × (Vsource − I × R). At 19 V, a 240 W source delivers 228.204 W to the bus. Supplying 240 W there instead requires 253.121 W at the adapter before any continuous reserve. Stage and connector losses sit downstream.",
    amber,
)
page(
    "Current rises as source voltage falls",
    "Fixed adapter outputs on the left   /   Fixed 240 W bus demand on the right   •   The two tests use different constraints",
    "feed.csv   /   budgets.csv   /   INPUT_POWER_FEASIBILITY.md   •   Constant power model. No dynamic stability claim.",
)
txt(44, 193, "Adapter current  /  A", 20, navy, "B")
txt(636, 193, "Drop across both legs and distribution  /  V", 20, navy, "B")


def chart(x, y, width, height, ticks, series, dec):
    def xp(v):
        return x + 48 + (v - 19) * (width - 72) / 9

    def yp(v):
        return y + height - v * height / ticks[-1]

    for t in ticks:
        line(xp(19), yp(t), xp(28), yp(t))
        txt(x + 34, yp(t) + 5, t, 14, muted, "R", 34, "right")
    for v in volts:
        txt(xp(v) - 12, yp(0) + 28, f"{v} V", 14, navy, "B")
    for j, (name, color, fn) in enumerate(series):
        xx = x + 7 + (width // 3) * j
        box(xx, y - 39, 16, 8, color)
        txt(xx + 23, y - 30, name, 14, color, "B")
        for v1, v2 in zip(volts, volts[1:]):
            line(xp(v1), yp(fn(v1)), xp(v2), yp(fn(v2)), color, 2.5)
        for v in volts:
            yy = yp(fn(v))
            box(xp(v) - 4, yy - 4, 8, 8, color)
            txt(
                xp(v) - 14,
                yy + (18 if j == 0 else -8),
                f"{fn(v):.{dec}f}",
                13,
                color,
                "B",
            )


chart(
    44,
    278,
    486,
    263,
    [0, 4, 8, 12, 16, 20],
    [
        (f"{p} W", col, lambda v, p=p: p / v)
        for p, col in zip([192, 240, 300], [teal, blue, amber])
    ],
    2,
)
chart(
    636,
    278,
    486,
    263,
    [0, 0.5, 1, 1.5, 2],
    [
        (f"{int(r*1000)} mΩ/m", col, lambda v, r=r: v - val(path(240, v, r), "high_V"))
        for r, col in zip([0.005, 0.01, 0.02], [teal, blue, amber])
    ],
    2,
)
twin(
    610,
    142,
    (
        "Modeled current demand",
        "The 19 V S13 high estimate draws 17.974 A. The separate 300 W bus test reaches 17.742 A with 117.86 mΩ total path resistance.",
        amber,
    ),
    (
        "Drop is nonlinear",
        "At 50 °C the cable resistance scales by 1.09825. Add 30 mΩ fixed. Verify hot contacts, return path, receiving floor and load steps at minimum voltage.",
        blue,
    ),
)
page(
    "Module contacts share current unevenly",
    "Prescribed sharing   /   k = 1.25 times mean   •   40 mΩ per effective site   •   25 °C comparison",
    "Molex 2028280001 PS 000 A2 §§4–5   /   contacts.csv   /   landing.csv   •   EL005 and EL006 remain separate stress checks.",
    "REVIEW_REQUIRED",
)
contacts = rows(o / "contacts.csv")
rr = []
for group, n, desc in [
    ("HV_SPLIT", 39, "HV high split"),
    ("MV_SPLIT", 10, "MV high split"),
    ("COMMON_SPLIT", 20, "Effective returns"),
    ("EL006_ONLY", 10, "EL006 stress only"),
    ("EL006_ONLY", 8, "EL006 reduced sites"),
]:
    r = pick(
        contacts,
        case=group,
        n=n,
        model="PRESCRIBED",
        temperature_C=25,
        typical_ohm=0.04,
        peak_factor=1.25,
    )
    rr.append(
        [
            desc,
            r["current_A"],
            n,
            num(r, "peak_A", 3),
            num(r, "drop_V", 2, 1000),
            num(r, "hottest_W", 2, 1000),
            num(r, "loss_W", 2, 1000),
        ]
    )
table(
    44,
    179,
    [234, 120, 95, 145, 159, 184, 175],
    ["Group", "Total A", "Sites", "Peak A", "Peak mV", "Peak site mW", "Group mW"],
    rr,
    43,
    16,
    alert=(4,),
)
twin(
    465,
    156,
    (
        "0.75 A is a fixture comparison",
        "The 6 A, ten-site stress reaches this reference exactly. Eight sites exceed it. Six adjacent 1 oz fixture contacts do not establish a simultaneous group rating.",
        amber,
    ),
    (
        "Measured sharing is needed",
        "Equal voltage across one 10 mΩ site and nine 30 mΩ sites gives 0.60 A on the first site at 2.4 A total. Uniform sharing predicts only 0.24 A.",
        blue,
    ),
)
wrap(
    44,
    674,
    "At 30 mΩ, high-split MV and a shared 20-site return consume 21 mV together. This leaves 229 mV before regulation, ripple, plane drop, sensing and transient errors. Keep J62 separate and L53 reserved. Test current distribution and installed temperature rise.",
    1100,
    17,
)
page(
    "Conversion heat follows both load and efficiency",
    "S12   /   24 V and 25 °C   •   Constant group efficiencies and incremental bias are hypotheses",
    "POWER_BUDGET_METHOD.md   /   budget.csv   /   drivers.csv   •   Grouped stages have no selected regulator.",
)
rr = []
for level in tiers:
    r = sample(12, level)
    rr.append(
        [level.title(), num(r, "eta", 0, 100) + "%"]
        + [
            num(r, k + "_W", 3)
            for k in ("load", "contact", "conversion", "bias", "bus", "adapter")
        ]
    )
table(
    44,
    180,
    [134, 96, 134, 143, 158, 117, 155, 175],
    [
        "Tier",
        "η",
        "Loads W",
        "Contacts W",
        "Conversion W",
        "Bias W",
        "Bus W",
        "Adapter W",
    ],
    rr,
    44,
)
txt(44, 416, "High tier   /   Conversion loss by group in watts", 20, navy, "B")
bars(
    44,
    452,
    560,
    [
        (k, val(hot, k + "_loss_W"), col)
        for k, col in [("AO", blue), ("HV", teal), ("MV", teal), ("IO", blue)]
    ],
    25,
    52,
    labels=76,
)
note(
    651,
    402,
    505,
    244,
    "Check the accounting boundary",
    "Group input = (load + assigned contact heat) / η + bias. Subtract load, heat and bias to isolate conversion loss. INPUT is direct. At 0.15 W per active group, four groups draw 0.60 W bias. Measure light-load curves and avoid adding bias to a curve that already includes it.",
    blue,
)
wrap(
    44,
    700,
    "The rows vary efficiency and load together. The spread is a sensitivity interval. For a causal comparison hold load fixed, then change the shared efficiency setting in the explorer.",
    1100,
)
page(
    "Stored energy sets the first hold-up limit",
    "240 W delivered for 20 ms   /   16 V loaded floor   •   Initial voltage is open-circuit voltage",
    "TRANSIENTS.md   /   hold.csv   /   504 bridge cases   •   Storage sizing remains conditional on actual cutoff and path.",
)
metrics(
    172,
    [
        ("OUTPUT ENERGY", "4.80 J", navy),
        ("IDEAL AT 24 V", "30.00 mF", teal),
        ("ADVERSE AT 24 V", "59.96 mF", amber),
    ],
)
holds = rows(w / "sim/hold.csv")
rr = []
for corner in ["IDEAL", "ETA", "ESR", "TOL", "ADVERSE"]:
    trial = [
        pick(
            holds, delivered_W=240, initial_open_V=v, terminal_floor_V=16, corner=corner
        )
        for v in volts
    ]
    r = trial[0]
    rr.append(
        [
            corner,
            num(r, "eta", 0, 100),
            num(r, "esr_ohm", 1, 1000),
            num(r, "available", 2, 100),
        ]
        + [num(z, "nominal_F", 3, 1000) for z in trial]
    )
table(
    44,
    302,
    [172, 120, 155, 170, 165, 165, 165],
    [
        "Case",
        "η (%)",
        "ESR (mΩ)",
        "Available (%)",
        "19 V (mF)",
        "24 V (mF)",
        "28 V (mF)",
    ],
    rr,
    38,
)
twin(
    563,
    186,
    (
        "Ideal energy balance",
        "C = 2Pt / (Vstart² − Vfloor²). With 30 mF and 300 W the ideal interval falls to 16 ms. For real storage, solve P / η = I(Vopen − I × ESR) until the loaded floor is reached.",
    ),
    (
        "A bridge cannot guarantee shutdown",
        "Confirm initial charge, bank tolerance, bias, aging, temperature, pulse current, ESR, discharge and path efficiency. Validate software shutdown separately against measured energy.",
        amber,
    ),
)
page(
    "A short recharge fails the second interruption",
    "S19 high   /   235.855 W at the bus, 25 °C   •   Effective 40 mF, 20 mΩ ESR, direct discharge, 16 V loaded floor",
    "interruption.csv   /   findings.json   /   Independent quadrature and inversion   •   Eight of 36 trains fail.",
    "FAILED",
)
d = json.loads((x / "findings.json").read_text())["outage"]
flow(
    179,
    [
        ("Initial charge", "24.000 V", "11.520 J stored"),
        ("After 20 ms", "18.374 V", "6.752 J remaining"),
        ("5 A for 20 ms", "20.874 V", "8.714 J restored state"),
        ("Needed for retry", "22.460 V", "Minimum second start"),
    ],
)
txt(44, 371, "Available hold-up   /   ms", 20, navy, "B")
bars(
    44,
    402,
    640,
    [
        (s, val(d, k) * 1000, col)
        for s, k, col in [
            ("First event", "first_s", teal),
            ("Second event", "second_s", red),
            ("First, no ESR", "zero_esr_s", blue),
            ("First, η = 90%", "extra_90pct_path_s", blue),
        ]
    ],
    30,
    46,
    20,
)
txt(44, 617, "Amber line    /    20 ms preliminary requirement", 15, amber, "B")
note(
    722,
    344,
    434,
    278,
    "Recovery thresholds",
    "At 5 A, allow at least 32.688 ms to serve the second event. To replace a full event indefinitely from 24 V, allow 45.0094 ms between outages or 11.2524 A in 20 ms. The minimum idealized period at 5 A is 65.0094 ms. Verify source and charger limits under live load.",
    red,
)
wrap(
    44,
    682,
    "The first event uses 4.717 J at the load plus 0.051 J in ESR. Open voltage rises by I × gap / C during recharge. With a 20 ms gap, only 1.962 J returns to the bank. Less charge raises discharge current and drives successive events toward cutoff.",
    1100,
    17,
)
page(
    "How much heat stays inside?",
    "19 V, 50 °C   /   Adapter output less external loads and two-leg cable heat   •   All figures in watts",
    "Thermal-Budget.csv   /   THERMAL_BUDGET_METHOD.md   •   Carrier heat includes fan consumption.",
    "CONDITIONAL",
)
rr = []
for i, p in [(12, "mid"), (12, "high"), (13, "high"), (14, "high"), (25, "high")]:
    r = sample(i, p, 19, 50, thermal)
    rr.append(
        [f"S{i}  {p}"]
        + [
            num(r, k + "_W")
            for k in [
                "adapter",
                "external",
                "wire",
                "carrier_heat",
                "module_heat",
                "enclosure_heat",
            ]
        ]
    )
table(
    44,
    178,
    [135, 153, 159, 151, 157, 172, 185],
    ["Case", "Input", "Exported", "Cable", "Carrier", "Module", "Inside"],
    rr,
    40,
)
txt(44, 473, "S12 high   /   Heat retained inside the enclosure", 20, navy, "B")
r = sample(12, "high", 19, 50, thermal)
slices = [
    ("Module", 60, navy),
    ("Local loads", val(r, "local_consumers_ex_fans_W"), blue),
    ("Stages", val(r, "conversion_W") + val(r, "bias_W"), teal),
    ("Fans", val(r, "fan_pair_W"), amber),
    (
        "Path",
        sum(val(r, k + "_W") for k in ["board", "contact", "inlet", "protection"]),
        muted,
    ),
]
xx = 44
for j, (name, p, col) in enumerate(slices):
    ww = 1112 * p / val(r, "enclosure_heat_W")
    box(xx, 498, ww, 50, col)
    xx += ww
    box(44 + j * 221, 575, 12, 12, col)
    txt(64 + j * 221, 587, f"{name}   {p:.2f} W", 15, col, "B")
assert abs(xx - 1156) < 0.01
note(
    44,
    631,
    1112,
    115,
    "A locked fan changes airflow as well as electrical demand",
    "S25 only changes electrical loading. Check tach response, blocked intake, failed rotor and common controller faults under sustained workload. Measure local air, module, power stages and connector temperatures together.",
    amber,
)
page(
    "When no positive cooling resistance works",
    "50 °C ambient   /   Unbalanced workload proxy θjp = 0.77 K/W   •   All 70 nonpositive cases retained",
    "NVIDIA TDG-10943-001 v1.3 pp5, 7–9   /   thermal-limits.csv   /   thermal-exceptions.csv   •   Steady-state screens only.",
    "FAILED",
)
rr = []
for r in json.loads((x / "findings.json").read_text())["cooling"]:
    q, t, j = [int(r[k]) for k in ("module_W", "rise_K", "target_C")]
    rr.append([q, t, 50 + t, j, f"{(j-50-t)/q-.77:.4f}", r["count"]])
table(
    44,
    180,
    [160, 180, 178, 195, 230, 169],
    [
        "Module W",
        "Air rise K",
        "Local °C",
        "SoC target °C",
        "Max plate–air K/W",
        "Cases",
    ],
    rr,
    37,
    16,
    alert=tuple(range(5)),
)
txt(
    44,
    454,
    "Maximum plate-to-air resistance = min [ (80 − Tin) / Q,  (Ttarget − Tin) / Q − θjp ]",
    22,
    navy,
    "B",
)
wrap(
    44,
    495,
    "At 60 W with 50 °C entering air, the plate alone allows 0.500 K/W. The 99 °C die screen limits this to 0.457 K/W balanced or 0.047 K/W unbalanced. The 97 °C comparison is a stricter example.",
    1108,
    17,
)
twin(
    570,
    181,
    (
        "Why these cases fail",
        "The internal rise alone exhausts the assumed temperature budget. Even an ideal plate at local air temperature is too warm. Reduce heat or inlet temperature and verify actual workload distribution.",
        red,
    ),
    (
        "Where the model ends",
        "The 70 cases are five groups within 4,320 inequalities. Typical θjp is workload dependent. Short events need initial temperature and transient thermal impedance before inferring an actual overtemperature.",
        blue,
    ),
)
page(
    "Which demands still fit after reserve?",
    "19 V and 50 °C   /   Each cell shows candidate continuous rating minus 1.25 × adapter demand in watts",
    "thresholds.csv   /   sensitivity.csv   /   budget.csv   •   Candidate ratings are comparisons only. No adapter selected.",
)
rr = []
for i in (12, 13):
    for p in tiers[1:]:
        r = sample(i, p, 19, 50)
        rr.append(
            [f"S{i}   {p}", num(r, "adapter_W"), num(r, "rating_W")]
            + [
                f"{candidate-val(r,'rating_W'):+.2f}"
                for candidate in (240, 300, 360, 480)
            ]
        )
table(
    44,
    182,
    [170, 155, 162, 155, 155, 155, 160],
    ["Case", "Demand W", "Required W", "240 W", "300 W", "360 W", "480 W"],
    rr,
    42,
)
txt(
    44,
    448,
    "Largest S12 increases   /   One input at a time, 24 V and 25 °C   /   W above middle case",
    18,
    navy,
    "B",
)
sens = sorted(
    [r for r in rows(o / "sensitivity.csv") if r["scenario"] == "S12"],
    key=lambda r: -val(r, "delta_W"),
)[:5]
bars(
    44,
    477,
    548,
    [(r["factor"], val(r, "delta_W"), blue) for r in sens],
    max(val(r, "delta_W") for r in sens),
    49,
    labels=182,
)
note(
    646,
    477,
    510,
    245,
    "No probability is assigned",
    "The paired high case raises loads together while efficiency falls. Do not sum isolated deltas. Of 1,044 adapter rows, 1,008 preserve reserve. All high S12, S13 and S22 rows exceed 240 W. The 300 W column assumes a continuous rating only for comparison. Peak permission is separate.",
    amber,
)
page(
    "Evidence needed before sizing hardware",
    "Decision record   /   D01-C may independently challenge the study after assignment   •   No implementation authorized",
    "Source applicability register   /   D01B_remaining_evidence.csv   /   G01–G15   •   Gate 8 FAIL and Gate 9 HOLD",
    "REVIEW_REQUIRED",
)
decisions = [
    (
        "01   Establish the module envelope",
        "Match the commercial assembly, FAB, change notices, errata, BSP and nvpmodel. Capture HV and MV simultaneously through startup, workload and shutdown.",
    ),
    (
        "02   Resolve concurrency",
        "Keep both NVMe endpoints, radio and external slot in scope. With three available roots, examine lanes, fanout, clocks, reset and firmware before claiming S13.",
    ),
    (
        "03   Characterize the supply",
        "Measure overload time, foldback and rearm. Repeat across 19–28 V with actual cable, inlet, protection, contacts, load steps and capacitor inrush.",
    ),
    (
        "04   Qualify interruptions",
        "Test dead time, recharge under live demand, minimum starting voltage and fault handling. Explore load shedding and delayed rearm. Verify shutdown separately.",
    ),
    (
        "05   Prove cooling",
        "Instrument the plate and local inlet. Sweep duty, hot spots, airflow, fan faults and thermal derating through 50 °C. Confirm sustainable performance.",
    ),
    (
        "06   Repeat the review independently",
        "Rebuild demand and loss boundaries from source records. Challenge simultaneous limits, storage recovery and uncertainty. Verify software against the sealed evidence.",
    ),
]
for j, (title, body) in enumerate(decisions):
    y = 173 + j * 91
    box(44, y, 1112, 81, light if j % 2 == 0 else "#F8FAFB")
    txt(59, y + 47, title, 17, teal, "B", 318)
    assert wrap(399, y + 31, body, 740, 15, 20, navy) <= y + 72
txt(
    44,
    751,
    "Production electrical readiness remains unproven. No part selection, procurement or manufacturing release.",
    18,
    red,
    "B",
)
page(
    "Which loads are active together?",
    "Activation map   /   Columns are scenario numbers S01–S31   •   Each filled cell counts the active entries in that group",
    "SIMULTANEITY_MATRIX.csv   /   LOAD_REGISTER.csv   •   All 54 load entries are included. Seven stages, reserve and backup are separate.",
)
register = rows(a / "LOAD_REGISTER.csv")
matrix = rows(a / "SIMULTANEITY_MATRIX.csv")
groups = {}
for r in register:
    if r["ownership"] == "LOAD":
        groups.setdefault(r["group"], set()).add(r["id"])
assert sum(map(len, groups.values())) == 54
for i in range(31):
    txt(210 + 30.5 * i, 191, f"{i+1:02}", 13, navy, "B")
for j, (group, ids) in enumerate(groups.items()):
    y = 201 + (494 / len(groups)) * j
    txt(44, y + 15, group + "  /  " + str(len(ids)), 13, navy, "B")
    for i in range(31):
        n = sum(
            1
            for r in matrix
            if r["id"] in ids
            and r["scenario"] == f"S{i+1:02}"
            and r["activation"] != "OFF"
        )
        xx = 202 + 30.5 * i
        box(
            xx,
            y,
            29,
            494 / len(groups) - 2,
            (amber if i == 12 else teal) if n else light,
        )
        if n:
            txt(xx + 10, y + 15, n, 13, white, "B")
wrap(
    44,
    726,
    "The number after each group name is the total entry count. Amber marks hypothetical S13. Empty cells have no dynamic load allocation. Standby, boot and fault overrides change watts per active entry. Off-state leakage remains unknown.",
    1100,
    15,
    20,
)

c.save()
doc = fitz.open(out / "body.pdf")
appendix = fitz.open(w / "r1sim/Transient-Plates.pdf")
assert len(doc) == 16 and len(appendix) == 2
doc.insert_pdf(appendix)
titles += [
    "Transient evidence • supply disturbance",
    "Transient evidence • storage sensitivity",
]
doc.set_toc([[1, f"{i:02}   {title}", i] for i, title in enumerate(titles, 1)])
doc.set_metadata(
    dict(
        title="ORION-X64   |   REV-A   |   D01-B power budget",
        subject="Conditional electrical and thermal study",
    )
)
for page in doc:
    for word in page.get_text("words"):
        assert page.rect.contains(fitz.Rect(word[:4])), word
doc.save(out / "ORION-X64-D01B-Power-Budget.pdf", garbage=4, deflate=True)
