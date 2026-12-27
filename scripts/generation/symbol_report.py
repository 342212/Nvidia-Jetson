"""Vector planning sheets, aggregate publication and controlled offline detail."""
import json
from collections import Counter
from pathlib import Path

import fitz
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A3, landscape
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

W, H = landscape(A3)
INK, TEAL, DIM = "#17364C", "#096A68", "#46657A"
AMBER, RED, PALE, WHITE = "#9D4C0B", "#B32932", "#EDF4F6", "#FFFFFF"
TITLE = "ORION_Symbol_Architecture"


class Book:
    def __init__(self, path):
        self.c = Canvas(str(path), pagesize=(W, H), invariant=1, pageCompression=1)
        self.c.setTitle("ORION-X64 | Preliminary symbol architecture")
        self.c.setAuthor("ORION-X64 engineering")
        self.page = 0
        self.boxes = []

    def rect(self, x, y, w, h, color, stroke=None):
        self.c.setFillColor(HexColor(color))
        if stroke:
            self.c.setStrokeColor(HexColor(stroke))
        self.c.rect(x, H-y-h, w, h, fill=1, stroke=bool(stroke))

    def line(self, x, y, a, b, color=INK, weight=.9):
        self.c.setStrokeColor(HexColor(color))
        self.c.setLineWidth(weight)
        self.c.line(x, H-y, a, H-b)

    def text(self, x, y, t, size=13, color=INK, bold=False, align="left", mono=False, limit=1100):
        t = str(t)
        font = ("Courier" if mono else "Helvetica") + ("-Bold" if bold else "")
        width = stringWidth(t, font, size)
        if width > limit:
            raise ValueError(("text overrun", t, width, limit))
        left = x - {"left": 0, "right": width, "center": width/2}[align]
        self.c.setFont(font, size)
        self.c.setFillColor(HexColor(color))
        self.c.drawString(left, H-y, t)
        return left, y-size, left+width, y+size*.21

    def begin(self, title, label):
        if self.page:
            self.c.showPage()
        self.page += 1
        self.rect(0, 0, W, 46, INK)
        self.text(42, 29, "ORION-X64     /     REV-A       +       MODULE ENGINEERING", 12, WHITE, True)
        self.text(W-42, 29, label.upper(), 12, WHITE, True, "right")
        self.text(42, 94, title, 28, INK, True)
        self.line(42, 113, W-42, 113, TEAL, 2)
        self.line(42, H-48, W-42, H-48, "#B4C9D1")
        self.text(42, H-24, "PRELIMINARY SYMBOL ARCHITECTURE    /    NOT A NATIVE KICAD SYMBOL    /    ELECTRICAL APPROVAL PENDING", 11, DIM, True)
        self.text(W-42, H-24, f"C02-A    /    {self.page:02}", 12, TEAL, True, "right")

    def listrow(self, y, values, columns, h=34, odd=False, heading=False):
        self.rect(42, y, W-84, h, INK if heading else PALE if odd else WHITE)
        for j, (x, v) in enumerate(zip(columns, values)):
            self.text(x, y+h/2+4, v, 12 if heading else 13, WHITE if heading else TEAL if not j else INK,
                      heading or not j, limit=(columns+[W-42])[j+1]-x-5)

    def title(self, y, words):
        self.text(44, y, words, 17, TEAL, True)


def overview(b, a):
    u, pages, check = a["unit_registry"], a["unit_sheet_mapping"], a["audit"]
    b.begin("One module, thirty reviewable units", "Architecture decision   /   Gate 7")
    for i, (n, label) in enumerate([(check["owned"], "UNIQUE CONTACTS"), (check["pairs"], "PHYSICAL PAIRS"),
                                    (check["isolated"], "ISOLATED CONTACTS"), (len(set(s["page"] for s in pages)), "EXISTING SHEETS")]):
        x = 42+i*280
        b.rect(x, 138, 265, 100, PALE)
        b.text(x+18, 186, n, 33, TEAL, True)
        b.text(x+18, 217, label, 12, DIM, True)
    b.title(284, "C   /   Hybrid ownership")
    b.text(44, 312, "Keep each physical UPHY block together. Group controls by function and separate visible power, return and exclusion units.", 15)
    b.text(44, 339, "One proposed U1 reference with locked units A through AD. No selected protocols, hidden contacts, electrical nets or footprint.", 15)
    cols = [55, 279, 377, 491, 643, 825, 982]
    b.listrow(385, ["Candidate", "Units", "Peak pins", "Max height", "Off-page proxy", "Block splits", "Mixed exclusions"], cols, heading=True)
    for i, (key, label) in enumerate(zip("ABC", ["A   Functional", "B   Connector regions", "C   Hybrid"])):
        d = a["comparison"][key]
        b.listrow(420+i*40, [label, d["units"], d["max_contacts"], f'{d["max_height"]:.2f} mm',
                             d["minority_contacts"], d["split_block_excess"], d["mixed_exclusions"]], cols, 40, not i%2)
    b.title(595, "Decision basis")
    for i, line in enumerate([
            "Off-page proxy counts contacts outside each unit's most common proposed subsystem. It is sensitive to the sheet policy.",
            "Splits count extra owners per physical UPHY block. Mixed exclusions count regions combining reserved and other roles.",
            "All three preserve pair membership. C trades a higher unit count for lower density and explicit physical ownership.",
            "Gate 8 remains closed. Review approval applies only to the organization and drawing plan."]):
        b.text(44, 632+i*31, line, 14, INK)
    for j in range(2):
        b.begin("Unit register   /   " + ("Supply, controls and lanes" if not j else "Interfaces and peripherals"),
                "Sheet placement   /   " + str(j+1) + " of 2")
        cols = [54, 125, 317, 396, 470, 540, 658, 824, 919]
        b.listrow(141, ["Unit", "Function", "Pins", "Pairs", "Held", "Left / right", "Body mm", "Page", "Proposed sheet"], cols, heading=True)
        for i, r in enumerate(u[j*15:j*15+15]):
            m = pages[r["unit_index"]-1]
            b.listrow(175+36*i, [r["display_identifier"], r["functional_name"], r["physical_contact_count"],
                                 r["differential_pair_count"], r["restricted_contact_count"],
                                 f'{r["left_pin_count"]} / {r["right_pin_count"]}',
                                 f'{r["proposed_width_mm"]:.2f} x {r["proposed_height_mm"]:.2f}', m["page"],
                                 Path(m["target_sheet"]).stem.replace("_", " ")], cols, 36, not i%2)
        b.text(44, 755, "Each body has its own schematic envelope. Held includes template quarantine even where the preliminary pin type was accepted.", 13, DIM)
    b.begin("Power, returns and differential resources", "Contact conservation")
    b.title(156, "Main roster   /   individually visible terminals")
    for i, (label, count, note) in enumerate([
        ("Main HV", 39, "U1A"), ("Main MV", 10, "U1A"), ("Backup", 1, "U1G"),
        ("GND", 245, "U1B-F"), ("Strap", 1, "U1J")]):
        x = 44+i*221
        b.rect(x, 182, 207, 95, PALE)
        b.text(x+14, 216, label, 15, DIM, True)
        b.text(x+14, 257, count, 25, TEAL, True)
        b.text(x+187, 255, note, 13, INK, True, "right")
    b.text(44, 310, "Five 49-contact ground banks. J62 is a mandatory zero-ohm ground exception outside the return count. L53 stays open.", 14)
    b.title(360, "Physical pairs   /   positive above negative")
    for i, (label, units, n) in enumerate([("UPHY", "U1L / M / N", 48), ("Reference clocks", "U1O", 12),
        ("CSI D-PHY", "U1Q / R", 24), ("Display TX", "U1S", 4), ("Display AUX", "U1S", 1), ("USB 2.0", "U1T", 4)]):
        y = 395+i*46
        b.text(44, y+12, label, 14, INK, True)
        b.text(228, y+12, units, 13, DIM)
        b.rect(390, y, 650, 14, PALE)
        b.rect(390, y, 650*n/48, 14, TEAL)
        b.text(1084, y+12, n, 14, TEAL, True)
    b.text(44, 710, "93 pairs, 186 distinct contacts. E26 and E27 remain held together. Alternative roles are annotations only.", 14)
    b.text(44, 745, "The five display pairs comprise four transmit paths and one AUX resource. CSI trios do not add contacts.", 14)
    for j in range(2):
        b.begin("Restriction schedule   /   "+str(j+1)+" of 2", "A06-V   /   inherited findings")
        for i, f in enumerate(a["findings"][j*11:j*11+11]):
            y = 135+i*58
            if not i%2:
                b.rect(42, y, W-84, 56, PALE)
            b.text(55, y+24, f["finding_id"], 14, INK, True)
            b.text(163, y+24, f["severity"], 13, RED if f["severity"] == "P0" else AMBER, True)
            b.text(212, y+24, f["affected_field"]+"   /   "+f["contact_id"], 13, INK, True, limit=910)
            b.text(212, y+44, f["recommended_correction"], 12, DIM, limit=910)
    b.begin("Validation boundary", "C02-A   /   verification")
    b.title(156, "Imported A06-V decisions")
    for i, (k, n) in enumerate(a["dispositions"].items()):
        b.listrow(184+i*39, [k.replace("_", " "), n], [58, 1010], 39, not i%2)
    b.title(389, "Independent structural checks")
    for i, line in enumerate([
            "699 of 699 owned once. Zero missing, unexpected, duplicated, hidden or stacked contacts.",
            "All 93 pairs are adjacent within one unit. Each original candidate remains separate from its review disposition.",
            "224 non-accepted dispositions plus 55 separate template quarantines give 279 visibly isolated positions.",
            "Validated the proposed schematic envelopes against A06-P identities and the existing A3 and A4 pages.",
            "This report uses a planning font. Native KiCad font, annotation and electrical verification remain outstanding.",
            "The controlled local edition adds all 30 unit drawings. Only aggregate material is published.",
            "No wiring, PCB geometry, procurement or manufacturing is authorized."]):
        b.text(44, 431+i*42, line, 14)
    b.text(44, 750, "REVIEW BASELINE    "+a["baseline"], 12, DIM, mono=True)


def unit_page(b, plan, u):
    uid = u["unit_id"]
    rows = [r for r in plan["contact_ownership"] if r["unit_id"] == uid]
    pairs = [r for r in plan["unit_pair_mapping"] if r["unit_id"] == uid]
    sheet = plan["unit_sheet_mapping"][u["unit_index"]-1]
    b.begin(u["display_identifier"]+"   /   "+u["functional_name"], "Controlled local plan    /    "+uid)
    w, h = u["proposed_width_mm"], u["proposed_height_mm"]
    scale = min(621/h, 694/(w+16), 11)
    left, top = 403-w*scale/2, 453-h*scale/2
    b.rect(42, 132, 719, 642, "#F5F9FB")
    for i in range(-20, 21):
        x = 403+i*scale*2.54
        if 43 < x < 759:
            b.line(x, 132, x, 774, "#DCE7EB", .4)
    for i in range(-20, 21):
        y = 453+i*scale*2.54
        if 133 < y < 773:
            b.line(42, y, 761, y, "#DCE7EB", .4)
    b.rect(left, top, w*scale, h*scale, WHITE, INK)
    b.rect(left, top, w*scale, 8*scale, INK)
    b.text(left+2*scale, top+3.6*scale, u["display_identifier"]+"  /  "+uid, 2*scale, WHITE, True)
    b.text(left+2*scale, top+6.5*scale, f'{len(rows)} PINS   {len(pairs)} PAIRS', 1.4*scale, WHITE, True)
    last, boxes = {}, []
    for r in rows:
        sign = 1 if r["candidate_pin_side"] == "left" else -1
        x = left if sign == 1 else left+w*scale
        y, end = top+r["y_mm"]*scale, left+r["x_mm"]*scale
        color = RED if r["review_disposition"] == "BLOCKED" else AMBER if r["restriction"] else TEAL
        if sign in last and y-last[sign] > 4*scale:
            b.line(x+sign*scale, y-2.54*scale, 403-sign*scale, y-2.54*scale, "#A1B7C3")
        last[sign] = y
        if r["restriction"]:
            fill = "#FFE2E1" if color == RED else "#FFF1DC"
            span = (3+len(r["display_name"]))*scale
            b.rect((x+.2*scale if sign == 1 else x-span-.2*scale), y-1.1*scale, span, 2.2*scale, fill)
        b.line(end, y, x, y)
        b.rect(end-1.25, y-1.25, 2.5, 2.5, INK)
        b.rect(x+(.5 if sign == 1 else -1.15)*scale, y-.42*scale, .65*scale, .84*scale, color)
        if r["pair_polarity"] == "P":
            bx = end-sign*scale
            b.line(bx, y, bx, y+scale*2.54, TEAL, 1.3)
            for dy in (0, scale*2.54):
                b.line(bx, y+dy, bx+sign*.56*scale, y+dy, TEAL, 1.3)
        boxes.append(b.text((x+end)/2, y-.42*scale, r["connector_position"], 1.45*scale,
                            INK, True, "center", True, 4.08*scale))
        boxes.append(b.text(x+sign*1.8*scale, y+.5*scale, r["display_name"], 1.56*scale,
                            INK, False, "left" if sign == 1 else "right", True))
    for i, (x, y, a, d) in enumerate(boxes):
        if any(x < rr and a > l and y < bb and d > tt for l, tt, rr, bb in boxes[:i]):
            raise ValueError("pin label collision "+uid)
    x = 792
    b.text(x, 160, "SHEET   /   "+str(sheet["page"])+"     "+u["primary_subsystem"], 14, TEAL, True)
    b.text(x, 188, Path(sheet["target_sheet"]).stem.replace("_", " "), 16, INK, True, limit=355)
    b.text(x, 213, u["functional_description"], 12, DIM, limit=360)
    b.text(x, 240, f'{w:.2f} x {h:.2f} mm body    /    {len(rows)} individual pins', 13)
    b.text(x, 268, f'{u["restricted_contact_count"]} isolated   /   no connection permission', 13, AMBER, True)
    b.line(x, 288, W-42, 288, TEAL)
    b.text(x, 315, "PAIR OPTIONS" if pairs else "ISOLATION AND OWNERSHIP", 13, TEAL, True)
    if pairs:
        for i, pair in enumerate(pairs):
            options = json.loads(pair["alternatives"])
            options = ", ".join(v[1]+(("/"+v[2]) if v[2] is not None else "") for v in options)
            role = {"CSI_DPHY": "D-PHY / C-PHY", "DISPLAY_AUX": "AUX / DDC", "USB_2": "USB2"}
            desc = options or role.get(pair["family"], pair["controller"])
            if pair["direction_status"] == "DIRECTION_HOLD":
                desc = "DIRECTION HOLD"
            b.text(x, 342+i*20, pair["pair_id"][5:], 11, INK, True, mono=True)
            b.text(x+163, 342+i*20, desc, 11, DIM, limit=190)
    else:
        for i, (label, number) in enumerate(Counter(r["restriction"] or "PRELIMINARY" for r in rows).items()):
            b.text(x, 346+i*25, label.replace("_", " "), 12, INK)
            b.text(W-50, 346+i*25, number, 12, TEAL, True, "right")
        refs = sorted({n[5:] for r in rows for n in r["related_finding_ids"].split()})
        b.text(x, 559, "A06-V    /    "+", ".join(refs), 11, DIM, limit=350)
    for i, (label, color) in enumerate([("Preliminary", TEAL), ("Review or quarantine", AMBER), ("Blocked", RED)]):
        b.rect(x, 678+i*24, 9, 9, color)
        b.text(x+17, 687+i*24, label, 12, color, True)
    b.text(x, 761, "PIN 1.5   /   DG 1.81   /   MUX 2.2   /   A06-V", 11, DIM, True)
    b.text(x, 779, "Use contact ID in the local viewer for exact source cells.", 11, DIM)


def inspect(path, plan, detailed):
    pdf = fitz.open(path)
    if len(pdf) != (37 if detailed else 7):
        raise ValueError("page count")
    labels = isolated = blocked = checked_pairs = 0
    for i, page in enumerate(pdf):
        if page.get_images() or not page.get_drawings():
            raise ValueError("non-vector page")
        words = page.get_text("words")
        if any(x < 5 or y < 4 or right > W-5 or bottom > H-4 for x, y, right, bottom, *_ in words):
            raise ValueError(("page clipping", i+1))
        text = page.get_text()
        if f"C02-A    /    {i+1:02}" not in text or "NOT A NATIVE KICAD SYMBOL" not in text:
            raise ValueError(("pagination", i+1))
        for j, (x, y, end, bottom, word, *_) in enumerate(words):
            for a, b, c, d, other, *_ in words[:j]:
                if min(end, c)-max(x, a) > .5 and min(bottom, d)-max(y, b) > .35*min(d-b, bottom-y):
                    raise ValueError(("text collision", i+1, word, other))
        if i >= 7:
            u = plan["unit_registry"][i-7]
            if u["display_identifier"]+"   /   "+u["functional_name"] not in page.get_text():
                raise ValueError(("unit title", i+1))
            rows = [r for r in plan["contact_ownership"] if r["unit_id"] == u["unit_id"]]
            w, h = u["proposed_width_mm"], u["proposed_height_mm"]
            scale = min(621/h, 694/(w+16), 11)
            if "PIN 1.5" not in text or "A06-V" not in text:
                raise ValueError(("missing source annotation", i+1))
            if h*scale > 642 or (w+16)*scale > 720:
                raise ValueError("drawing outside reserved area")
            sheet = plan["unit_sheet_mapping"][i-7]
            if (f"SHEET   /   {sheet['page']}     {u['primary_subsystem']}" not in text
                    or Path(sheet["target_sheet"]).stem.replace("_", " ") not in text
                    or u["functional_description"] not in text):
                raise ValueError(("unit annotation", i+1))
            drawings = page.get_drawings()
            brackets = [g["rect"] for g in drawings if abs((g["width"] or 0)-1.3) < .01
                        and abs(g["rect"].height-2.54*scale) < .01]
            if len(brackets) != u["differential_pair_count"]:
                raise ValueError(("pair brackets", i+1))
            checked_pairs += len(brackets)
            markers = [g for g in drawings if g["fill"] and
                       abs(g["rect"].width-.65*scale) < .01 and abs(g["rect"].height-.84*scale) < .01]
            if len(markers) != len(rows):
                raise ValueError(("missing pin marker", i+1))
            for r, marker in zip(rows, markers):
                color = "".join(f"{round(v*255):02X}" for v in marker["fill"])
                expected = RED if r["review_disposition"] == "BLOCKED" else AMBER if r["restriction"] else TEAL
                if "#"+color != expected:
                    raise ValueError(("restriction color", i+1))
                isolated += expected != TEAL
                blocked += expected == RED
                y = 453+(r["y_mm"]-h/2)*scale
                sign = 1 if r["candidate_pin_side"] == "left" else -1
                x = 403-sign*w*scale/2
                box = marker["rect"]
                if (abs((box.x0+box.x1)/2 - (x+sign*.825*scale)) > .01
                        or abs((box.y0+box.y1)/2-y) > .01):
                    raise ValueError(("misplaced restriction", i+1))
                if r["pair_polarity"] == "P" and not any(
                        abs(b.x0-(x-sign*6.08*scale)) < .01 and abs(b.y0-y) < .01 for b in brackets):
                    raise ValueError(("misplaced pair bracket", i+1))
                for key, offset in (("connector_position", -.42), ("display_name", .5)):
                    if not any(word == r[key] and a < 760 and abs((a if x < 403 else end)-x) < 6*scale
                               and abs(bottom-y-offset*scale) < .65*scale
                               for a, top, end, bottom, word, *_ in words):
                        raise ValueError((r["connector_position"], key, i+1))
                labels += 1
    return dict(pages=len(pdf), contacts=labels, isolated=isolated, blocked=blocked, pairs=checked_pairs)


def render(plan, public, private, stage):
    template = Path(__file__).with_name("symbol_viewer.html").read_text()
    for populated, folder in [(False, stage), (True, private)]:
        def safe(obj):
            return json.dumps(obj, ensure_ascii=True, separators=(",", ":")).replace("<", "\\u003c")
        html = template.replace("__PUBLIC__", safe(public)).replace("__PRIVATE__", safe(plan if populated else None))
        (folder/(TITLE+".html")).write_text(html, encoding="utf8")
        path = folder/(TITLE+".pdf")
        book = Book(path)
        overview(book, public)
        if populated:
            for u in plan["unit_registry"]:
                unit_page(book, plan, u)
        book.c.save()
        result = inspect(path, plan, populated)
        if not populated:
            summary_pages = result["pages"]
        count = result["contacts"]
        if populated and count != 699:
            raise ValueError("PDF coverage")
    with fitz.open(stage / (TITLE+".pdf")) as summary, fitz.open(private / (TITLE+".pdf")) as detail:
        for i, page in enumerate(summary):
            if page.get_pixmap().samples != detail[i].get_pixmap().samples:
                raise ValueError(("summary rendering mismatch", i+1))
    return dict(summary_vector_pages=summary_pages, detailed_vector_pages=result["pages"],
                unit_pages=result["pages"]-summary_pages, rendered_isolations=result["isolated"],
                rendered_blocks=result["blocked"], rendered_pairs=result["pairs"],
                matched_numbers_and_labels=count, clipping=0, label_collisions=0, grid_mm=2.54,
                pin_length_mm=5.08, native_font_verified=False, native_export=False)
