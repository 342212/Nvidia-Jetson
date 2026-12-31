"""Private vector drawing set. No vendor page images copied."""

from contracts import A, REG, read, check
from domains import domains, validate
from pathlib import Path
import os, math, csv, re
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
from collections import defaultdict

w, o = [Path(os.environ[n]) for n in ["W", "O"]]
ds = domains()
validate(ds)
D = {d["id"]: d for d in ds}
for font, suffix in [("regular", "Regular"), ("bold", "Bold"), ("tight", "CondBold")]:
    fm.registerFont(
        TTFont(font, "/usr/share/fonts/truetype/open-sans/OpenSans-" + suffix + ".ttf")
    )
W, H = 1200, 840
c = Canvas(str(o / (os.environ["P"] + "-Power-Architecture.pdf")), pagesize=(W, H))
c.setTitle("ORION-X64   /   Power architecture   /   D01-A")
c.setAuthor("ORION-X64 engineering")
ink = "#102f43"
slate = "#415e70"
teal = "#007661"
blue = "#175f9e"
amber = "#a45710"
red = "#ac3b32"
pale = "#eef4f6"
grey = "#c9d8df"


def text(x, y, s, size=12, col=ink, font="regular", align="left"):
    sw = fm.stringWidth(s, font, size)
    if align == "center":
        x -= sw / 2
    if align == "right":
        x -= sw
    assert x >= 0 and x + sw <= W and y < H, (x, y, s)
    c.setFillColor(HexColor(col))
    c.setFont(font, size)
    c.drawString(x, H - y, s)


def rect(x, y, b, h, color):
    c.setFillColor(HexColor(color))
    c.rect(x, H - y - h, b, h, fill=1, stroke=0)


def wire(points, color=slate, arrow=True):
    c.setLineWidth(1.55)
    c.setStrokeColor(HexColor(color))
    for (a, b), (x, y) in zip(points, points[1:]):
        assert a == x or b == y
        c.line(a, H - b, x, H - y)
    if arrow:
        dx, dy = (x > a) - (x < a), (y > b) - (y < b)
        p = c.beginPath()
        p.moveTo(x, H - y)
        for i in [1, -1]:
            p.lineTo(x - 7 * dx + i * 3.4 * dy, H - y + 7 * dy + i * 3.4 * dx)
        c.setFillColor(HexColor(color))
        c.drawPath(p, fill=1, stroke=0)


def panel(n, title, subtitle, ref):
    if n > 1:
        c.showPage()
    c.bookmarkPage(str(n))
    c.addOutlineEntry(title, str(n))
    rect(0, 0, W, 6, teal)
    text(
        40,
        34,
        "ORION-X64     /     REV-A       +       PRELIMINARY POWER ENGINEERING",
        12,
        teal,
        "bold",
    )
    text(1160, 34, "D01-A      /      %02d   of   10" % n, 13, ink, "bold", "right")
    text(40, 76, title, 28, ink, "bold")
    text(41, 102, subtitle, 13, slate)
    rect(40, 117, 1120, 1, grey)
    rect(40, 789, 1120, 1, grey)
    text(40, 814, ref, 10.5, slate)
    text(
        1160,
        814,
        "PRIVATE     /     GATE 8 FAIL     /     GATE 9 HOLD",
        10.5,
        red,
        "bold",
        "right",
    )


def fit(x, y, s, width, size=14, col=ink, font="bold"):
    size = min(size, width / fm.stringWidth(s, font, 1))
    assert size >= 9, (s, size)
    text(x, y, s, size, col, font)


def card(x, y, b, h, name, note="", color=blue):
    rect(x, y, b, h, pale)
    rect(x, y, 4, h, color)
    fit(x + 12, y + (h * 0.41 if note else h * 0.5 + 4), name, b - 21, 14, color)
    if note:
        fit(x + 12, y + h * 0.75, note, b - 21, 11.5, ink, "regular")


def chain(y, items, h=59, left=40, width=1120):
    gap = 28
    b = (width - gap * (len(items) - 1)) / len(items)
    for j, item in enumerate(items):
        x = left + j * (gap + b)
        if j:
            wire([(x - gap, y + h / 2), (x, y + h / 2)])
        card(x, y, b, h, *item)


def notes(y, *items):
    b = 1120 / len(items)
    for i, (title, body) in enumerate(items):
        x = 40 + i * b
        text(x, y, title, 12, teal, "bold")
        for j, line in enumerate(simpleSplit(body, "regular", 12.1, b - 24)):
            assert y + 24 + j * 17 < 784, (title, line)
            text(x, y + 23 + j * 17, line, 12.1, slate)


def table(y, columns, rows, dy=36, x=40, size=12):
    for j, row in enumerate(rows):
        b = x
        rect(x, y, sum(columns), dy, ink if not j else pale if j % 2 else "#ffffff")
        for val, l in zip(row, columns):
            fit(
                b + 9,
                y + dy / 2 + 4,
                val,
                l - 16,
                size,
                "#ffffff" if not j else ink,
                "bold" if not j or b == x else "regular",
            )
            b += l
        y += dy


def key(y):
    for i, (label, col) in enumerate(
        [
            ("Verified module condition", teal),
            ("Proposed function", blue),
            ("Conditional or open", amber),
            ("Excluded from commercial", red),
        ]
    ):
        x = 40 + 280 * i
        rect(x, y - 10, 12, 12, col)
        text(x + 19, y, label, 11, ink, "bold")


panel(
    1,
    "Complete system power tree",
    "41 functions   /   Each lower arrow feeds the entire shaded group. Adjacent loads are parallel branches. No assigned wattage.",
    "Power domain register   •   DS v1.81 Table 7-2   •   DG v1.81 Chapter 5   •   See plate 10 for sheet IDs.",
)
key(145)
chain(
    166,
    [
        ("EXT   /   external source", "Family and ratings open", amber),
        ("PROTECT", "Qualify and isolate"),
        ("BUS", "Main distribution"),
        ("IO   /   switched", "After MODULE and L62 permission"),
    ],
)
groups = [
    ("EXT", "PDSTART", "Optional negotiation bias"),
    ("BUS", "AO FAN", "Standby bias and cooling"),
    ("AO", "CTRL MON RESET BOOT TEMP", "Supervision and retention"),
    ("BUS", "MV HV", "MV + HV feed MODULE • control milestone only"),
    ("CELL", "RTC", "Independent optional backup"),
    ("IO", "SLOTCLK SLOT SSD WLAN LAN USB REC DP", "Expansion and external interfaces"),
    ("IO", "CAM CAN RS485 UART SPI I2C GPIO", "Sensing and serial buses"),
    ("IO", "AUDIO SD DEBUG LED TEST", "Media and service"),
    ("LAN", "MDI", "Ethernet connector"),
    ("CAM", "CSI", "Camera interface"),
    ("USB", "TYPEC HUB TYPEA", "Port branches"),
]
for j, (source, nodes, label) in enumerate(groups):
    y = 240 + j * 46
    card(40, y, 127, 39, source, "", teal if source == "CELL" else blue)
    wire([(167, y + 19.5), (198, y + 19.5)])
    rect(198, y - 3, 579, 45, grey)
    b = 579 / len(nodes.split())
    for i, n in enumerate(nodes.split()):
        card(
            201 + i * b,
            y,
            b - 6,
            39,
            n,
            "",
            (
                teal
                if n in ("MV", "HV", "RTC")
                else blue if D[n]["class"] == "MANDATORY" else amber
            ),
        )
    fit(790, y + 24, label, 366, 12, slate, "regular")
text(
    40,
    772,
    "Excluded    /    SYS_VIN_SV on L53.   J62 retains its separate grounding constraint.   No downstream wattage is assigned.",
    12,
    red,
    "bold",
)
panel(
    2,
    "NVIDIA P3737 A05 reference paths",
    "Observed K design population  /  Source inputs are alternatives. Paths below are grouped by function, without manufacturing approval.",
    "Concept K sheets 3–7, 11–29, 31–36   •   BOM K   •   REF01–41 in circuit-register.csv   •   5,253 connected pin matches",
)
ref = read(o / "circuit-register.csv")
assert len(ref) == 41
for j, line in enumerate(
    [
        [
            ("DC   /   J41", "VCC_DCIN, clamps D11 + D12"),
            ("Q61 + Q43", "Opposed PMOS"),
            ("VCC_SRC_FET", "Selected source"),
        ],
        [
            ("Type C   /   J39 or J40", "USBC1 or USBC2 VBUS"),
            ("Q8 / Q94 or Q56 / Q58", "Consumer gates via U513, bias from U140"),
            ("VCC_SRC_FET", "Shared bus"),
        ],
        [
            ("VCC_SRC_FET", "Before main gate"),
            ("U17 + Q520", "5V_AO buck"),
            ("U110", "3V3_AO linear"),
            ("U79 + U134", "Sequencing and L54"),
        ],
        [
            ("VCC_SRC_FET", "VIN_PWR_ON request"),
            ("Q23 + Q17", "VCC_SRC"),
            ("J3   /   HV", "39 positions"),
        ],
        [
            ("5V_AO", "VIN_PWR_ON request"),
            ("Q510 + Q513", "VDD_5V"),
            ("J3   /   MV", "10 positions"),
        ],
        [
            ("J13 or 3V3_AO", "RTC inputs"),
            ("D34", "Steering network"),
            ("J3   /   D37", "Backup input"),
        ],
        [
            ("VCC_SRC", "After main gate"),
            ("U503 / U123", "3V3 and 1V8 on CPO"),
            ("Slot, DP, SD, camera", "Local switching and bias"),
        ],
        [
            ("VCC_SRC", "Input shunt RS502"),
            ("U9 + Q504 / Q505", "12 V buck-boost"),
            ("RS501 to slot J6", "PCIe power"),
        ],
        [
            ("5V_AO", "WOL or PG qualified"),
            ("U23 / U113 / U119 / U118", "Parallel inputs, cascaded PG"),
            ("U2701", "Ethernet"),
        ],
        [
            ("VDD_5V", "Switched supply"),
            ("U124 • U21/U88 • U130/U131", "Hub core • Type A • Type C"),
            ("Outputs and local loads", "Port fault and bleed paths"),
        ],
    ]
):
    chain(135 + 57 * j, [(a, b, teal) for a, b in line], 47)
notes(
    724,
    (
        "Supervision",
        "U69 monitors the selected input. R1177 links loss to VIN_PWR_BAD_N.",
    ),
    (
        "Shutdown",
        "Q18 inverts carrier permission. Q516 is listed. Other bleed sites are unpopulated options.",
    ),
    (
        "Exclusion",
        "R1184 connects SAFE_3V3 on the reference. Do not reproduce this on commercial L53.",
    ),
)
panel(
    3,
    "ORION-X64 preliminary architecture",
    "Candidate A  /  Independent supervisory power must outlive the branches it controls. No component selected.",
    "DG §§5.1–5.5   •   DS §3.1   •   Abstract functions only   •   No production nets",
)
key(148)
chain(
    176,
    [
        ("Regulated DC candidate", "Owner choice pending", amber),
        ("Input controls", "Reverse, OV, UV, surge"),
        ("Protected distribution", "Hold-up and energy return"),
    ],
)
wire([(983, 235), (983, 256), (62, 256), (62, 582)], arrow=False)
for j, items in enumerate(
    [
        [
            ("Standby bias", "Independent startup"),
            ("Supervision and sensing", "Both inputs at J3"),
            ("Shutdown authority", "L55 sink and L54 control"),
        ],
        [
            ("Medium supply", "Controlled ramp"),
            ("SYS_VIN_MV", "4.75 / 5 / 5.25 V", teal),
            ("10 contacts", "Validate before HV ramp", teal),
        ],
        [
            ("High supply", "Pass-through or convert", amber),
            ("SYS_VIN_HV", "7 / 12 / 20 V", teal),
            ("39 contacts", "Sense far and near lands", teal),
        ],
        [
            ("Carrier power stages", "Require CARRIER_POWER_ON"),
            ("Switched IO", "PG and discharge control"),
            ("Application loads", "Port allocations open", amber),
        ],
        [
            ("Thermal branch", "Cooling strategy pending", amber),
            ("Independent fallback", "Sensor and stall response"),
            ("Fan or other cooling", "No rail selected", amber),
        ],
    ]
):
    y = 278 + 69 * j
    wire([(62, y + 28), (96, y + 28)])
    chain(y, items, 56, 96, 1064)
chain(
    638,
    [
        ("Separate RTC source", "Optional and non-rechargeable", amber),
        ("Isolation and leakage", "No charging path"),
        ("D37   /   PMIC_BBATT", "1.85 / 3.3 / 5.5 V input", teal),
    ],
    54,
)
notes(
    723,
    (
        "Return energy",
        "At module rails preserve reverse flow through any current limiter. Qualify the receiving path.",
    ),
    (
        "Supply margins",
        "At 5 V nominal only 250 mV each side covers source, routing, contacts, ripple and return.",
    ),
    (
        "Holds",
        "Current, rise time, transients, source impedance and capacitor limits remain open.",
    ),
)
panel(
    4,
    "Module power and return positions",
    "Commercial NVIDIA labels in the upright carrier view  /  Column order follows C03-D. Logical positions only.",
    "A06-V + C02 private contact join   •   DG Table 5-1 and Chapter 19   •   Molex 2028280001 PS A2 §§4–5   •   No current allocation",
)
pos = {r["position"]: r["commercial"] for r in read(o / "positions.csv")}
cols = {
    "SYS_VIN_HV": blue,
    "SYS_VIN_MV": amber,
    "GND": teal,
    "PMIC_BBATT": "#863b9c",
    "RSVD": "#687583",
}
for j, k in enumerate(cols):
    x = 40 + j * 221
    rect(x, 146, 13, 13, cols[k])
    text(x + 21, 158, k + "   /   " + str(list(pos.values()).count(k)), 12, ink, "bold")
for i in range(65):
    x = 68 + 16.7 * i
    if i % 2 == 0:
        text(x, 205, str(i + 1), 9, slate, "bold", "center")
    for j, r in enumerate("LKJHGFEDCBA"):
        y = 228 + j * 24
        if not i:
            text(43, y + 4, r, 11, ink, "bold")
        pin = r + str(i + 1)
        if pin not in pos:
            continue
        a = pos[pin]
        color = cols.get(a, "#dae3e7")
        c.setFillColor(HexColor(color))
        c.circle(x, H - y, 5.7 if a in cols else 2.9, stroke=0, fill=1)
        if pin in ["J62", "L53"]:
            c.setStrokeColor(HexColor(red))
            c.circle(x, H - y, 7.6, stroke=1, fill=0)
text(
    40,
    512,
    "Red rings    /    J62 via 0 Ω to ground only under its special rule     •     L53 reserved open     /     Pale dots show other contacts. 16 positions empty.",
    12,
    red,
    "bold",
)
table(
    541,
    [248, 130, 158, 157, 207, 220],
    [
        [
            "MV sensitivity only",
            "Active sites",
            "Peak factor",
            "Peak A",
            "Drop at 40 mΩ",
            "Group heat at 40 mΩ",
        ]
    ]
    + [
        [
            r["case"] + " stress comparison",
            r["n"],
            r["k"],
            f"{float(r['peak_A']):.4f}",
            f"{float(r['peak_V'])*1000:.2f} mV",
            f"{float(r['total_W'])*1000:.2f} mW",
        ]
        for r in read(o / "sharing.csv")
        if r["case"] == "EL006"
        and r["mohm"] == "40"
        and r["k"] == "1.25"
        and int(r["n"]) >= 8
    ],
    32,
)
notes(
    704,
    (
        "Stress screen only",
        "6 A at 5 V is EL006. The 0.75 A result at ten sites and 25% imbalance meets the 1 oz comparison value with no margin in this fixture.",
    ),
    (
        "Return path",
        "245 grounds do not imply equal participation. Check spreading, copper, parallel paths, local temperature and return motion together.",
    ),
)
panel(
    5,
    "Always-on, retained and switched functions",
    "Colored blocks show state relevance. They do not promise uninterrupted operation or a load duty cycle.",
    "Power domain register   •   SC7 per DS §3.3.2   •   Deep sleep and wake policy remain open",
)
st = "OFF INPUT STANDBY START RUN SC7 STOP FAULT".split()
for i, s in enumerate(st):
    text(408 + i * 99, 165, s, 11, ink, "bold", "center")
for j, (k, title) in enumerate(
    [
        ("EXT", "Source qualification"),
        ("BUS", "Distribution and hold-up"),
        ("AO", "Autonomous bias"),
        ("CTRL", "Supervisor"),
        ("RESET", "Reset and boot interlocks"),
        ("MV", "Module MV"),
        ("HV", "Module HV"),
        ("IO", "Carrier permission and outputs"),
        ("USB", "External ports if selected"),
        ("FAN", "Thermal override if selected"),
        ("RTC", "Independent RTC if selected"),
    ]
):
    y = 185 + j * 38
    text(40, y + 18, k, 12, blue, "bold")
    text(116, y + 18, title, 12)
    for i, s in enumerate(st):
        flag = s in D[k]["states"].split()
        rect(
            362 + 99 * i,
            y,
            94,
            25,
            (
                (
                    amber
                    if s in ["STOP", "FAULT", "SC7"] or D[k]["class"] != "MANDATORY"
                    else teal
                )
                if flag
                else pale
            ),
        )
text(
    40,
    627,
    "Green   /   proposed normal window                  Amber   /   conditional, retention or transition                  Grey   /   no operating credit",
    12,
    slate,
    "bold",
)
notes(
    682,
    (
        "Standby",
        "Only the independent control path may authorize starting. Never power the supervisor solely from an output it must enable.",
    ),
    (
        "SC7",
        "DRAM retention and wake pads need release-specific validation. Isolate all other interfaces until the resume contract is verified.",
    ),
    (
        "Loss of input",
        "The shown window means control is needed. Hold-up energy is unknown. Force safe IO before the control source disappears.",
    ),
)
panel(
    6,
    "Power sequencing and dependencies",
    "Edges are logical prerequisites. Numerical dimensions remain tied to their original event cases. No timing axis implied.",
    "DG pp19–23 Figs 5-2 to 5-5   •   EL046–052   •   Detailed event cases in POWER_TIMING_GUARDS.csv",
)
chain(
    145,
    [
        ("MV stable", "Monitor both supplies", teal),
        ("Wait ≥1 ms", "Before HV starts", teal),
        ("HV stable", "Start EL046 clock", teal),
        ("Release L55", "No active high", teal),
        ("Check high", "No other sink", teal),
    ],
)
wire([(1059.2, 204), (1059.2, 221), (27, 221), (27, 269.5), (40, 269.5)])
chain(
    240,
    [
        ("L54 high", "≥50 ms from HV stable", teal),
        ("Module rails", "Module owns ramp"),
        ("L62 high", "Observe CPO", teal),
        ("Carrier IO supplies", "Gate and check PG"),
        ("Release IO reset", "L58 hold if late", teal),
    ],
)
table(
    330,
    [178, 292, 283, 367],
    [
        [
            "Review item",
            "Original interpretation",
            "Independent observation",
            "Disposition",
        ],
        [
            "EL047   /   ≤5 ms",
            "Last module supply to L62",
            "Leader begins at X 423.9 pt",
            "No guaranteed response setting",
        ],
        [
            "EL048   /   17–50 ms",
            "L62 to SYS_RESET_N release",
            "Same origin, before X 455.9 L62",
            "No 17 ms carrier startup budget",
        ],
        [
            "EL049   /   reset",
            "Event to SYS_RESET_N",
            "Figure reads ≤0 to 25 µs",
            "Both limits unresolved",
        ],
        [
            "EL050   /   ≤760 µs",
            "First fault to CPO fall",
            "Button counterpart starts at L54 fall",
            "Verify actual detection thresholds",
        ],
        [
            "EL051   /   ≤1.4 ms",
            "CPO fall to associated rail falls",
            "Not a grace period for IO injection",
            "Isolate by CPO fall",
        ],
        [
            "EL052   /   ≥10 ms",
            "Event to illustrated HV fall",
            "Button analogue has different origin",
            "Do not transfer to software case",
        ],
    ],
    39,
)
notes(
    653,
    (
        "Source review",
        "In the original figure, the blue witness at 423.9 points aligns with the end of the L54 rise. The module rail rise overlaps it. Retain both disputed dimensions for observation only.",
    ),
    (
        "Verification",
        "Capture local rail validity and all five control lines on one timebase. Define trigger thresholds before comparing delays. Never replace the real CPO indication with a timer.",
    ),
)
panel(
    7,
    "Startup and recovery state machine",
    "Ordered entry path  /  Boot normally or sample the recovery strap at system reset release.",
    "DG §§5.1.1, 5.3   •   Machine-readable T01–T12   •   Proposed faults on plate 08",
)
states = {s["id"]: s for s in read(A / "POWER_SEQUENCE_STATES.csv")}


def state(k, note, clr=blue):
    return (states[k]["label"], note, clr)


chain(
    141,
    [
        state("OFF", "RTC only if provided"),
        state("INPUT", "Qualify source"),
        state("STANDBY", "Safe defaults"),
        state("REQUEST", "Authorized trigger"),
    ],
)
wire([(1030.5, 200), (1030.5, 222), (27, 222), (27, 275.5), (40, 275.5)])
chain(
    246,
    [
        state("MV", "L55 asserted", teal),
        state("HV", "≥1 ms after valid MV", teal),
        state("VALID", "L55 released and high", teal),
        state("INIT", "L54 high after EL046", teal),
    ],
)
wire([(1030.5, 305), (1030.5, 327), (27, 327), (27, 388.5), (40, 388.5)])
card(40, 359, 259, 59, *state("ENABLE", "Observe L62 and local PG", teal))
for y, k, n in [
    (359, "RUN", "Normal straps and rails ready"),
    (469, "RECOVERY", "L10 low at reset release"),
]:
    wire([(299, 388.5), (377, 388.5), (377, y + 29.5), (454, y + 29.5)])
    card(454, y, 293, 59, *state(k, n, teal if k == "RUN" else amber))
card(869, 359, 291, 59, *state("SC7", "Authorized wake configuration", amber))
wire([(747, 380), (869, 380)])
wire([(869, 402), (747, 402)])
text(807, 370, "Sleep", 10, ink, "bold", "center")
text(807, 423, "Wake", 10, ink, "bold", "center")
card(869, 469, 291, 59, "Service mode", "No host-to-board injection", amber)
wire([(747, 498.5), (869, 498.5)])
rect(40, 566, 1120, 64, ink)
text(
    57,
    592,
    "ASYNCHRONOUS OVERRIDE     /     Source loss or unsafe droop preempts startup. Retain the first fault time.",
    14,
    "#ffffff",
    "bold",
)
text(
    57,
    614,
    "Hold interfaces isolated if power-good never appears. Missing timeouts remain open. Do not wait for CPO before asserting the module start request.",
    12,
    "#ffffff",
)
notes(
    681,
    (
        "L55 and deadlock",
        "An unpowered MV pull-up is not a high. Observe actual release only after both supplies qualify. Never source this node.",
    ),
    (
        "L58 and reset",
        "If L60 rises before the carrier is ready, hold peripheral reset low. Do not force module startup by driving L60 high.",
    ),
    (
        "Control owner",
        "Power button, automatic entry and restart policy remain owner decisions. Firmware-specific delays need release confirmation.",
    ),
)
panel(
    8,
    "Shutdown and fault state machine",
    "Preserve event order. Carrier isolation is a hardware deadline even when software has stopped.",
    "DG §§5.1.2–5.1.4, 5.4–5.5   •   DS Table 3-1   •   No electrical use of disputed native types",
)
for j, line in enumerate(
    [
        [
            ("Software off", "L60 asserts first"),
            ("CPO falls", "No backdrive by this point"),
            ("L54 low", "After CPO fall"),
        ],
        [
            ("Button held", "Qualified policy threshold"),
            ("L54 low first", "Initiates hardware stop"),
            ("CPO falls", "≤760 µs from L54 fall"),
        ],
        [
            ("Emergency", "Module request or L55 low"),
            ("Coordinate L54 low", "Before CPO fall"),
            ("CPO falls", "≤760 µs from event"),
        ],
        [
            ("Brownout or removal", "Early warning required"),
            ("Emergency path", "Preserve control energy"),
            ("CPO low or already off", "No repeated timer restart"),
        ],
    ]
):
    y = 145 + j * 92
    chain(y, [(a, b, red if j >= 2 else blue) for a, b in line], 60, 40, 957)
    wire([(997, y + 30), (1066, y + 30)], arrow=False)
wire([(1066, 175), (1066, 495), (24, 495), (24, 566), (40, 566)])
chain(
    536,
    [
        ("Discharge branches", "≤1.4 ms on annotated rails", teal),
        ("Main rails fall", "HV first preferred", teal),
        ("Restoration guard", "MV <100 mV to restart", teal),
        ("OFF or standby", "Clear cause and rearm", blue),
    ],
    60,
)
notes(
    647,
    (
        "No universal off delay",
        "The ≥10 ms HV-fall dimension belongs to event and button diagrams only. During software stop wait for CPO withdrawal before lowering L54.",
    ),
    (
        "Loss of control bias",
        "Prove retention or a fail-safe default. Check partial ramps and cable-powered loads. The assembly cannot guarantee shutdown on arbitrary source loss yet.",
    ),
    (
        "Physical service",
        "No hot plugging. Disconnect the main supplies and let rails fall below 0.6 V before module insertion or removal. The 100 mV restart guard remains separate.",
    ),
)
panel(
    9,
    "Four candidate input paths",
    "Same downstream demand and source corners for every comparison. No input voltage or connector chosen.",
    "DG §5.2 p24   •   Owner decisions in INPUT_ARCHITECTURE_COMPARISON.md   •   Common power and thermal model in scripts/power",
)
for j, line in enumerate(
    [
        [
            ("A    Regulated adapter", "Preferred study case"),
            ("Qualify source and cable", "External protection"),
            ("HV path or conversion", "Check all operating corners"),
            ("Bus and MV", "Single source dependency"),
        ],
        [
            ("B    Industrial range", "Environment undefined"),
            ("Surge and dip control", "Test immunity and low line"),
            ("Preregulation as needed", "Wide-range thermal load"),
            ("Bus and MV", "Extra magnetics possible"),
        ],
        [
            ("C    USB-C PD sink", "Contract and cable limited"),
            ("Bootstrap controller", "No early bulk draw"),
            ("Admit valid contract", "Handle detach or reset"),
            ("Bus and MV", "Power cap may limit ports"),
        ],
        [
            ("D    Multiple sources", "Arbitrate one path"),
            ("Qualify each port", "Reject cross current"),
            ("Manage transfer gap", "Energy and priority rules"),
            ("Bus and MV", "No summed capacity"),
        ],
    ]
):
    chain(141 + j * 94, [(a, b, blue if not j else amber) for a, b in line], 67)
rect(40, 528, 1120, 87, pale)
text(
    55,
    557,
    "Power at the source   =   sum of enabled branch output / efficiency   +   uncovered bias   +   unique path losses",
    16,
    ink,
    "bold",
)
text(
    55,
    586,
    "Check peak-duration curves, minimum delivered voltage, returned energy and heat. Do not combine operating states or count a conversion stage twice.",
    12,
    slate,
)
notes(
    672,
    (
        "Source policy",
        "Confirm input family, cable, supply cap, surge and any required source redundancy.",
    ),
    (
        "Use cases",
        "Define simultaneous port roles, performance profile, boot, sleep, reserve and outage handling.",
    ),
    (
        "Cooling and margin",
        "Set ambient, cooling and margin targets. Final choice depends on measured demand and available thermal headroom.",
    ),
)
panel(
    10,
    "Power domains by KiCad subsystem",
    "Each sheet has a coverage assignment. Functional coverage does not approve a load or add schematic content.",
    "A06-P subsystem_registry.csv   •   Domain IDs point to the CSV and offline viewer   •   All subsystem files remain unimplemented",
)
sheets = read(REG)
for j, chunk in enumerate([sheets[:21], sheets[21:]]):
    rows = [["Sheet", "Subsystem", "Domain IDs"]]
    for r in chunk:
        s = r["subsystem_id"]
        rows.append(
            [
                s,
                r["subsystem_name"],
                "   ".join(d["id"] for d in ds if s in d["sheets"].split()),
            ]
        )
    table(140, [76, 202, 268], rows, 27, 40 + j * 574, 11.7)
text(
    40,
    766,
    "Next decision    /    Obtain the source, module operating profiles, simultaneous load matrix and thermal constraints before budget approval.",
    12,
    teal,
    "bold",
)
c.save()
