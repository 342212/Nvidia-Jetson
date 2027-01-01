"""Build an editable private workbook. Recalculate with LibreOffice and verify all tiers."""

from pathlib import Path
from collections import Counter
import argparse, csv, hashlib, json, math, shutil, subprocess, tempfile, zipfile
from lxml import etree
import xlsxwriter
from openpyxl import load_workbook
from xlsxwriter.utility import xl_col_to_name

if __package__:
    from . import inventory, independent, model, transients
else:
    import inventory, independent, model, transients

A = inventory.A
read = inventory.read
LEVELS = ("low", "mid", "high")
DC_ABS = 1e-8
DC_REL = 1e-9
HOLD_ABS = 1e-9
HOLD_REL = 1e-8
TITLE = "ORION-X64-D01B-Power-Budget.xlsx"
NAVY = "#102F43"
SLATE = "#496479"
GREEN = "#006B5A"
BLUE = "#12529C"
GOLD = "#9D5706"
RED = "#983832"
START = 6


# Styles are independent of the office program used to recalculate.
class Book:
    def __init__(self, path):
        self.w = xlsxwriter.Workbook(path, {"strings_to_urls": False})
        self.w.set_properties(
            dict(
                title="ORION-X64 • D01-B | Power budget",
                author="ORION-X64 engineering",
                comments="Sensitivity study only",
            )
        )
        self.styles = {}
        self.widths = {}
        self.count = 0
        self.menu = []
        self.big = self.fmt(
            font_color="white", bg_color=NAVY, bold=True, font_size=17, indent=1
        )
        self.label = self.fmt(
            font_color="white", bg_color=GREEN, bold=True, font_size=10, indent=1
        )
        self.note = self.fmt(
            font_color=SLATE, bg_color="#ECF3F7", text_wrap=True, indent=1
        )
        self.head = self.fmt(
            font_color="white",
            bg_color="#255169",
            bold=True,
            text_wrap=True,
            align="center",
        )
        self.link = self.fmt(
            font_color=BLUE, bg_color="#E8F1FC", bold=True, underline=True, indent=1
        )
        self.warn = self.w.add_format(
            dict(font_color=RED, bg_color="#FCE5DF", bold=True)
        )

    def fmt(self, **properties):
        return self.w.add_format(
            dict(font_name="Calibri", font_size=10, valign="vcenter", font_color=NAVY)
            | properties
        )

    def style(self, kind, r):
        key = (kind, r % 2)
        if key not in self.styles:
            options = dict(bg_color="#FFFFFF" if r % 2 else "#F2F6F8", indent=1)
            if kind in ("input", "formula", "out", "small", "data", "pct", "fine"):
                options.update(
                    align="right", num_format="#,##0.000;[Red](#,##0.000);0.000"
                )
            if kind in ("input", "pct"):
                options.update(
                    locked=False,
                    font_color=BLUE,
                    bg_color="#E1EEFD",
                    bold=True,
                    num_format="0.0%" if kind == "pct" else "0.0####",
                )
            if kind in ("formula", "fine", "small"):
                options.update(font_color="#23536B")
            if kind == "fine":
                options.update(num_format="0.000000")
            if kind == "small":
                options.update(num_format="0.0000")
            if kind == "out":
                options.update(bg_color="#DFF3ED", font_color=GREEN, bold=True)
            if kind == "id":
                options.update(bold=True, font_color=GREEN)
            if kind == "muted":
                options.update(font_color=SLATE)
            if kind in ("wrap", "flag"):
                options.update(text_wrap=True)
            if kind == "flag":
                options.update(font_color=GOLD, bold=True, bg_color="#FFF1DC")
            self.styles[key] = self.fmt(**options)
        return self.styles[key]

    def sheet(self, name, title, subtitle, columns, widths, color=GREEN, frozen=2):
        self.count += 1
        sh = self.w.add_worksheet(name)
        self.widths[name] = widths
        sh.protect(options={"autofilter": True})
        sh.set_tab_color(color)
        sh.hide_gridlines(2)
        sh.set_zoom(90)
        sh.freeze_panes(5, frozen)
        sh.set_landscape()
        sh.set_paper(8)
        sh.fit_to_pages(1, 0)
        sh.repeat_rows(0, 4)
        sh.set_margins(0.3, 0.3, 0.45, 0.45)
        sh.set_footer(
            "&LORION-X64   /   REV-A    •    Preliminary only&C&A&R&P   /   &N"
        )
        sh.set_default_row(22)
        for j, w in enumerate(widths):
            sh.set_column(j, j, w)
        last = 0
        while last + 1 < len(widths) and sum(widths[: last + 2]) <= 145:
            last += 1
        last = max(2, min(len(columns) - 1, last))
        sh.merge_range(
            0,
            0,
            0,
            last,
            f"ORION-X64     /     REV-A          +          D01-B      •      PRIVATE      /      {self.count:02d}",
            self.label,
        )
        sh.merge_range(1, 0, 1, last, title, self.big)
        sh.merge_range(2, 0, 2, last, subtitle, self.note)
        if name != "Readme":
            sh.write_url(3, 0, "internal:'Readme'!A1", self.link, "Index")
            if last >= 2:
                sh.merge_range(
                    3,
                    1,
                    3,
                    last,
                    "Study values only    /    Actual demand UNKNOWN    •    Gate 8 FAIL    •    Gate 9 HOLD",
                    self.note,
                )
        for i, h in enumerate([22, 36, 35, 21, 34]):
            sh.set_row(i, h)
        for j, h in enumerate(columns):
            sh.write(4, j, h, self.head)
        if name != "Readme":
            self.menu.append((name, title, subtitle))
        return sh

    def row(self, sh, r, values, formats=None, height=22):
        widths = self.widths[sh.name]
        assert len(widths) == len(values), (sh.name, len(widths), values)
        sh.set_row(r - 1, height)
        for j, v in enumerate(values):
            kind = (formats or {}).get(
                j,
                (
                    "id"
                    if j == 0
                    else (
                        "formula"
                        if str(v).startswith("=")
                        else "data" if isinstance(v, (int, float)) else "wrap"
                    )
                ),
            )
            f = self.style(kind, r)
            if isinstance(v, str) and v.startswith("="):
                sh.write_formula(r - 1, j, v, f, "")
            else:
                sh.write(r - 1, j, v, f)

    def legends(self):
        sh = self.home
        sh.merge_range(
            "A4:B4",
            "Blue fill   /   editable",
            self.fmt(font_color=BLUE, bg_color="#E1EEFD", bold=True),
        )
        sh.write("C4", "References and formulas are protected", self.note)
        sh.write("D4", "Green fill   /   results", self.style("out", 4))
        sh.write("E4", "Amber   /   review", self.style("flag", 4))
        for n, (name, title, note) in enumerate(self.menu, START):
            sh.set_row(n - 1, 39)
            sh.write_url(n - 1, 0, f"internal:'{name}'!A1", self.link, name)
            sh.merge_range(n - 1, 1, n - 1, 2, title, self.style("id", n))
            sh.merge_range(n - 1, 3, n - 1, 4, note, self.style("wrap", n))
        for n, line in enumerate(
            [
                "Use only blue numeric cells for experiments. Keep row order fixed, retain units and reopen a clean copy to restore the baseline. Formula errors indicate an invalid or incomplete case.",
                "Use one scenario and tier at a time. Scenarios retain the approved study paths. All outputs remain preliminary. Never combine snapshots or infer capacity from contact count.",
                "Numbers in the load columns are sensitivity assignments. Unmeasured ratings, timing, leakage and fault data remain UNKNOWN. An OFF cell excludes only its active load term.",
                "Amber and negative-margin cells require review. The directory containing this workbook has an independent recalculation report. No hardware qualification or purchasing approval.",
            ],
            START + len(self.menu),
        ):
            sh.set_row(n - 1, 30)
            sh.merge_range(n - 1, 0, n - 1, 4, line, self.note)


def inputs(b):
    b.home = b.sheet(
        "Readme",
        "Power budget   /   Ultimate performance",
        "Commercial AGX Orin 64GB   •   Click a tab name below. Start with Summary. Change blue cells under Controls, Inventory or Phases to study a different assumption.",
        ["Open sheet", "Section", "", "Engineering scope", ""],
        [22, 14, 50, 56, 29],
        frozen=1,
    )
    summary = b.sheet(
        "Summary",
        "Decision screen   /   one reserve at the DC adapter",
        "Compare the high tier with the 240 W study ceiling. B = conditional, C = hypothetical. Stored cases report bus demand separately and draw no adapter credit.",
        [
            "Case",
            "Operating window",
            "Class",
            "Low W • source",
            "Mid W • source",
            "High W • source",
            "High W • with reserve",
            "High W • margin",
            "High W • bus",
            "High tier screening result",
            "Study °C",
        ],
        [11, 37, 10, 16, 16, 16, 17, 18, 16, 31, 13],
    )
    ctrl = b.sheet(
        "Controls",
        "Editable model controls",
        "Blue inputs are sensitivities. Change one condition at a time. The cable entry is the complete positive and return loop at 25 °C. Contact resistance applies to a single site.",
        ["ID", "Parameter", "Study value", "Unit", "Plane", "Use and limitations"],
        [12, 32, 17, 13, 28, 58],
        BLUE,
    )
    vals = [
        (
            "G11a",
            "DC terminal voltage",
            24,
            "V",
            "Adapter terminals",
            "Study interval 19 to 28 V",
            19,
            28,
        ),
        (
            "G14a",
            "Ambient",
            25,
            "°C",
            "External air",
            "S22 remains at 50 °C. Other rows follow this input.",
            0,
            50,
        ),
        (
            "S01",
            "Efficiency • low tier",
            0.95,
            "ratio",
            "Converted group",
            "Favorable sensitivity, bias excluded",
            0.01,
            0.9999,
        ),
        (
            "S01",
            "Efficiency • middle tier",
            0.9,
            "ratio",
            "Converted group",
            "Central sensitivity, bias excluded",
            0.01,
            0.9999,
        ),
        (
            "S01",
            "Efficiency • high tier",
            0.85,
            "ratio",
            "Converted group",
            "Adverse sensitivity, bias excluded",
            0.01,
            0.9999,
        ),
        (
            "S02",
            "Bias per active stage",
            0.15,
            "W",
            "Distribution tap",
            "One bias per positive AO, IO, HV or MV group",
            0,
            10,
        ),
        (
            "S03",
            "Cable loop at 25 °C",
            0.04,
            "Ω",
            "Both conductors",
            "Positive loop only. Cable row 90 is the ideal limit.",
            0,
            2,
        ),
        (
            "S04",
            "Cable coefficient",
            0.00393,
            "1/K",
            "Cable only",
            "Linear temperature sensitivity",
            0,
            0.01,
        ),
        ("S05", "Inlet pair", 0.01, "Ω", "At adapter inlet", "Both poles", 0, 1),
        (
            "S06",
            "Protection resistance",
            0.012,
            "Ω",
            "Input path",
            "Control bias is separate",
            0,
            1,
        ),
        (
            "S07",
            "Distribution resistance",
            0.008,
            "Ω",
            "Common board path",
            "Includes return",
            0,
            1,
        ),
        (
            "S08",
            "Contact resistance",
            0.03,
            "Ω",
            "Single contact",
            "Forward and common return sites",
            0,
            0.2,
        ),
        (
            "S09",
            "Contact imbalance",
            1.25,
            "× mean",
            "One site per group",
            "All remaining sites share residual current",
            1,
            10,
        ),
        (
            "S10",
            "Effective returns",
            20,
            "sites",
            "Common return",
            "Sensitivity only. No J62 credit.",
            10,
            245,
        ),
        (
            "G13a",
            "One expansion reserve",
            0.25,
            "ratio",
            "Adapter terminals",
            "Owner target 25% of calculated demand",
            0,
            1,
        ),
        (
            "G11b",
            "Study source ceiling",
            240,
            "W",
            "Adapter terminals",
            "Change for alternate continuous source screens",
            1,
            1000,
        ),
        (
            "G11c",
            "Peak study",
            300,
            "W",
            "Adapter terminals",
            "No guaranteed duration or duty",
            1,
            1000,
        ),
        (
            "G14b",
            "Hold window",
            0.02,
            "s",
            "Delivered load",
            "Short interruption only",
            0.000001,
            10,
        ),
        (
            "TR01",
            "Retained load",
            240,
            "W",
            "Delivered aggregate",
            "Independent of adapter output settings",
            1,
            1000,
        ),
        (
            "TR02",
            "Initial open voltage",
            24,
            "V",
            "Bank before load",
            "No assumption of full charge at low line",
            1,
            50,
        ),
        (
            "TR03",
            "Terminal floor",
            16,
            "V",
            "Loaded bank",
            "UVLO sensitivity only",
            1,
            50,
        ),
        (
            "TR04",
            "Hold efficiency",
            0.9,
            "ratio",
            "Bank to load",
            "All overhead included",
            0.01,
            0.9999,
        ),
        (
            "TR05",
            "Hold resistance",
            0.02,
            "Ω",
            "Series ESR",
            "Independent of input wiring",
            0,
            1,
        ),
        (
            "TR06",
            "Capacitance tolerance",
            0.8,
            "ratio",
            "Storage",
            "Availability multiplier",
            0.01,
            1,
        ),
        (
            "TR07a",
            "Aging retention",
            0.9,
            "ratio",
            "Storage",
            "No validated aging curve",
            0.01,
            1,
        ),
        (
            "TR07b",
            "Bias retention",
            0.9,
            "ratio",
            "Storage",
            "No voltage-derating curve",
            0.01,
            1,
        ),
        (
            "TR08",
            "Temperature retention",
            0.9,
            "ratio",
            "Storage",
            "No temperature-derating curve",
            0.01,
            1,
        ),
    ]
    # Protect against paste/import bypassing Excel validation. Downstream
    # calculations only use G for the editable controls, C for fixed references.
    ctrl.set_column("G:G", 19)
    ctrl.write("G5", "Checked (unit D)", b.head)
    for n, (id, label, v, unit, plane, note, lo, hi) in enumerate(vals, 6):
        lower = ">" if id == "S03" else ">="
        integer = f",C{n}=INT(C{n})" if unit == "sites" else ""
        valid = f"AND(ISNUMBER(C{n}),C{n}{lower}{lo},C{n}<={hi}{integer})"
        ctrl.write_formula(f"G{n}", f"=IF({valid},C{n},NA())", b.style("fine", n), "")
        b.row(
            ctrl,
            n,
            [id, label, v, unit, plane, note],
            {2: "pct" if unit == "ratio" else "input"},
            31,
        )
        ctrl.data_validation(
            f"C{n}",
            dict(
                validate="custom",
                value="=" + valid,
                error_message=f"Number {lower} {lo} and <= {hi} {unit}.",
                ignore_blank=False,
            ),
        )
    for n, (id, label, v, unit, plane, note) in enumerate(
        [
            ("S11", "HV study voltage", 12, "V", "Module pads", "DS typical only"),
            ("S12", "MV study voltage", 5, "V", "Module pads", "DS typical only"),
            (
                "S13",
                "TTP study ceiling",
                80,
                "°C",
                "Module plate",
                "50 W and MAXN cases only",
            ),
            ("D01-A", "HV positions", 39, "sites", "Connector", "Inventory only"),
            ("D01-A", "MV positions", 10, "sites", "Connector", "Inventory only"),
        ],
        33,
    ):
        b.row(ctrl, n, [id, label, v, unit, plane, note], height=28)
    owner = b.sheet(
        "Owner",
        "Owner targets   /   G11 to G14",
        "Owner assignment D01-B section 3, REV-A. The terms of this study do not establish physical capabilities.",
        ["ID", "Scope", "Owner design target and verification"],
        [14, 33, 95],
    )
    for j, line in enumerate((A / "OWNER_REQUIREMENTS.md").read_text().splitlines()):
        if line.startswith("| G"):
            parts = [v.strip() for v in line.strip("|").split("|")]
            b.row(owner, 6 + int(parts[0][1:]) - 11, parts, height=105)
    evidence = b.sheet(
        "Evidence",
        "Source evidence   /   applicability",
        "Refer to the project source register for revision history. Missing FAB, PCNs, BSP, device data and physical verification remain open.",
        [
            "ID",
            "Source",
            "Revision",
            "Location",
            "Classification",
            "Authorized use",
            "Open items",
        ],
        [11, 38, 16, 37, 33, 48, 51],
    )
    for j, r in enumerate(read(A / "SOURCE_APPLICABILITY.csv"), 6):
        b.row(evidence, j, list(r.values()), height=58)
    ass = b.sheet(
        "Assumptions",
        "Assumption ledger   /   electronic and transient cases",
        "The frozen technical basis is preserved here. Edit the study values under Controls. Definitions and applicability remain tied to the source revision.",
        [
            "ID",
            "Parameter",
            "Unit",
            "Min",
            "Study",
            "Max",
            "Plane",
            "Condition",
            "Ambient °C",
            "Duration",
            "Applicability",
            "Source",
            "Revision",
            "Location",
            "Classification",
            "Confidence",
            "Verification",
        ],
        [13, 28, 13, 15, 15, 15, 27, 45, 17, 30, 28, 18, 14, 22, 35, 18, 25],
    )
    for j, r in enumerate(
        read(A / "ENGINEERING_ASSUMPTIONS.csv") + read(A / "TRANSIENT_INPUTS.csv"), 6
    ):
        b.row(ass, j, list(r.values()), height=62)
    return summary


def check(ok, message):
    if not ok:
        raise ValueError(message)


def groups(b, loads, cases, matrix):
    inv = b.sheet(
        "Inventory",
        "Load inventory   /   conditional endpoints",
        "Use positive watt tiers for active consumers. Structural rows have no additive power term. Unmeasured current, duration, leakage and startup energy remain open.",
        [
            "ID",
            "Consumer",
            "Role",
            "Rail",
            "Location",
            "Low W",
            "Mid W",
            "High W",
            "Voltage record",
            "Sheets",
            "Evidence",
            "Plane",
            "Missing data",
            "Trace",
        ],
        [20, 39, 22, 13, 16, 14, 14, 14, 16, 21, 26, 29, 48, 27],
        BLUE,
    )
    for j, l in enumerate(loads, 6):
        act = l["ownership"] == "LOAD"
        b.row(
            inv,
            j,
            [
                l["id"],
                l["consumer"],
                l["ownership"],
                l["rail"],
                l["location"],
                *[float(l[k]) if act else "—" for k in inventory.WATTS],
                l["required_voltage"],
                l["sheets"],
                l["classification"],
                l["plane"],
                l["missing"],
                l["scope_trace"],
            ],
            {k: "input" if act else "muted" for k in (5, 6, 7)},
            42,
        )
        if act:
            inv.data_validation(
                f"F{j}:H{j}",
                dict(validate="decimal", criteria=">", value=0, ignore_blank=False),
            )
    cov = b.sheet(
        "Coverage",
        "Subsystem coverage   /   all registered sheets",
        "Exactly one owner per counted load. Linked sheets provide traceability only. All sheets remain unimplemented.",
        [
            "Sheet",
            "Function",
            "Implementation",
            "Owner IDs",
            "All linked IDs",
            "Measurements required",
        ],
        [13, 27, 22, 34, 40, 77],
    )
    for j, r in enumerate(read(A / "LOAD_COVERAGE.csv"), 6):
        b.row(
            cov,
            j,
            list(r.values()),
            height=max(38, 18 * math.ceil(len(r["open_items"]) / 54)),
        )
    op = b.sheet(
        "Scenarios",
        "Operating scenarios   /   engineering windows",
        "Timing values are rectangular study intervals. S19 and S20 require storage. The case paths show context. Do not time-sum the snapshots.",
        [
            "Case",
            "Window",
            "Class",
            "State",
            "Mode",
            "Study s",
            "Actual s",
            "Feed",
            "Ambient °C",
            "Rails",
            "Event",
            "Path",
            "Open",
        ],
        [11, 37, 10, 18, 22, 16, 14, 15, 16, 22, 46, 46, 48],
    )
    for j, c in enumerate(cases, 6):
        b.row(
            op,
            j,
            [
                c["id"],
                c["title"],
                c["class"],
                c["state"],
                c["mode"],
                float(c["duration_s"]),
                c["actual_duration_s"],
                c["feed"],
                c["temperature_C"],
                c["enabled_rails"],
                c["events"],
                c["path"],
                c["gaps"],
            ],
            {2: "flag" if c["class"] == "C" else "id"},
            56,
        )
    ph = b.sheet(
        "Phases",
        "Phase assumptions   /   whole module and overrides",
        "Whole-module phase assumptions are split across the two inputs. PERFORMANCE uses CPU_HV and CPU_MV in Inventory. Multipliers replace the steady wattage.",
        ["Key", "Unit", "Low", "Mid", "High", "Interpretation"],
        [19, 13, 17, 17, 17, 65],
        BLUE,
    )
    from_scenarios = __import__(
        (__package__ + "." if __package__ else "") + "scenarios", fromlist=["MODULE"]
    )
    phases = {}
    for j, (name, watts) in enumerate(from_scenarios.MODULE.items(), 6):
        phases[name] = j
        b.row(
            ph,
            j,
            [
                name,
                "W",
                *map(float, watts),
                "One synthetic module demand. No transient rating.",
            ],
            {2: "input", 3: "input", 4: "input"},
            31,
        )
    check(len(phases) == 6, "phase count")
    for j, (name, factor, note) in enumerate(
        [
            (
                "HV share",
                0.8,
                "HV fraction of phase totals. MV receives the complement.",
            ),
            ("Start", 2.0, "Fan startup replaces each running tier."),
            ("Stall", 3.0, "One locked fan. Other fan at its own high tier."),
            ("Idle IO", 0.25, "Idle activity on the selected switched IO loads."),
        ],
        12,
    ):
        b.row(ph, j, [name, "ratio", factor, "—", "—", note], {2: "input"}, 33)
    ph.data_validation(
        "C6:E11", dict(validate="decimal", criteria=">", value=0, ignore_blank=False)
    )
    ph.data_validation(
        "C12",
        dict(
            validate="decimal",
            criteria="between",
            minimum=0.0001,
            maximum=0.9999,
            ignore_blank=False,
        ),
    )
    ph.data_validation(
        "C13:C15", dict(validate="decimal", criteria=">", value=0, ignore_blank=False)
    )
    mat = b.sheet(
        "Activation",
        "Simultaneity matrix   /   consumer plane",
        "One 63-row block per snapshot. Read ON and OFF as modeled allocations. The RTC term is outside these sums and its actual current remains UNKNOWN.",
        [
            "Case",
            "Load ID",
            "Rail",
            "Location",
            "State or role",
            "Low W",
            "Mid W",
            "High W",
            "Coverage",
        ],
        [12, 21, 13, 17, 23, 15, 15, 15, 36],
        SLATE,
    )
    for j, r in enumerate(matrix, 6):
        index = (j - 6) % len(loads)
        pos = 6 + index
        check(
            r["id"] == loads[index]["id"]
            and r["scenario"] == cases[(j - 6) // len(loads)]["id"],
            "matrix order",
        )
        label = r["activation"]
        values = []
        for n, ch in enumerate("FGH"):
            ref = f"Inventory!{ch}{pos}"
            extra = ""
            if r["ownership"] != "LOAD" or label == "OFF":
                values.append(0)
                continue
            if label == "HIGH":
                ref = f"Inventory!H{pos}"
            elif label == "START":
                extra = "*Phases!C13"
            elif label == "STALL":
                extra = "*Phases!C14"
            elif label == "IDLE" and r["rail"] == "IO":
                extra = "*Phases!C15"
            elif label in phases:
                ref = f"Phases!{'CDE'[n]}{phases[label]}"
                extra = "*Phases!C12" if r["rail"] == "HV" else "*(1-Phases!C12)"
            else:
                check(label == "ON", label)
            # Fail closed for nonpositive or missing active terms, including cleared cells.
            expr = ref + extra
            guard = ""
            if extra:
                factor = "Phases!C12" if label in phases else extra[1:]
                guard = f",ISNUMBER({factor}),{factor}>0"
                if label in phases:
                    guard += f",{factor}<1"
            values.append(f"=IF(AND(ISNUMBER({ref}),{expr}>0{guard}),{expr},NA())")
        note = (
            "Excluded from powered load sum"
            if r["ownership"] != "LOAD"
            else "Dynamic term off" if label == "OFF" else "Conditional sensitivity"
        )
        b.row(
            mat,
            j,
            [r["scenario"], r["id"], r["rail"], r["location"], label, *values, note],
            {4: "muted" if label == "OFF" else "id", **{x: "small" for x in [5, 6, 7]}},
            19,
        )
    mat.autofilter(4, 0, 4 + len(matrix), 8)


def screens(b):
    def sheet(name, title, note, cols, widths=None):
        labels = cols.split("|")
        return b.sheet(
            name,
            title,
            note,
            labels,
            widths or [12, 11] + [16] * (len(labels) - 2),
            SLATE,
        )

    rails = sheet(
        "Rails",
        "Rail calculations   /   load terminals",
        "The three tiers change both load and efficiency. INPUT is direct. AO and IO are lumped groups. Location and rail totals must agree before any loss is added.",
        "ID|Tier|Efficiency|INPUT W|AO W|HV W|MV W|IO W|All loads W|Carrier W|Module W|External W|Residual W|Ambient °C|Fans W",
    )
    conn = sheet(
        "Connector",
        "Module connector   /   sharing and returns",
        "Uniform resistance, one elevated site per group. Other sites share the remainder. Current below a single-pin test point does not establish concurrent capacity. J62 excluded.",
        "ID|Tier|HV A|MV A|Return A|HV hot A|MV hot A|Return hot A|HV loss W|MV loss W|Return loss W|Total W|HV incl. return W|MV incl. return W|HV hot V drop|MV hot V drop",
    )
    stages = sheet(
        "Conversion",
        "Conversion   /   rail loss and controller bias",
        "Each group receives assigned contact heat before conversion. Bias is added once per active converted group. The direct INPUT branch bypasses these hypothetical stages.",
        "ID|Tier|AO loss W|HV loss W|MV loss W|IO loss W|All loss W|All bias W|AO input W|HV input W|MV input W|IO input W|Bus W|Residual W",
    )
    feed = sheet(
        "Distribution",
        "Distribution losses   /   static high-voltage branch",
        "The entire path includes cable supply and return. The other quadratic root is unsuitable for normal operation. STORAGE is isolated from the inlet. No stability claim.",
        "ID|Tier|Source V|Cable Ω|Path Ω|Δ V²|Source A|Loaded V|Other root V|Wire W|Inlet W|Guard W|Board W|All path W|Source W|Residual W",
    )
    margins = sheet(
        "Margins",
        "Engineering margins   /   one reserve",
        "The allowable load is the source ceiling divided by one plus reserve. Additional raw input and spare nameplate are different. Negative values require review.",
        "ID|Tier|Source W|Usable W|Required W|Spare label W|Extra input W|Bus W|Window s|Energy J|Energy plane|Actual load",
    )
    heat = sheet(
        "Thermal",
        "Thermal budget   /   single-path screening",
        "Inlet through board heat stays inside. Cable and remote loads are outside. TDG-10943-001 v1.3 pp5,8. Screening only. Airflow, bypass heat paths and junctions are unresolved.",
        "ID|Tier|Ambient °C|Module W|Local loads W|Conversion + bias W|Contact W|Inlet to bus W|Carrier W|External W|Cable W|Enclosure W|Balance W|TTP K/W|Balanced K/W|Uneven K/W|Fan subset W",
    )
    return rails, conn, stages, feed, margins, heat


def calculations(b, summary, loads, cases):
    rails, conn, stages, feed, margins, heat = screens(b)
    inputs = "Controls!G"
    ctl = b.w.get_worksheet_by_name("Controls")
    for j, (k, v) in enumerate(
        [("Recommended SoC", 99), ("Balanced θjp", 0.36), ("Unbalanced θjp", 0.77)], 38
    ):
        b.row(
            ctl,
            j,
            [
                "B06",
                k,
                v,
                "°C" if j == 38 else "K/W",
                "Module thermal screen",
                "TDG v1.3 pp5 and 8. Do not equate junction and plate.",
            ],
            height=34,
        )
    for idx, c in enumerate(cases):
        i = 6 + idx
        lo = 6 + 3 * idx
        high = lo + 2
        stored = c["feed"] == "STORAGE"
        first = 6 + len(loads) * idx
        last = first + len(loads) - 1
        for n, key in enumerate(LEVELS):
            j = lo + n
            prefix = [c["id"], key]
            power_col = "FGH"[n]

            def summed(k, name):
                return f'=SUMIF(Activation!{k}{first}:{k}{last},"{name}",Activation!{power_col}{first}:{power_col}{last})'

            eta = inputs + str(8 + n)
            row = [*prefix, f"=IF(AND({eta}>0,{eta}<1),{eta},NA())"]
            row.extend(summed("C", z) for z in ("INPUT", "AO", "HV", "MV", "IO"))
            row.append(f"=SUM(D{j}:H{j})")
            row.extend(summed("D", z) for z in ("carrier", "module", "external"))
            row.extend(
                [
                    f"=I{j}-SUM(J{j}:L{j})",
                    50 if c["id"] == "S22" else "=Controls!G7",
                    summed("B", "FAN?"),
                ]
            )
            b.row(rails, j, row, {8: "out"})
            count = ["Controls!C36", "Controls!C37", "Controls!G19"]
            amps = [
                f"=Rails!F{j}/Controls!C33",
                f"=Rails!G{j}/Controls!C34",
                f"=C{j}+D{j}",
            ]
            peak = [f"={z}{j}*Controls!G18/{m}" for z, m in zip("CDE", count)]
            watts = [
                f"=Controls!G17*({p}{j}^2+({z}{j}-{p}{j})^2/({m}-1))"
                for z, p, m in zip("CDE", "FGH", count)
            ]
            b.row(
                conn,
                j,
                [
                    *prefix,
                    *amps,
                    *peak,
                    *watts,
                    f"=SUM(I{j}:K{j})",
                    f"=I{j}+IF(E{j}>0,K{j}*C{j}/E{j},0)",
                    f"=L{j}-M{j}",
                    f"=F{j}*Controls!G17",
                    f"=G{j}*Controls!G17",
                ],
                {11: "out", 14: "fine", 15: "fine"},
            )
            loss = []
            up = []
            for v, z, extra in zip(
                "EFGH", "CDEF", ["", f"+Connector!M{j}", f"+Connector!N{j}", ""]
            ):
                raw = f"Rails!{v}{j}"
                loss.append(f"=({raw}{extra})*(1/Rails!C{j}-1)")
                up.append(f"={raw}{extra}+{z}{j}+IF({raw}>0,Controls!G11,0)")
            b.row(
                stages,
                j,
                [
                    *prefix,
                    *loss,
                    f"=SUM(C{j}:F{j})",
                    f'=COUNTIF(Rails!E{j}:H{j},">0")*Controls!G11',
                    *up,
                    f"=Rails!D{j}+SUM(I{j}:L{j})",
                    f"=M{j}-Rails!I{j}-Connector!L{j}-G{j}-H{j}",
                ],
                {12: "out"},
            )
            bus = f"Conversion!M{j}"
            if stored:
                dist = ["NA"] * 14
            else:
                dist = [
                    "=Controls!G6",
                    f"=Controls!G12*(1+Controls!G13*(Rails!N{j}-25))",
                    f"=D{j}+SUM(Controls!G14:G16)",
                    f"=C{j}^2-4*E{j}*{bus}",
                    f"=IF(AND(F{j}>0,C{j}>0,E{j}>0),2*{bus}/(C{j}+SQRT(F{j})),NA())",
                    f"=C{j}-E{j}*G{j}",
                    f"=G{j}*E{j}",
                    f"=D{j}*G{j}^2",
                    *[f"=Controls!G{x}*G{j}^2" for x in range(14, 17)],
                    f"=SUM(J{j}:M{j})",
                    f"=C{j}*G{j}",
                    f"=O{j}-{bus}-N{j}",
                ]
            b.row(feed, j, [*prefix, *dist], {6: "out", 14: "out"})
            names = (
                ["NA"] * 5
                if stored
                else [
                    f"=Distribution!O{j}",
                    "=Controls!G21/(1+Controls!G20)",
                    f"=C{j}*(1+Controls!G20)",
                    f"=Controls!G21-E{j}",
                    f"=D{j}-C{j}",
                ]
            )
            b.row(
                margins,
                j,
                [
                    *prefix,
                    *names,
                    f"={bus}",
                    f"=Scenarios!F{i}",
                    f"=I{j}*{'H' if stored else 'C'}{j}",
                    "Stored bus" if stored else "Adapter DC",
                    "UNKNOWN",
                ],
                {4: "out", 5: "out", 6: "out"},
            )
            b.row(
                heat,
                j,
                [
                    *prefix,
                    f"=Rails!N{j}",
                    f"=Rails!K{j}",
                    f"=Rails!J{j}",
                    f"=Conversion!G{j}+Conversion!H{j}",
                    f"=Connector!L{j}",
                    "NA" if stored else f"=SUM(Distribution!K{j}:M{j})",
                    f"=SUM(E{j}:H{j})",
                    f"=Rails!L{j}",
                    "NA" if stored else f"=Distribution!J{j}",
                    f"=D{j}+I{j}",
                    (
                        f"={bus}-J{j}-L{j}"
                        if stored
                        else f"=Distribution!O{j}-J{j}-K{j}-L{j}"
                    ),
                    f'=IF(D{j}>0,(Controls!C35-C{j})/D{j},"NA")',
                    *[
                        f'=IF(D{j}>0,MIN(N{j},(Controls!C38-C{j})/D{j}-Controls!C{k}),"NA")'
                        for k in (39, 40)
                    ],
                    f"=Rails!O{j}",
                ],
                {8: "out", 11: "out", 14: "small", 15: "small"},
            )
        if stored:
            values = ["NA"] * 5
            flag = "Storage only"
        else:
            values = [
                *[f"=Margins!C{x}" for x in range(lo, lo + 3)],
                f"=Margins!E{high}",
                f"=Margins!F{high}",
            ]
            flag = f'=IF(F{i}>Controls!G21,"Above ceiling",IF(H{i}<0,"Reserve shortfall","Within study threshold"))'
        b.row(
            summary,
            i,
            [
                c["id"],
                c["title"],
                c["class"],
                *values,
                f"=Margins!H{high}",
                flag,
                f"=Rails!N{high}",
            ],
            {2: "flag" if c["class"] == "C" else "id", 6: "out", 7: "out", 9: "flag"},
            31,
        )
    for sh, region in [(summary, "H6:H36"), (margins, "F6:G98"), (heat, "O6:P98")]:
        sh.conditional_format(
            region, dict(type="cell", criteria="<", value=0, format=b.warn)
        )


def additional(b):
    cable = b.sheet(
        "Cable",
        "Cable analysis   /   two different reference planes",
        "Left block uses a prescribed terminal power. Right block prescribes that same wattage at the protected bus. Current is different. A positive discriminant is a static test only.",
        [
            "ID",
            "Study W",
            "Source V",
            "Ambient °C",
            "Cable Ω",
            "Full path Ω",
            "If source • A",
            "Bus W received",
            "If bus • Δ V²",
            "Source A needed",
            "Loaded V",
            "Source W needed",
            "Wire W",
            "High V root limit W",
            "Static status",
        ],
        [12, 13, 13, 14, 14, 14, 15, 16, 16, 16, 16, 17, 15, 18, 17],
    )
    j = 5
    for temp in (0, 25, 40, 50):
        for v in (19, 24, 28):
            for p in model.POINTS:
                j += 1
                b.row(
                    cable,
                    j,
                    [
                        f"DC{j-5:02}",
                        p,
                        v,
                        temp,
                        f"=Controls!G12*(1+Controls!G13*(D{j}-25))",
                        f"=E{j}+SUM(Controls!G14:G16)",
                        f"=B{j}/C{j}",
                        f"=B{j}-G{j}^2*F{j}",
                        f"=C{j}^2-4*B{j}*F{j}",
                        f"=IF(I{j}>0,2*B{j}/(C{j}+SQRT(I{j})),NA())",
                        f"=C{j}-J{j}*F{j}",
                        f"=C{j}*J{j}",
                        f"=E{j}*J{j}^2",
                        f"=C{j}^2/(4*F{j})",
                        f'=IF(I{j}<=0,"Fold / invalid",IF(L{j}>Controls!G21,"Over ceiling","Static only"))',
                    ],
                    {7: "out", 11: "out", 14: "flag"},
                )
    # Analytic R→0 limit. Keep the physical cable validation strict.
    b.row(
        cable,
        90,
        [
            "Ideal",
            "=Controls!G21",
            "=Controls!G6",
            "NA",
            0,
            0,
            "=B90/C90",
            "=B90-G90^2*F90",
            "=C90^2-4*B90*F90",
            "=2*B90/(C90+SQRT(I90))",
            "=C90-J90*F90",
            "=C90*J90",
            "=E90*J90^2",
            "Unbounded",
            "Math only",
        ],
        {7: "out", 11: "out", 14: "flag"},
    )
    pulse = b.sheet(
        "Peak",
        "Peak loading   /   repeated adapter pulses",
        "TR09–10. Each event asks for the peak study power at adapter terminals. The mean includes a separate recharge penalty. Energy balance alone cannot certify an overload.",
        [
            "ID",
            "Peak W",
            "Base W",
            "Pulse s",
            "Period s",
            "Rate Hz",
            "Pulse J",
            "Excess J",
            "Recharge η",
            "Mean W",
            "Buffered mean W",
            "Recovery margin J",
            "Reserved margin W",
            "Comment",
        ],
        [12, 13, 13, 13, 13, 13, 13, 13, 14, 14, 15, 16, 16, 22],
        GOLD,
    )
    j = 5
    for base in (120, 192, 240):
        for dt in (0.001, 0.01, 0.02, 0.1, 1, 10):
            for mult in (2, 5, 10, 100):
                j += 1
                b.row(
                    pulse,
                    j,
                    [
                        f"RP{j-5:02}",
                        "=Controls!G22",
                        base,
                        dt,
                        f"=D{j}*{mult}",
                        f"=1/E{j}",
                        f"=B{j}*D{j}",
                        f"=MAX(0,B{j}-Controls!G21)*D{j}",
                        0.90,
                        f"=(G{j}+C{j}*(E{j}-D{j}))/E{j}",
                        f"=J{j}+H{j}*(1/I{j}-1)/E{j}",
                        f"=(Controls!G21-C{j})*(E{j}-D{j})*I{j}-H{j}",
                        f"=Controls!G21-K{j}*(1+Controls!G20)",
                        f'=IF(L{j}<0,"Recovery deficit","Energy only")',
                    ],
                    {10: "out", 13: "flag"},
                )
    pulse.conditional_format(
        "L6:M77", dict(type="cell", criteria="<", value=0, format=b.warn)
    )
    hold = b.sheet(
        "Ride",
        "Ride-through   /   loaded terminal floor",
        "A separate ideal control has no loss. The adverse model integrates a constant downstream demand with ESR and fractional capacitance available. No capacitor or UVLO is selected.",
        [
            "Basis",
            "Load W",
            "Time s",
            "Open start V",
            "Loaded floor V",
            "Efficiency",
            "ESR Ω",
            "Available ratio",
            "Delivered J",
            "Bank W",
            "RP V²",
            "Initial terminal V",
            "Final open V",
            "Usable J/F",
            "Effective F",
            "Nominal F",
            "ESR heat J",
            "Initial A",
            "Ending A",
        ],
        [17, 12, 12, 15, 15, 14, 12, 15, 16, 15, 13, 15, 15, 15, 16, 16, 15, 15, 15],
        GOLD,
    )
    j = 5
    for p in ["=Controls!G24", 60, *model.POINTS]:
        for adverse in (False, True):
            j += 1
            b.row(
                hold,
                j,
                [
                    "ADVERSE" if adverse else "IDEAL",
                    p,
                    "=Controls!G23",
                    "=Controls!G25",
                    "=Controls!G26",
                    "=Controls!G27" if adverse else 1,
                    "=Controls!G28" if adverse else 0,
                    "=PRODUCT(Controls!G29:G32)" if adverse else 1,
                    f"=B{j}*C{j}",
                    f"=B{j}/F{j}",
                    f"=J{j}*G{j}",
                    f"=IF(D{j}^2>4*K{j},(D{j}+SQRT(D{j}^2-4*K{j}))/2,NA())",
                    f"=E{j}+K{j}/E{j}",
                    f"=IF(AND(D{j}>M{j},E{j}^2>K{j},C{j}>0,H{j}>0,H{j}<=1,F{j}>0,F{j}<=1),0.5*(L{j}^2-E{j}^2)-K{j}*LN(L{j}/E{j}),NA())",
                    f"=J{j}*C{j}/N{j}",
                    f"=O{j}/H{j}",
                    f"=O{j}*K{j}*(LN(L{j}/E{j})-K{j}/2*(1/E{j}^2-1/L{j}^2))",
                    f"=J{j}/L{j}",
                    f"=J{j}/E{j}",
                ],
                {8: "out", 13: "small", 14: "fine", 15: "fine", 16: "fine"},
            )
    hold.merge_range(
        "A25:I26",
        "The first two rows follow the editable retained-load assumption. Remaining rows sweep the same DC delivery points with shared bridge settings.",
        b.note,
    )
    hold.merge_range(
        "A27:I28",
        "20 ms does not establish flush completion, software shutdown or repeated interruption readiness. Charge, detection, derating and safe restart require measurement.",
        b.note,
    )


def generate(path, v=24, t=25):
    loads = read(A / "LOAD_REGISTER.csv")
    cases = read(A / "OPERATING_SCENARIOS.csv")
    matrix = read(A / "SIMULTANEITY_MATRIX.csv")
    b = Book(path)
    summary = inputs(b)
    groups(b, loads, cases, matrix)
    calculations(b, summary, loads, cases)
    additional(b)
    b.legends()
    ctrl = b.w.get_worksheet_by_name("Controls")
    ctrl.write("C6", v, b.style("input", 6))
    ctrl.write("C7", t, b.style("input", 7))
    b.w.close()


def calc(work, v, t):
    draft = work / f"draft-{v}-{t}.xlsx"
    generate(draft, v, t)
    return draft, recalculate(draft, work / f"calc-{v}-{t}")


def recalculate(draft, out):
    """Force full OOXML calculation in a fresh isolated LibreOffice profile."""
    out.mkdir()
    profile = (out / "profile").resolve()
    (profile / "user").mkdir(parents=True)
    (profile / "user/registrymodifications.xcu").write_text(
        """<?xml version="1.0" encoding="UTF-8"?>
<oor:items xmlns:oor="http://openoffice.org/2001/registry">
<item oor:path="/org.openoffice.Office.Calc/Formula/Load"><prop oor:name="OOXMLRecalcMode" oor:op="fuse"><value>0</value></prop></item>
</oor:items>"""
    )
    proc = subprocess.run(
        [
            "soffice",
            "-env:UserInstallation=" + profile.as_uri(),
            "--headless",
            "--convert-to",
            "xlsx",
            "--outdir",
            str(out),
            str(draft),
        ],
        capture_output=True,
        text=True,
        timeout=150,
    )
    (out / "recalculation.log").write_text(proc.stdout + proc.stderr)
    calculated = out / draft.name
    check(
        proc.returncode == 0 and calculated.exists(),
        "LibreOffice did not produce workbook",
    )
    return calculated


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def copy_caches(original, recalculated, destination):
    """Retain original styles and row references. Only take evaluated values from Calc."""
    q = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    calcbook = load_workbook(recalculated, data_only=True)
    formulas = Counter()
    with zipfile.ZipFile(original) as src, zipfile.ZipFile(
        destination, "x", compression=zipfile.ZIP_DEFLATED
    ) as out:
        for name in src.namelist():
            payload = src.read(name)
            if name.startswith("xl/worksheets/sheet") and name.endswith(".xml"):
                sheet = calcbook.worksheets[int(name.split("sheet")[-1][:-4]) - 1]
                tree = etree.fromstring(payload)
                for c in tree.iter(q + "c"):
                    if c.find(q + "f") is None:
                        continue
                    address = c.attrib["r"]
                    v = c.find(q + "v")
                    calc = sheet[address]
                    check(
                        calc.value is not None and calc.data_type != "e",
                        f"{sheet.title}!{address} {calc.value}",
                    )
                    v.text = str(calc.value)
                    if isinstance(calc.value, str):
                        c.set("t", "str")
                    else:
                        check(math.isfinite(calc.value), f"nonfinite {address}")
                    formulas[sheet.title] += 1
                payload = etree.tostring(
                    tree, xml_declaration=True, encoding="UTF-8", standalone=True
                )
            out.writestr(name, payload)
    calcbook.close()
    with zipfile.ZipFile(destination) as out:
        check(out.testzip() is None, "output CRC")
    return formulas


def compare(book, v, t):
    calc = load_workbook(book, data_only=True)
    counts = Counter()
    worst = {}

    def same(page, ref, want, channel="model", bridge=False):
        tol_abs, tol_rel = (HOLD_ABS, HOLD_REL) if bridge else (DC_ABS, DC_REL)
        got = calc[page][ref].value
        if isinstance(want, str) and want == "NA":
            check(got == "NA", f"{page}!{ref} expected NA")
            counts["storage_exclusion"] += 1
            return
        expected = float(want)
        check(isinstance(got, (float, int)), f"nonnumeric {page}!{ref} {got}")
        err = abs(got - expected)
        counts[channel] += 1
        if channel not in worst or err > worst[channel]["error"]:
            worst[channel] = {"cell": page + "!" + ref, "error": err}
        check(
            err <= tol_abs + tol_rel * abs(expected),
            f"mismatch {page}!{ref} {got} vs {want}",
        )

    check(len(calc.sheetnames) >= 15, "sheet count")
    for row in calc:
        for cells in row:
            for c in cells:
                check(
                    c.data_type != "e",
                    f"Calc error {row.title}!{c.coordinate} {c.value}",
                )
    cases = list(model.inputs())
    matrix = read(A / "SIMULTANEITY_MATRIX.csv")
    for j, item in enumerate(matrix, 6):
        for c, key in zip("FGH", inventory.WATTS):
            same("Activation", c + str(j), item[key], "allocation")
    mapping = {
        "Rails": dict(
            D="INPUT_W",
            E="AO_W",
            F="HV_W",
            G="MV_W",
            H="IO_W",
            I="load_W",
            J="carrier_W",
            K="module_W",
            L="external_W",
        ),
        "Connector": dict(
            C="HV_A",
            D="MV_A",
            F="HV_peak_A",
            G="MV_peak_A",
            H="return_peak_A",
            K="return_W",
            L="contact_W",
            M="HV_contact_W",
            N="MV_contact_W",
        ),
        "Conversion": dict(
            C="AO_loss_W",
            D="HV_loss_W",
            E="MV_loss_W",
            F="IO_loss_W",
            G="conversion_W",
            H="bias_W",
            I="AO_up_W",
            J="HV_up_W",
            K="MV_up_W",
            L="IO_up_W",
            M="bus_W",
        ),
        "Distribution": dict(
            G="current_A",
            H="terminal_V",
            I="low_branch_V",
            J="wire_W",
            K="inlet_W",
            L="protection_W",
            M="board_W",
            N="feed_W",
            O="adapter_W",
        ),
        "Margins": dict(
            C="adapter_W", E="rating_W", F="margin_W", G="expansion_W", H="bus_W"
        ),
    }
    for idx, (case, m, loads) in enumerate(cases):
        storage = case["feed"] == "STORAGE"
        temp = 50 if case["id"] == "S22" else t
        for n, key in enumerate(LEVELS):
            j = 6 + idx * 3 + n
            eta = model.LEVELS[key]
            rails, loc = model.aggregate(m, loads, key)
            out = model.solve(rails, v, temp, eta, storage=storage)
            check(out is not None, "unclosed sensitivity")
            out.update({k + "_W": p for k, p in loc.items()})
            # Derive an independent input vector directly from the activation table.
            raw = [
                r
                for r in matrix
                if r["scenario"] == case["id"] and r["ownership"] == "LOAD"
            ]
            independent_rails = {
                k: math.fsum(float(x[key + "_W"]) for x in raw if x["rail"] == k)
                for k in independent.RAILS
            }
            oracle = independent.oracle(independent_rails, v, temp, eta)
            for tab, headers in mapping.items():
                for column, field in headers.items():
                    same(tab, f"{column}{j}", out[field])
                    if field in oracle and out[field] != "NA":
                        same(tab, f"{column}{j}", oracle[field], "independent")
            for sh, col in [("Rails", "M"), ("Conversion", "N"), ("Thermal", "M")] + (
                [] if storage else [("Distribution", "P")]
            ):
                same(sh, f"{col}{j}", 0, "balance")
            same("Summary", f"{'DEF'[n]}{idx+6}", out["adapter_W"], "summary")
            if n == 2:
                for k, f in zip("GHI", ["rating_W", "margin_W", "bus_W"]):
                    same("Summary", f"{k}{idx+6}", out[f], "summary")
            source = out["bus_W" if storage else "adapter_W"]
            same(
                "Margins", f"J{j}", float(source) * float(case["duration_s"]), "energy"
            )
            wire = (
                0
                if storage
                else oracle["current_A"] ** 2 * 0.04 * (1 + 0.00393 * (temp - 25))
            )
            heat = (
                oracle["bus_W" if storage else "adapter_W"]
                - math.fsum(
                    float(x[key + "_W"]) for x in raw if x["location"] == "external"
                )
                - wire
            )
            module = independent_rails["MV"] + independent_rails["HV"]
            same("Thermal", f"L{j}", heat, "independent_thermal")
            same("Thermal", f"I{j}", heat - module, "independent_thermal")
            same(
                "Thermal",
                f"Q{j}",
                sum(float(x[key + "_W"]) for x in raw if x["id"] in ["FAN1", "FAN2"]),
                "fan_subset",
            )
            if module:
                lim = (80 - temp) / module
                same("Thermal", f"N{j}", lim, "thermal")
                for col, jp in [("O", 0.36), ("P", 0.77)]:
                    same(
                        "Thermal",
                        f"{col}{j}",
                        min(lim, (99 - temp) / module - jp),
                        "thermal",
                    )
    # The power sweep does not use the adjustable operating voltage and ambient.
    for j in range(6, 90):
        p, x, temp = [float(calc["Cable"][f"{c}{j}"].value) for c in "BCD"]
        wire = 0.04 * (1 + 0.00393 * (temp - 25))
        i = float(
            independent.feed_current(*map(independent.number, [p, x, wire + 0.03]))
        )
        for col, want in [
            ("G", p / x),
            ("H", p - (p / x) ** 2 * (wire + 0.03)),
            ("J", i),
            ("K", x - i * (wire + 0.03)),
            ("L", x * i),
            ("M", wire * i * i),
        ]:
            same("Cable", f"{col}{j}", want, "feed_sweep")
    for j in range(6, 78):
        base, dt, period = [float(calc["Peak"][f"{c}{j}"].value) for c in "CDE"]
        charged = (base * (period - dt) + 300 * dt + 60 * dt * (1 / 0.9 - 1)) / period
        for col, want in [
            ("G", 300 * dt),
            ("H", 60 * dt),
            ("K", charged),
            ("L", (240 - base) * (period - dt) * 0.9 - 60 * dt),
            ("M", 240 - 1.25 * charged),
        ]:
            same("Peak", f"{col}{j}", want, "pulses")
    for j in range(6, 24):
        p = float(calc["Ride"][f"B{j}"].value)
        eta, esr, frac = (0.9, 0.02, 0.5832) if j % 2 else (1, 0, 1)
        r = transients.hold(p, 0.02, 24, 16, eta, esr, frac)
        independent_r = independent.bridge(eta, esr, frac) if p == 240 else {}
        for col, key in zip(
            "ILMOPQRS",
            "delivered_J initial_terminal_V final_open_V effective_F nominal_F dissipated_esr_J start_current_A end_current_A".split(),
        ):
            same("Ride", f"{col}{j}", r[key], "hold", True)
            if key in independent_r:
                same("Ride", f"{col}{j}", independent_r[key], "independent_hold", True)
    details = dict(
        voltage_V=v,
        ambient_C=t,
        S22_C=50,
        scenarios=len(cases),
        tiers=len(LEVELS),
        checks=dict(counts),
        worst_absolute=worst,
        S12_W=[calc["Summary"][f"{k}17"].value for k in "DEF"],
        S13_W=[calc["Summary"][f"{k}18"].value for k in "DEF"],
    )
    calc.close()
    return details


def verify_case(folder, voltage, temperature):
    draft, recalc = calc(folder, voltage, temperature)
    candidate = folder / f"checked-{voltage}-{temperature}.xlsx"
    formulas = copy_caches(draft, recalc, candidate)
    report = compare(candidate, voltage, temperature)
    report.update(
        cached_by_sheet=dict(formulas),
        cached_formulas=sum(formulas.values()),
        recalculation_sha256=digest(recalc),
        checked_sha256=digest(candidate),
    )
    (folder / f"checks-{voltage}-{temperature}.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )
    print(
        voltage,
        temperature,
        report["cached_formulas"],
        "verified",
        report["S12_W"],
        flush=True,
    )
    return report


def publish(out, working):
    folder = Path(tempfile.mkdtemp(prefix="workbook-", dir=working))
    print(folder, flush=True)
    # Freeze numerical expectations and tolerances before importing candidate spreadsheet results.
    source_files = [
        A / p
        for p in [
            "LOAD_REGISTER.csv",
            "LOAD_COVERAGE.csv",
            "OPERATING_SCENARIOS.csv",
            "SIMULTANEITY_MATRIX.csv",
            "ENGINEERING_ASSUMPTIONS.csv",
            "SOURCE_APPLICABILITY.csv",
            "OWNER_REQUIREMENTS.md",
            "TRANSIENT_INPUTS.csv",
        ]
    ]
    sources = {str(q.relative_to(inventory.ROOT)): digest(q) for q in source_files}
    checks = dict(
        tolerance="absolute plus relative times absolute reference",
        dc_abs=DC_ABS,
        dc_rel=DC_REL,
        hold_abs=HOLD_ABS,
        hold_rel=HOLD_REL,
        libreoffice=subprocess.check_output(
            ["soffice", "--version"], text=True
        ).strip(),
        scope="Recalculated sensitivities. Inventory and switch states fixed. S22 stays at 50 degC. No physical qualification.",
        method="Blank producer caches. Force OOXML import recalculation. Transfer only evaluated cell results to the original formula file. Verify readback against primary and independent implementations.",
        sources=sources,
    )
    (folder / "criteria.json").write_text(json.dumps(checks, indent=2) + "\n")
    variants = [(24, 25), (19, 50), (28, 0), (24, 40)]
    from concurrent.futures import ThreadPoolExecutor

    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(verify_case, folder, v, t) for v, t in variants]
        reports = [j.result() for j in jobs]
    check(
        all(digest(inventory.ROOT / q) == s for q, s in sources.items()),
        "input changed during validation",
    )
    src = folder / "checked-24-25.xlsx"
    checks.update(
        sha256=digest(src),
        sheet_count=len(load_workbook(src, read_only=True).sheetnames),
        runs=reports,
    )
    report = folder / "workbook.json"
    report.write_text(json.dumps(checks, indent=2) + "\n")
    for artifact in (out / TITLE, out / "workbook.json"):
        check(
            not artifact.exists(),
            "provide an empty destination for new workbook outputs",
        )
    shutil.copyfile(src, out / TITLE)
    shutil.copyfile(report, out / "workbook.json")
    print(TITLE, checks["sha256"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path, help="Private output directory")
    parser.add_argument(
        "working", type=Path, help="Private workspace for verification artifacts"
    )
    options = parser.parse_args()
    publish(options.out, options.working)
