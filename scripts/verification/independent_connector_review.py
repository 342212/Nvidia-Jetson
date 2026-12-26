"""A06-V. Build a source model first, then audit read-only snapshots.

Run from the repository root. Only counts and reviewer assessments are public.
Dependencies: openpyxl, PyMuPDF and Poppler pdftotext. No Office execution.
"""
import argparse
import csv
import hashlib
import io
import json
import re
import sqlite3
import subprocess
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET

import fitz
import openpyxl
from openpyxl.utils import get_column_letter, range_boundaries

BASE = "df22b38e348ff58d966dc750900eae58bc82ffb4"
ROOT = Path(__file__).resolve().parents[2]
DATABASE = ROOT / "hardware/pinmux/connector/orion_connector.sqlite"
REQ = ROOT / "engineering/requirements/database"
PIN = "Jetson_AGX_Orin_DG"
GRID = "Jetson_AGX_Orin_Pin_Matrix"
LEGEND = "Readme_Legend_Revision_History"
MUX = "Jetson_AGX_Orin"
FIELDS = ("EXACT_MATCH", "SEMANTIC_MATCH", "DOCUMENTED_EXCEPTION", "SOURCE_CONFLICT",
          "INSUFFICIENT_EVIDENCE", "IMPLEMENTATION_ERROR", "NOT_APPLICABLE")
EXACT, SAME, NOTE, CONFLICT, UNKNOWN, ERROR, NA = FIELDS
ACCEPT = "ACCEPTABLE_FOR_PRELIMINARY_SYMBOL"
CHANGE, REVIEW, BLOCK = "CHANGE_RECOMMENDED", "REVIEW_REQUIRED", "BLOCKED"
AXIS = "ABCDEFGHJKL"


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n")


def table(path, rows):
    with path.open("w", newline="") as fd:
        out = csv.DictWriter(fd, fieldnames=list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def read(path):
    with path.open(newline="") as fd:
        return list(csv.DictReader(fd))


def workbook(data, titles):
    """Two readers. Resolve strings from XML, keep formulas separate, never read caches."""
    wb = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=False)
    z = zipfile.ZipFile(io.BytesIO(data))
    strings = ["".join(t.text or "" for t in si.iterfind(".//{*}t"))
               for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    meta = ET.fromstring(z.read("xl/workbook.xml"))
    sheets = {}
    formulas = {}
    validations = []
    for title in titles:
        index = wb.sheetnames.index(title) + 1
        cells = {}
        form = {}
        xml = ET.fromstring(z.read(f"xl/worksheets/sheet{index}.xml"))
        for c in xml.iterfind(".//{*}c"):
            addr, val = c.get("r"), c.findtext("{*}v")
            if c.find("{*}f") is not None:
                form[addr] = ET.tostring(c.find("{*}f"), encoding="unicode")
            elif val is not None:
                cells[addr] = strings[int(val)] if c.get("t") == "s" else val
        observed = {}
        formula_cells = set()
        for row in wb[title]:
            for cell in row:
                if cell.data_type == "f":
                    formula_cells.add(cell.coordinate)
                elif cell.value is not None:
                    observed[cell.coordinate] = str(int(cell.value) if cell.data_type == "b" else cell.value)
        # Date formatting and boolean/numeric display differ on ancillary history sheets.
        if title in (PIN, GRID, MUX):
            check(formula_cells == set(form), title + " formula locations")
            for k in cells.keys() | observed.keys():
                a, b = cells.get(k), observed.get(k)
                if a != b:
                    check(a and b and float(a) == float(b), (title, k, a, b))
        sheets[title] = cells
        formulas[title] = form
        if title == MUX:
            validations = [(v.get("sqref"), v.findtext("{*}formula1"))
                           for v in xml.iterfind(".//{*}dataValidation")]
    wb.close()
    names = [(n.get("name"), n.get("localSheetId"), n.text or "")
             for n in meta.iterfind(".//{*}definedName")]
    return sheets, formulas, validations, names


def indexed(sheet, key, first):
    rows = defaultdict(dict)
    for address, value in sheet.items():
        col, number = re.fullmatch(r"([A-Z]+)([0-9]+)", address).groups()
        if int(number) >= first:
            rows[int(number)][col] = value
    result = {}
    for n, row in rows.items():
        if key not in row or not re.fullmatch("[A-Z][0-9]+", row[key]):
            continue
        check(row[key] not in result, ("duplicate position", row[key]))
        result[row[key]] = (n, row)
    return result


def printed(guide):
    """Read actual PDF word centres under printed column headers. No workbook lookup."""
    result = {}
    for page in (5, 6, 7):
        words = guide[page + 13].get_text("words")
        headers = {}
        for x, y, right, _, word, *_ in words:
            if word in AXIS and len(word) == 1 and 65 < y < 730:
                if word in ("A", "G"):
                    headers = {}
                headers[word] = (x + right) / 2
            if x > 100 or not re.fullmatch(r"\d\d", word):
                continue
            check("".join(headers) in ("ABCDEF", "GHJKL"), (page, word, headers))
            for left, top, end, _, label, *_ in words:
                if left < 100 or abs(top - y) > 3:
                    continue
                col = min(headers, key=lambda c: abs(headers[c] - (left + end) / 2))
                key = col + str(int(word))
                result.setdefault(key, []).append(label)
    return {k: " ".join(v) for k, v in result.items()}


def template(mux, dv, names, formulas, private):
    rules = [(ref, f) for ref, f in dv if re.search(r"\bAS\d", ref)]
    check(len(rules) == 1 and rules[0][1] == "$E10:$J10", "AS validation changed")
    targets = set()
    for part in rules[0][0].split():
        left, start, right, end = range_boundaries(part)
        check(left == right == 45, "AS range")
        targets.update(range(start, end + 1))
    broken = [n for n in names if "#REF!" in n[2]]
    matches = defaultdict(list)
    for i, r in mux.values():
        for col in "EFGHIJ":
            if r.get(col):
                matches[r[col]].append(col + str(i))
    outside = {}
    offsets = Counter()
    covered = 0
    for k, (i, r) in mux.items():
        covered += i in targets
        check(not any(c + str(i) in formulas for c in ("AS", *"EFGHIJ")), (i, "formula"))
        if r.get("AS") and r["AS"] not in [r.get(c) for c in "EFGHIJ"]:
            refs = matches[r["AS"]]
            outside[k] = dict(row=i, label=r["B"], template=r["AS"], in_validation=i in targets,
                              elsewhere=refs, choices=[r.get(c) for c in "EFGHIJ"])
            offsets[str(int(refs[0][1:]) - i) if len(refs) == 1 else "other"] += 1
    write_json(private / "pinmux_review.json", dict(mismatches=outside, broken=broken, rules=rules))
    return outside, dict(module_rows=len(mux), validation_covered=covered,
                         validation_first=rules[0][0].split()[0], minimum_row=min(targets),
                         different_rows=len(outside), offsets=offsets, names=len(names),
                         groups=Counter(x["label"][:3] for x in outside.values()),
                         broken_names=len(broken), global_broken=sum(n[1] is None for n in broken))


def evidence(inputs, private):
    catalog = {r["source_id"]: r for r in read(ROOT / "documentation/nvidia/A05_SOURCE_CATALOG.csv")}
    hashes = {}

    def verify(tag, content):
        hashes[tag] = hashlib.sha256(content).hexdigest()
        check(hashes[tag] == catalog[tag]["sha256"], "source hash " + tag)
        return content

    dg = fitz.open(stream=verify("DG", (inputs / "DG.pdf").read_bytes()), filetype="pdf")
    ds = fitz.open(stream=verify("DS", (inputs / "DS.pdf").read_bytes()), filetype="pdf")
    pin, form, _, _ = workbook(verify("PIN", dg.embfile_get(2)), [LEGEND, GRID, PIN])
    sch = verify("SCH", dg.embfile_get(3))
    mx, mf, dv, names = workbook(verify("MUX", (inputs / "MUX.xlsm").read_bytes()),
                                  ["Customer-Readme", MUX])
    check(float(pin[LEGEND]["C23"]) == 1.5 and float(mx["Customer-Readme"]["C25"]) == 2.2, "revision")
    write_json(private / "raw.json", dict(cells=pin | mx, formulas=form | mf, names=names))
    checklist = openpyxl.load_workbook(io.BytesIO(sch), read_only=True)
    for sheet, index, word in (("Power", 14, "PMIC_BBATT"), ("Power", 23, "VDDIN_PWR_BAD_N"),
                               ("Power", 30, "MODULE_SLEEP_N"), ("USB_PEX_MGBE", 65, "UPHY_REFCLK1")):
        check(word in str([c.value for c in checklist[sheet][index]]), (sheet, index))
    checklist.close()
    pins = indexed(pin[PIN], "C", 2)
    mux = indexed(mx[MUX], "A", 9)
    grid = pin[GRID]
    check("".join(grid[c + "1"] for c in "BCDEFGHIJKL") == AXIS, "matrix columns")
    matrix = {}
    for row in range(2, 67):
        n = grid["A" + str(row)]
        check(str(row - 1) == n, "matrix rows")
        for c in "BCDEFGHIJKL":
            addr = c + str(row)
            if addr in grid:
                matrix[grid[c + "1"] + n] = (addr, grid[addr])
    pdf = printed(dg)
    write_json(private / "matrix.json", dict(printed=pdf, workbook=matrix))
    check(pins.keys() == matrix.keys() == pdf.keys() and mux.keys() <= pins.keys(),
          ("positions", pins.keys() ^ pdf.keys(), pins.keys() ^ matrix.keys()))
    notes = {}
    for k, (index, p) in pins.items():
        check(p["B"] == k[0] + k[1:].zfill(2), ("sort ID", k))
        label = matrix[k][1]
        if label != p["D"]:
            notes[k] = label
            check((label.startswith(p["D"] + "/GND_LOOP_") or
                   (k == "J62" and "0Ω" in label and "0Ω" in p["J"]) or
                   (k == "L53" and "JAO: RSVD" in label and "JAO: RSVD" in p["J"])), k)
        expected = {"L53": "RSVD for JAO", "J62": "RSVD Connect to GND"}.get(k, label)
        check(expected == pdf[k], ("printed", k, expected, pdf[k]))
        if k in mux:
            check(mux[k][1]["B"] in (p["D"], p["E"]), ("alias", k))
    outside, summary = template(mux, dv, names, mf[MUX], private)
    text = subprocess.check_output(["pdftotext", "-layout", str(inputs / "DG.pdf"), "-"]).decode()
    pages = {i - 13: " ".join(page.split()) for i, page in enumerate(text.split("\f"))}
    rails = {}
    for rail in ("SYS_VIN_HV", "SYS_VIN_MV"):
        note = re.search(rail + r" pin #s: ([A-L0-9, ]+)\.", pages[18])[1]
        rails[rail] = note.split(", ")
    rails["PMIC_BBATT"] = re.findall(r"(\w\d+) PMIC_BBATT", pages[16])
    rails["GND"] = [k for k, label in pdf.items() if label == "GND"]
    limits = {}
    for rail, locs in rails.items():
        check(sorted(locs) == sorted(k for k, (_, p) in pins.items() if p["D"] == rail),
              ("power roster", rail))
        if rail != "GND":
            limits[rail] = re.search(rail + r" ([\d.]+) ([\d.]+) ([\d.]+) V",
                                     " ".join(ds[48].get_text().split())).groups()
    lanes = {}
    for block, part in enumerate(re.split(r"Table 7-[456]\.", pages[37])[1:]):
        for number, lane in re.findall(r"UPHY_RX(\d+)/TX\1 Lane (\d+)", part):
            lanes[number] = (block, int(lane))
    stats = dict(hashes=hashes, matrix_populated=len(matrix), annotations=len(notes),
                 printed_agree=len(pdf), blank=65 * len(AXIS) - len(matrix),
                 repeated={n: v for n, v in Counter(p["D"] for _, p in pins.values()).items() if v > 1},
                 pinmux=summary, operating=limits, uphy_resources=len(lanes))
    check(all(f"Pin {k}" in pages[9] for k in ("A3", "A63", "L3", "L63")), "orientation")
    check(all(t in pages[n] for n, t in [
        (45, "E26 UPHY_REFCLK1_N"), (49, "UPHY_REFCLK1_N/P DIFF IN"), (112, "J62"),
        (16, "L55 VDDIN_PWR_BAD_N"), (17, "J60 MODULE_SLEEP_N"), (17, "L52 MODULE_SHDN_N"),
        (17, "A61 SYSTEM_OC_N"), (16, "D37 PMIC_BBATT")]), "critical references")
    return pins, mux, matrix, outside, lanes, limits, pages, stats


def present(s):
    return None if s in (None, "", "−", "na") else s


def member(p, m, lanes, pages):
    """Derive interfaces from module identifiers, DG topology and pad descriptions."""
    name = p["D"]
    match = re.fullmatch(r"(UPHY_(?:[RT]X|REFCLK)\d+|PEX_CLK\d+|HDMI_DP2_TX\d|"
                         r"CSI\d_(?:CLK|D\d)|USB\d|DP2_AUX_CH)_([PN])", name)
    if not match:
        return None
    key, side = match.groups()
    desc = p["J"]
    check(("+" in desc if side == "P" else any(c in desc for c in "-–−") and "+" not in desc),
          ("polarity", name))
    opts = []
    lane = None
    if re.match("UPHY_[TR]X", key):
        family = "UPHY"
        way, index = key[5:7], key[7:]
        block, local = lanes[index]
        controller, lane = "UPHY" + str(block), str(local)
        word, direction = ("Receive", "Input") if way == "RX" else ("Transmit", "Output")
        check(f"block {block}, {word} Lane {local}" in desc, name)
        # DG 7-4..6. Translate local lanes into controller-relative lanes.
        if block == 0 and local < 3:
            opts.append(("USB_SUPERSPEED", "P" + lane, lane))
        if block == 2 and local == 4:
            opts.append(("MGBE", "MGBE0", None))
        if block or local not in (1, 2):
            ctrl = ("C0" if local == 0 else "C1" if local == 3 else "C4", "C5", "C7")[block]
            opts.append(("PCIE", ctrl, lane if block else str(max(0, local - 4))))
        labels = {"PCIE": "PEX", "MGBE": "XFI", "USB_SUPERSPEED": "USB3"}
        expected = {labels[f] + ("" if f == "USB_SUPERSPEED" else ctrl[-1]) + "_" + way +
                    (num or "") + side for f, ctrl, num in opts}
        check(expected == {m[c] for c in "GHIJ" if m.get(c)}, ("protocol", name, expected))
    elif "CLK" in key and "CSI" not in key:
        family = "REFERENCE_CLOCK"
        check(p["C"] + " " + name + " " + p["G"] in pages[45], name)
        if "controller #" in desc:
            controller = "PIN controller #" + desc.split("#")[1].split(".")[0]
            direction = "Output"
            ref = "UNUSED" if controller.split("#")[1] in ("6", "8", "10") else "PCIe output"
        else:
            block, lane = re.findall(r"\d+", desc)
            controller = "UPHY" + block
            direction = "Input"
            ref = {("1", "0"): "C5", ("2", "1"): "C7", ("2", "2"): "MGBE", ("1", "1"): "UNUSED"}[block, lane]
        opts.append((family, ref, None))
    elif key.startswith("CSI"):
        family, direction, controller = "CSI_DPHY", "Input", key[:4]
        lane = key[-1] if "_D" in key else None
        check(f"CSI {key[3]}: DPHY " + ("Data " + lane if lane else "Clock") in desc, name)
        check(p["C"] + " " + name in " ".join(pages[i] for i in range(78, 82)), name)
    elif key.startswith("USB"):
        family, direction, controller = "USB_2", "Bidir", key
        check(p["C"] + " " + name in pages[38], name)
        check("Port " + key[-1] in desc and m["G"] == key + "_D" + side, name)
    elif key.startswith("HDMI"):
        family, direction, controller, lane = "DISPLAY_TX", "Output", "DP2", key[-1]
        alt = str(2 - int(lane)) if lane != "3" else None
        check("DisplayPort 2 Lane " + lane in desc and
              ("HDMI Lane " + alt if alt else "HDMI Clk") in desc and name in pages[65], name)
        opts.append(("HDMI", "HDMI", alt))
    else:
        family, direction, controller = "DISPLAY_AUX", "Bidir", "DP2"
        check(("SCL" if side == "P" else "SDA") in desc and name in pages[65], name)
    check(direction == p["K"] or p["C"] == "E26", ("DG direction", name))
    return dict(key="PAIR-" + key, side=side, family=family, controller=controller,
                lane=lane, direction=direction, options=sorted(opts))


def category(name, pair):
    if pair:
        if pair["family"] == "UPHY":
            opts = pair["options"]
            return opts[0][0] if len(opts) == 1 else "MULTIFUNCTION"
        return dict(REFERENCE_CLOCK="REFERENCE_CLOCK", DISPLAY_TX="DISPLAY", DISPLAY_AUX="DISPLAY",
                    USB_2="USB_2", CSI_DPHY="MIPI_CSI")[pair["family"]]
    # Group by module-side names and DG functions, not the PIN sorting column.
    groups = {
        "GROUND": "GND", "POWER_INPUT": "SYS_VIN_", "RTC": "PMIC_", "RESERVED": "RSVD",
        "MODULE_ID": "MID", "PRESENCE": "PRSNT", "RESET": "(SYS|PERIPHERAL|WDT)_RESET",
        "THERMAL": "THERM_|VCOMP_|FAN_TACH", "RECOVERY": "FORCE_", "PWM": "PWM|FAN_PWM",
        "ETHERNET": "RGMII|ENET_|GPIO2[56]", "DEBUG": "UART3_", "PCIE": "PEX_",
        "DISPLAY": "HDMI|DP2_", "I2C": "I2C|DP[01]_AUX", "SDMMC": "SDCARD",
        "I2S": "I2S|GPIO(20|21|04|05)", "JTAG": "JTAG|NV", "REFERENCE_CLOCK": "MCLK01",
        "POWER_CONTROL": "GPIO2[23]|SYSTEM_OC|MODULE_|VDDIN_|CARRIER_|POWER_BTN|SLEEP_REQ",
        "GPIO": "GPIO|MCLK|UFS|DP[01]_HPD"}
    for group, pattern in groups.items():
        if re.match(pattern, name):
            return group
    return re.match("UART|CAN|SPI", name)[0]


def functions(i, p, j, m, reserved):
    slots = []
    for key in ("H", "I"):
        if present(p.get(key)):
            slots.append(("PIN", key + str(i), "PIN_" + key, p[key], None, None, "REFERENCE_ONLY"))
    for key, kind, direction, group in zip(["F", "G", "H", "I", "J", "AS"],
                                           ["GPIO", "SFIO0", "SFIO1", "SFIO2", "SFIO3", "TEMPLATE"],
                                           "KLMNO ", " PQRS "):
        if present(m.get(key)):
            policy = "TEMPLATE_ONLY" if key == "AS" else "REFERENCE_ONLY"
            slots.append(("MUX", key + str(j), kind, m[key], present(m.get(direction)),
                          present(m.get(group)), "QUARANTINED" if reserved else policy))
    return sorted(slots)


def termination(name, k, pair):
    if k == "J62":
        return "GROUND_0R"
    if name == "RSVD":
        return "RESERVED_OPEN"
    if pair and pair["family"] != "DISPLAY_AUX":
        if name.startswith("UPHY_REFCLK") and (pair["direction"] == "Output" or k in ("E26", "E27")):
            return None
        if name.startswith(("UPHY_RX", "UPHY_REFCLK")):
            return "OPEN_OR_10K"
        return "OPEN"
    prefixes = ("I2S", "CAN", "FAN", "RGMII", "ENET", "GPIO", "DP2", "I2C", "DP0_AUX",
                "DP1_AUX", "MID", "PEX_C", "PEX_WAKE", "PWM", "SDCARD", "SPI", "SYSTEM_OC",
                "WDT_", "VCOMP", "MODULE_SLEEP", "FORCE_", "SLEEP_REQ", "MODULE_SHDN",
                "THERM_ALERT", "POWER_BTN", "NV", "JTAG", "UART", "UFS")
    if name.startswith(prefixes) and not name.startswith("PEX_CLK"):
        return "MPIO_OPTION"


def ratings(k, p, name, limits):
    spec = present(p["L"])
    if name == "RSVD" or spec == "GND":
        return None, None
    if name in limits:
        return (name, *limits[name]), None
    if k == "L62":
        return ("Pull-up", None, "3.3", None), None
    if spec is None:
        return None, None
    if spec.lower().startswith(("open", "cmos")):
        values = re.findall(r"(\d+\.\d+)V", spec.partition("(")[0])
        nominal = values[0] if len(values) == 1 else None
        return ("/".join(values), None, nominal, None), "CMOS" if "CMOS" in spec else "OPEN_DRAIN"
    return None, spec


def build(data):
    pins, mux, matrix, outside, lanes, limits, pages, stats = data
    model, pairs = {}, defaultdict(dict)
    for k, (i, p) in pins.items():
        j, m = mux.get(k, (None, {}))
        address, label = matrix[k]
        name = label.split("/")[0] if label.startswith("PRSNT") else label
        if name.startswith(("JAO:", "RSVD ")):
            name = "RSVD"
        reserved = name == "RSVD"
        pair = member(p, m, lanes, pages)
        if pair:
            check(pair["side"] not in pairs[pair["key"]], k)
            pairs[pair["key"]][pair["side"]] = k
        cat = category(name, pair)
        volts, standard = ratings(k, p, name, limits)
        boot = present(p["N"]) if not reserved else None
        direction = present(p["K"]) if not reserved else None
        if pair:
            direction = pair["direction"]
        slots = functions(i, p, j, m, reserved)
        src = {"PIN": ("PIN", PIN, f"C{i}", i), "MATRIX": ("PIN", GRID, address, int(address[1:])),
               "LEGEND": ("PIN", LEGEND, "D31", 31) if reserved else ("PIN", LEGEND, "C33", 33)}
        if pair:
            page = {"UPHY": 37, "CSI_DPHY": 78, "DISPLAY_TX": 65, "DISPLAY_AUX": 65,
                    "USB_2": 38, "REFERENCE_CLOCK": 45}[pair["family"]]
            src["PAIR"] = ("DG", page)
        if name in limits:
            src["RAIL"] = ("DS", 17)
        if name in limits or p["H"] == "SYSTEM" or cat in ("PRESENCE", "MODULE_ID") or k == "L53":
            src["CONTROL"] = ("DG", 16)
        if k == "J62":
            src["STRAP"] = ("DG", 112)
        if reserved and (k == "H48" or m.get("B") == p["E"]):
            src["RESERVED"] = ("DG", 7)
        if k in ("H6", "L6", "L4", "L5", "L48", "L49"):
            page = 61 if k == "H6" else 86 if k == "L6" else 102
            check(k + " " + name in pages[page], k)
            src["ROLE"] = ("DG", page)
        if termination(name, k, pair) in ("OPEN", "OPEN_OR_10K", "MPIO_OPTION"):
            src["UNUSED"] = ("DG", 116)
        if m:
            src["MUX"] = ("MUX", MUX, f"A{j}", j)
        raw = {(role, col + str(n)): val for role, n, row in [("PIN", i, p), ("MUX", j, m)]
               for col, val in row.items() if val}
        model[k] = dict(position=("ORIN-PIN-" + k, k, k[0], int(k[1:])),
                        matrix=(address, int(address[1:]), ord(address[0]) - 64, k[1:], k[0], label),
                        name=name, original=p["D"], legacy=present(p.get("E")), category=cat,
                        variant=("RESERVED" if reserved else "MODULE_REFERENCE",
                                 "SV_INPUT" if "JAOi:" in label else None),
                        direction=direction, voltage=volts, standard=standard, boot=boot,
                        pull={"pd": "PULL_DOWN", "pu": "PULL_UP"}.get(boot),
                        pad=present(p.get("M")) if not reserved else None,
                        strap=present(m.get("X")) if not reserved else None,
                        mux_por=present(m.get("AE")) if not reserved else None,
                        functions=slots, pair=pair, reserved="RESERVED" if reserved else "NOT_RESERVED",
                        unused=termination(name, k, pair), sources=src, literals=sorted(raw.items()),
                        ball=present(m.get("BK")), soc=present(p.get("G")),
                        gpio=present(m.get("F")) if not reserved else None,
                        outside=k in outside, direction_reference="MODULE",
                        unallocated=(None, None), alias=("EXACT" if m["B"] == p["D"] else
                                                        "LEGACY_ONLY") if m else "ABSENT")
    for key, members in pairs.items():
        pos, neg = (model[members[sign]] for sign in "PN")
        check(all(pos[f] == neg[f] for f in ("direction", "standard", "voltage", "category")), key)
        check(pos["pair"] == neg["pair"] | {"side": "P"}, key)
    ids = [x["gpio"] for x in model.values() if x["gpio"]]
    check(len(ids) == len(set(ids)), "non-unique GPIO")
    stats["references"] = sum(len(x["sources"]) for x in model.values())
    stats["functions"] = sum(len(x["functions"]) for x in model.values())
    return model, pairs, stats


def connect(path):
    con = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    check(con.execute("PRAGMA integrity_check").fetchall()[0][0] == "ok", "integrity")
    check(not con.execute("PRAGMA foreign_key_check").fetchall(), "foreign keys")
    return con


def baseline(db, stats, private):
    for r in db.execute("select * from documents"):
        check(stats["hashes"][r["source_id"]] == r["sha256"], "DB source")
    by_contact = {}
    for name in ("contact_sources", "source_cells", "contact_functions", "contact_discrepancies"):
        by_contact[name] = defaultdict(list)
        for r in db.execute("SELECT * FROM " + name):
            by_contact[name][r[0]].append(tuple(r)[1:])
    matrix = {r[0]: tuple(r)[1:7] for r in db.execute("select * from connector_matrix")}
    candidates = {r[0]: tuple(r)[1:4] for r in db.execute("select * from kicad_pin_type_candidates")}
    pairs = {r[0]: dict(r) for r in db.execute("select * from differential_pairs")}
    options = defaultdict(list)
    for r in db.execute("select * from pair_options"):
        options[r[0]].append(tuple(r)[1:4])
    records = {}
    for r in db.execute("select * from contacts"):
        cid, k = r["contact_id"], r["connector_position"]
        check(k not in records, ("duplicate", k))
        ref = {}
        for role, doc, tab, addr, row, loc in by_contact["contact_sources"][cid]:
            if tab:
                ref[role] = (doc, tab, addr, row)
            else:
                check(doc in ("DG", "DS") and re.match(r"pp?\d", loc), (cid, loc))
                ref[role] = (doc, int(re.search(r"\d+", loc)[0]))
        pair = None
        if key := r["differential_pair_id"]:
            d = pairs[key]
            pair = dict(key=key, side=r["differential_polarity"], family=d["interface_family"],
                        controller=d["controller"], lane=d["lane_index"], direction=d["signal_direction"],
                        options=sorted(options[key]))
            check(d["direction_reference"] == "MODULE" and d["polarity"] == "P/N", key)
        domain = r["voltage_domain"]
        if domain and "V" in domain and not domain.startswith("SYS"):
            domain = "/".join(re.findall(r"(\d+\.\d+)V", domain))
        voltage = (domain, r["minimum_voltage"], r["nominal_voltage"], r["maximum_voltage"]) if domain else None
        unused = r["unused_pin_instruction"]
        if unused:
            unused = next((v for phrase, v in (("zero-ohm", "GROUND_0R"), ("D31", "RESERVED_OPEN"),
                                               ("10 kΩ", "OPEN_OR_10K"), ("21-1", "MPIO_OPTION"),
                                               ("leave open", "OPEN")) if phrase in unused), "UNKNOWN")
        typ, perspective, cite = candidates[cid]
        check(perspective == "MODULE" and cite == "PIN K{0}:L{0}".format(r["source_row"]), cid)
        records[k] = dict(position=tuple(r)[:4], matrix=matrix[cid], name=r["module_signal_name"],
                          original=r["original_signal_name"], legacy=r["legacy_signal_name"],
                          category=r["signal_category"], variant=(r["commercial_applicability"],
                                                                 r["industrial_applicability"]),
                          direction=r["electrical_direction"], voltage=voltage, standard=r["logic_standard"],
                          boot=r["boot_state"], pull=r["default_pull"], pad=r["pad_code"], strap=r["strap"],
                          mux_por=r["mux_por"], functions=sorted(by_contact["contact_functions"][cid]),
                          pair=pair, reserved=r["reserved_status"], unused=unused, sources=ref,
                          literals=sorted(((role, cell), val) for role, cell, val in by_contact["source_cells"][cid]),
                          ball=r["soc_package_ball"], soc=r["soc_signal_name"], gpio=r["gpio_identifier"],
                          outside=any(d[0] == "TEMPLATE_OUTSIDE_CHOICES" for d in by_contact["contact_discrepancies"][cid]),
                          direction_reference=r["direction_reference"],
                          unallocated=(r["customer_selected_function"], r["carrier_net"]),
                          alias=r["mux_match"], candidate=typ)
    check(len(records) == db.execute("select count(*) from contact_registry").fetchone()[0], "view loss")
    write_json(private / "baseline.json", records)
    return records, pairs


def type_review(k, x):
    """Assess module semantics, independently of what the candidate column contains."""
    name, cat = x["name"], x["category"]
    if k == "J62":
        return CHANGE, "passive", "Mandatory strap with separate 0-ohm path check"
    if cat == "RESERVED":
        return CHANGE, "no_connect", "Visible commercial exclusion with independent no-net check"
    if cat == "PRESENCE":
        return CHANGE, "passive", "Internal continuity link, check both ends for shorts"
    if cat == "MODULE_ID":
        return REVIEW, None, "Distinguish internal ground from floating ID and verify sensing"
    if k == "D37":
        return REVIEW, "power_in", "Optional input, operating-limit hold"
    if cat in ("GROUND", "POWER_INPUT"):
        return ACCEPT, "power_in", "Supply sink or return, verify every connection"
    if k in ("E26", "E27", "A61", "J60", "L52", "L55"):
        return BLOCK, None, "Critical direction, topology or drive hold"
    if x["pair"]:
        if any(ctrl == "UNUSED" for _, ctrl, _ in x["pair"]["options"]):
            return REVIEW, None, "Unused clock, preserve exclusion"
        if x["pair"]["family"] == "DISPLAY_AUX":
            return REVIEW, "bidirectional", "AUX versus DDC pad mode"
    elif x["strap"] or k in ("L62", "L61", "L60", "L54", "L58"):
        return REVIEW, None, "Check strap, buffer or sequence constraints"
    elif x["gpio"] or x["direction"] == "Bidir":
        return REVIEW, None, "Check module buffers and selected function before ERC"
    if x["direction"] == "Output" and x["standard"] == "OPEN_DRAIN":
        return ACCEPT, "open_collector", "Sink-only output, verify pull network"
    candidate = {"Input": "input", "Output": "output", "Bidir": "bidirectional"}[x["direction"]]
    return ACCEPT, candidate, "Documented module direction only"


def compare(expected, actual):
    """Full keyed equality before allowing narrow evidence holds. Missing IDs always fail."""
    errors = []
    coverage = defaultdict(Counter)
    types = Counter()
    rows = []
    for k in sorted(actual.keys() ^ expected.keys()):
        errors.append((k, "inventory"))
    for k in sorted(expected.keys() & actual.keys()):
        x, a = expected[k], actual[k]
        for field, value in x.items():
            got = a.get(field)
            verdict = EXACT if value == got else ERROR
            if value == got:
                if value is None or value == []:
                    verdict = NA
                    if field in ("boot", "pull", "voltage", "standard", "unused") and x["category"] not in (
                            "RESERVED", "GROUND", "PRESENCE", "MODULE_ID"):
                        verdict = UNKNOWN
                elif field in ("category", "standard", "pull", "unused", "voltage", "variant", "pair"):
                    verdict = SAME
                if (field == "matrix" and value[-1] != x["original"] or
                        field in ("name", "variant") and k == "L53" or
                        field == "unused" and k == "J62" or field == "alias" and value == "LEGACY_ONLY"):
                    verdict = NOTE
                if field == "functions" and (x["outside"] or x["alias"] == "LEGACY_ONLY"):
                    verdict = NOTE
                if field == "direction" and k in ("E27", "L55"):
                    verdict = CONFLICT if k == "E27" else NOTE
                if field == "standard" and (x["category"] in ("SPI", "DEBUG") or k in ("K50", "K62")):
                    verdict = NOTE
                if field == "pull" and k in ("L52", "L11", "A8"):
                    verdict = NOTE
            elif got is None and field == "direction" and k in ("J60", "A61", "E26"):
                verdict = CONFLICT
            elif field == "voltage" and k == "D37" and got == ("PMIC_BBATT", None, None, None):
                verdict = CONFLICT
            elif field == "standard" and k in ("L52", "A61") and got is None:
                verdict = UNKNOWN
            elif field == "pair" and k in ("E26", "E27") and got == value | {"direction": None}:
                verdict = CONFLICT
            if verdict == ERROR:
                errors.append((k, field))
            coverage[field][verdict] += 1
            rows.append(dict(position=k, field=field, result=verdict))
        status, proposal, reason = type_review(k, x)
        if status == ACCEPT and proposal != a["candidate"]:
            status, reason = CHANGE, "Wrong module role"
            errors.append((k, "candidate"))
        types[a["candidate"], status, proposal, reason] += 1
        verdict = {BLOCK: CONFLICT, REVIEW: UNKNOWN, ACCEPT: SAME, CHANGE: NOTE}[status]
        if k in ("L52", "L55") and status == BLOCK:
            verdict = UNKNOWN
        coverage["candidate"][verdict] += 1
        rows.append(dict(position=k, field="candidate", result=verdict, status=status,
                         proposal=proposal, reason=reason))
    return errors, coverage, types, rows


def relevance(k, x, req, scope):
    """Review existing links against roles, not a regeneration of the link table."""
    key = req["requirement_id"][4:]
    group, number = key.split("-")
    n = int(number)
    title, name = req["title"], x["name"]
    pair = x["pair"] or {}
    family = pair.get("family")
    controls = {"SYS_RESET_N", "PERIPHERAL_RESET_N", "FORCE_RECOVERY_N", "POWER_BTN_N",
                "MODULE_POWER_ON", "VDDIN_PWR_BAD_N", "CARRIER_POWER_ON"}
    if scope == "INVENTORY":
        check(title in ("Mating orientation", "Contact inventory"), key)
        return "INVENTORY_ONLY"
    if key == "ETH-0202" and family != "UPHY":
        return "MANAGEMENT_NOT_LINE_RATE"
    if group == "GPIO" and n < 30:
        if k == "L55":
            return "EXCLUDE_GENERIC_DC"
        output = title.startswith(("VOL", "VOH"))
        if (x["direction"] == "Input" and output) or (x["direction"] == "Output" and not output):
            return "DIRECTION_FILTER"
        return "PAD_MODE_FILTER"
    if group == "CON":
        ok = title.startswith(k + " ") and name in title
    elif group == "SEQ":
        ok = name in controls or name in ("SYS_VIN_HV", "SYS_VIN_MV")
        if n in (31, 32, 33, 38, 39, 40, 41):
            ok = title.startswith(name)
    elif group == "PWR":
        ok = (title.startswith(name) if n < 200 else
              name == {"Main supply HV": "SYS_VIN_HV", "Main supply MV": "SYS_VIN_MV",
                       "RTC direction": "PMIC_BBATT", "Backup source": "PMIC_BBATT"}.get(title)
              or n == 205 and name.startswith("SYS_VIN_"))
    elif group == "MOD":
        ok = {37: name.startswith("SYS_VIN_"), 201: k == "L53", 202: k == "J62",
              203: bool(x["strap"]), 206: name == "FORCE_RECOVERY_N"}[n]
    elif group == "SPI":
        token = "MISO" if "MISO" in title else "MOSI" if "MOSI" in title else "CS" if "tCS" in title else "CLK"
        ok = name.startswith("SPI") and "_" + token in name
    elif group == "GPIO":
        ok = {43: name == "GPIO02", 201: k == "L6", 202: x["pad"] == "CZ",
              203: x["unused"] == "MPIO_OPTION"}[n]
    elif group == "I2C":
        ok = (name.startswith("DP2_AUX") if n == 201 else
              name.startswith(("DP2_AUX", "DP1_AUX", "DP0_AUX", "I2C")) if n == 23 else
              name.startswith(title.split()[0]))
    elif group in ("ETH", "PCIE", "SYS", "TEST", "USB"):
        options = [c for _, c, _ in pair.get("options", [])]
        ok = {"ETH-0042": name == "RGMII_RD2", "ETH-0201": pair.get("controller") == "UPHY2",
              "ETH-0202": "MGBE0" in options, "ETH-0203": name.startswith(("RGMII", "ENET")),
              "PCIE-0201": bool({"C5", "C7"}.intersection(options)), "PCIE-0202": "C0" in options,
              "SYS-0205": family == "UPHY", "TEST-0201": "USB_SUPERSPEED" in
              [f for f, _, _ in pair.get("options", [])] and x["direction"] == "Output",
              "TEST-0202": name == "NVJTAG_SEL", "TEST-0203": name == "JTAG_TRST_N",
              "USB-0201": name.startswith("USB0_"), "USB-0202": "P1" in options}.get(key, family == "USB_2")
    else:
        ok = {"CAN": title.startswith(name), "CAM": family == "CSI_DPHY",
              "UART": title.startswith(name) or (n == 201 and x["strap"]) or (n == 202 and "DEBUG" in name),
              "THM": name == ("FAN_PWM" if n == 201 else "FAN_TACH"),
              "DSP": x["category"] == "DISPLAY", "AUD": k == ("L15" if n == 201 else "G7"),
              "CLK": name.startswith("PEX_CLK"), "PCB": family == "USB_2"}[group]
    if not ok:
        return "UNSUPPORTED_ASSOCIATION"
    if scope == "SIGNAL" and req["requirement_type"] == "CONDITIONAL":
        return "RETAIN_PARENT_CONDITION"
    return "ROLE_RELEVANT" if scope == "SIGNAL" else "CONDITIONAL_ONLY"


def links(db, model, inputs, private):
    req = {r["requirement_id"]: r for r in read(REQ / "requirements.csv")}
    catalog = {r["source_id"]: r for r in read(ROOT / "documentation/nvidia/A05_SOURCE_CATALOG.csv")}
    refs = defaultdict(list)
    for r in read(REQ / "requirement_sources.csv"):
        refs[r["requirement_id"]].append(r)
    a06p = connect(REQ / "orion_requirements.sqlite")
    parents = {r["requirement_id"]: dict(r) for r in a06p.execute("SELECT * FROM requirements")}
    a06p.close()
    pdf = {}
    for tag in ("TB", "AN", "DS", "DG"):
        f = inputs / (tag + ".pdf")
        check(hashlib.sha256(f.read_bytes()).hexdigest() == catalog[tag]["sha256"], tag)
        pdf[tag] = fitz.open(f)
    seen, unique, targeted, citations = set(), set(), set(), set()
    checks = []
    for cid, rid, scope in db.execute("SELECT * FROM contact_requirements ORDER BY 1,2"):
        k = cid.removeprefix("ORIN-PIN-")
        r = req[rid]
        check((k, rid) not in seen and refs[rid], ("duplicate or orphan", k, rid))
        check(r["applicable_variant"] == "JAO commercial 64GB", rid)
        for col in ("title", "requirement_statement", "applicability_condition", "engineering_status"):
            check((parents[rid][col] or "") == r[col], (rid, col))
        for ref in refs[rid]:
            tag = ref["source_id"]
            check(catalog[tag]["revision"] == ref["revision"], rid)
            citations.add(tuple(ref.values()))
            if tag in pdf:
                for page in ref["printed_page"].split("–"):
                    idx = int(page) + (13 if tag == "DG" else -1)
                    check(0 <= idx < len(pdf[tag]), (tag, idx))
            elif match := re.search(r"row (\d+)$", ref["section"]):
                if tag == "PIN" and rid == "REQ-SEQ-0201" and k != "L55":
                    # The rail is a release prerequisite. The cited PIN row describes the control.
                    pos = "L55"
                else:
                    pos = k
                check(model[pos]["sources"][tag][3] == int(match[1]), (k, rid, ref))
            else:
                check("matrix" in ref["section"], rid)
        verdict = relevance(k, model[k], r, scope)
        checks.append(dict(position=k, requirement=rid, scope=scope, review=verdict,
                           condition=r["applicability_condition"], status=r["engineering_status"]))
        if scope != "INVENTORY":
            targeted.add(k)
        unique.add(rid)
        seen.add((k, rid))
    table(private / "links.csv", checks)
    check(all((k, r) in seen for k in model for r in ("REQ-CON-0201", "REQ-CON-0202")), "inventory")
    safety = {("J62", "REQ-MOD-0202"), ("L53", "REQ-MOD-0201"), ("D37", "REQ-PWR-0204"),
              ("L55", "REQ-SEQ-0202"), ("L62", "REQ-SEQ-0207"), ("L54", "REQ-SEQ-0203")}
    return dict(total=len(seen), requirements=len(unique), targeted=len(targeted),
                evidence_rows=len(citations), variant_mismatch=0, duplicate_edges=0,
                missing_sentinels=len(safety - seen), scope=Counter(r["scope"] for r in checks),
                review=Counter(r["review"] for r in checks))


GATES = [
    ("PASS", "Logical inventory only"),
    ("PASS", "Commercial mapping with four annotations retained"),
    ("PASS_WITH_RESTRICTIONS", "JAO only, L53 open, no ordering or FAB approval"),
    ("PASS_WITH_RESTRICTIONS", "Membership only, E26/E27 held, no mode or polarity changes"),
    ("FAIL", "Resolve blocked pins, type changes and mode reviews before release"),
    ("PASS_WITH_RESTRICTIONS", "Roster only, enforce J62 and isolate optional D37"),
    ("PASS_WITH_RESTRICTIONS", "Organization and review plan only, visible holds"),
    ("FAIL", "No native generation until type and exclusion controls are reviewed"),
    ("INSUFFICIENT_EVIDENCE", "Require mating drawing and carrier reference alignment"),
    ("FAIL", "Resolve interface, sequencing, variant and link holds before wiring"),
]


def audit(inputs, private, output):
    check(not private.resolve().is_relative_to(ROOT), "private directory must be outside repository")
    private.mkdir(parents=True, exist_ok=True, mode=0o700)
    model, pairs, stats = build(evidence(inputs, private))
    write_json(private / "independent.json", model)
    write_json(private / "pairs.json", pairs)
    db = connect(DATABASE)
    actual, old_pairs = baseline(db, stats, private)
    errors, coverage, types, rows = compare(model, actual)
    write_json(private / "fields.json", rows)
    check(not errors, ("comparison failed", errors[:6]))
    check(old_pairs.keys() == pairs.keys(), "pair inventory")
    families = defaultdict(Counter)
    for key, members in pairs.items():
        row = old_pairs[key]
        contacts = [model[members[side]] for side in "PN"]
        check([x["position"][0] for x in contacts] == [row["positive_contact"], row["negative_contact"]], key)
        lines = ",".join(str(x["sources"]["PIN"][3]) for x in contacts)
        check(row["source_reference"].endswith(" " + lines), key)
        fam = contacts[0]["pair"]["family"]
        families[fam]["verified_membership"] += 1
        families[fam]["direction_hold" if row["signal_direction"] is None else "compatible"] += 1
        check(len({actual[members[side]]["candidate"] for side in "PN"}) == 1, key)
    trace = links(db, model, inputs, private)
    db.close()
    totals = Counter()
    for (_, status, _, _), count in types.items():
        totals[status] += count
    check(all(sum(c.values()) == len(model) for c in coverage.values()), "coverage")
    check(not trace["review"]["UNSUPPORTED_ASSOCIATION"] and not trace["missing_sentinels"], "links")
    output.mkdir(parents=True, exist_ok=True)
    table(output / "A06V_contact_coverage.csv", [
        dict(field=f, total=sum(c.values()), **{key: c[key] for key in FIELDS})
        for f, c in sorted(coverage.items())])
    table(output / "A06V_pin_type_review.csv", [
        dict(candidate=c, disposition=d, proposed=p, count=n, rationale=r)
        for (c, d, p, r), n in sorted(types.items(), key=str)])
    table(output / "A06V_differential_review.csv", [
        dict(family=f, pairs=c["verified_membership"], compatible=c["compatible"],
             direction_hold=c["direction_hold"], position_errors=0, polarity_errors=0, assigned=0)
        for f, c in sorted(families.items())])
    power = []
    for name, treatment in (("SYS_VIN_HV", "MAIN_INPUT"), ("SYS_VIN_MV", "MAIN_INPUT"),
                            ("PMIC_BBATT", "OPTIONAL_INPUT_LIMIT_HOLD"), ("GND", "RETURN"),
                            ("J62", "MUST_GROUND_VIA_0R"), ("L53", "COMMERCIAL_LEAVE_OPEN"),
                            ("PRSNT", "PRESENCE_LOOP"), ("MID", "ID_ONLY")):
        keys = [k for k, x in model.items() if k == name or x["name"].startswith(name)]
        power.append(dict(group=name, independent=len(keys), baseline_matches=sum(
            actual[k]["name"] == model[k]["name"] for k in keys),
            power_in=sum(actual[k]["candidate"] == "power_in" for k in keys), treatment=treatment))
    table(output / "A06V_power_review.csv", power)
    findings = read(ROOT / "validation/A06V_findings.csv")
    check([r["finding_id"] for r in findings] == [f"A06V-{i:03}" for i in range(1, len(findings)+1)]
          and all(all(r.values()) for r in findings), "finding register")
    report = dict(baseline=BASE, contacts=len(model), position_errors=0, name_errors=0,
                  source_checks=stats, fields=len(coverage), comparisons=len(rows), pairs=len(pairs),
                  literal_cells=sum(len(x["literals"]) for x in model.values()),
                  type_decisions=totals, traceability=trace, findings=Counter(r["severity"] for r in findings),
                  gates={str(i): dict(result=g, boundary=b) for i, (g, b) in enumerate(GATES, 1)},
                  physical_testing=False, electrical_approval=False)
    write_json(output / "A06V_review_summary.json", report)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--files", type=Path, required=True)
    parser.add_argument("--private", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=ROOT / "validation")
    args = parser.parse_args()
    audit(args.files, args.private, args.output)
