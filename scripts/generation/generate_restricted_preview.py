"""Write one disposable synthetic KiCad inspection project. No production input."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
from uuid import NAMESPACE_URL, uuid5

DATA = Path(__file__).resolve().parents[2]/"engineering/architecture/preview"
PINNED = "ac663822609de422b3d4f1dc44748057bcb56a97722139b8f74476f5a772a1b5"
PART = "SYNTHETIC_699_PREVIEW"
LIB = "InspectionOnly"
FLAGS = "(exclude_from_sim yes) (in_bom no) (on_board no)"
INK = "28 73 106 1"


def mm(grid):
    return f"{grid*1.27:.3f}"


def uid(key):
    return str(uuid5(NAMESPACE_URL, "urn:c02g:synthetic:"+str(key)))


def font(size, bold=False):
    return f'(effects (font (size {size} {size}) {"(bold yes)" if bold else ""}))'


def field(name, value):
    return f'(property "{name}" "{value}" (at 0 0 0) (hide yes) {font(1.27)})'


def text(value, x, y, size, bold=False):
    return f'(text "{value}" (at {mm(x)} {mm(y)} 0) {font(size,bold)})'


def box(x1, y1, x2, y2, color=INK, width="0.25", fill=None):
    paint = f"(type color) (color {fill})" if fill else "(type none)"
    return (f'(rectangle (start {mm(x1)} {mm(y1)}) (end {mm(x2)} {mm(y2)}) '
            f'(stroke (width {width}) (type default) (color {color})) (fill {paint}))')


def bank(group):
    u = group["unit"]
    suffix = chr(64+u) if u<=26 else "A"+chr(38+u)
    items = [box(-33,36,33,-36,width="0.45"),
             box(-33,23,33,36,fill="216 235 244 1"),
             box(-33,-20,33,-36,fill="236 242 244 1"),
             text("ENGINEERING PREVIEW",0,32,1.55,True),
             text(f'ZP1{suffix}  /  {group["title"]}',0,26.5,2.1,True),
             text("ELECTRICALLY UNQUALIFIED",0,-23.5,1.35,True),
             text("DO NOT CONNECT",0,-28,1.65,True),
             text("NOT FOR MANUFACTURING",0,-32.5,1.35,True)]
    for slot,p in enumerate(group["pins"]):
        sign = -1 if slot<12 else 1
        y = 18-3*(slot%12)
        items.append(f'(pin {p["type"]} line (at {mm(sign*41)} {mm(y)} {0 if sign<0 else 180}) '
                     f'(length {mm(8)}) (name "{p["name"]}" {font(1.4)}) (number "{p["id"]}" {font(1.27)}))')
        status = p["status"]
        if status!="CANDIDATE":
            center = sign*9
            items.append(box(center-5,y+1.25,center+5,y-1.25,
                             "178 68 32 1" if status=="HOLD" else "118 43 125 1","0.18",
                             {"HOLD":"255 233 200 1","REVIEW":"246 225 247 1","BLOCK":"255 207 206 1"}[status]))
            items.append(text(status,center,y,1.05,True))
        else:
            label = {"input":"IN","output":"OUT","passive":"RET" if p["role"]=="RETURN" else "PASS",
                     "bidirectional":"I/O"}[p["type"]]
            items.append(text(label,sign*9,y,1.05))
    return f'(symbol "{PART}_{u}_1"\n'+"\n".join(items)+")"


def placed(unit, x, y):
    pins = " ".join(f'(pin "{p["id"]}" (uuid "{uid(p["id"])}"))' for p in unit["pins"])
    i = unit["unit"]
    return (f'(symbol (lib_id "{LIB}:{PART}") (at {mm(x)} {mm(y)} 0) (unit {i}) {FLAGS} '
            f'(dnp no) (uuid "{uid(i)}") '+field("Reference","ZP1")+field("Value",PART)+pins
            +f'(instances (project "Preview" (path "/{uid("root")}" (reference "ZP1") (unit {i})))))')


def generate():
    data = (DATA/"inventory.json").read_bytes()
    if sha256(data).hexdigest()!=PINNED:
        raise ValueError("Unreviewed inventory")
    units = json.loads(data)["units"]
    # A1 landscape. Reserve 2 grid steps beyond the outermost pin tip.
    width, height = 86, 72
    dx, dy = width+22, height+16
    if 61+5*dx+width/2>=841/1.27 or 60+4*dy+height/2>=594/1.27:
        raise ValueError("Sheet overflow")
    body = ("(pin_names (offset 1.27)) "+FLAGS+" "+field("Reference","ZP")+field("Value",PART)
            +field("ki_locked","")+"\n"+"\n".join(map(bank,units)))
    lib = f'(kicad_symbol_lib (version 20251024) (generator "c02g") (symbol "{PART}" {body}))'
    header = ["SYNTHETIC 699   /   ENGINEERING PREVIEW   /   ZP1",
              "30 UNITS     93 PAIRS     245 RETURNS     279 RESTRICTED     /     DO NOT CONNECT"]
    page = [f'(text "{line}" (at {mm(331)} {mm(y)} 0) {font(size,True)} (uuid "{uid(line)}"))'
            for line,y,size in zip(header,[9,17],[4.5,2.5])]
    for i,unit in enumerate(units):
        page.append(placed(unit,61+dx*(i%6),60+dy*(i//6)))
    sheet = (f'(kicad_sch (version 20260306) (generator "c02g") (uuid "{uid("root")}") '
             f'(paper "A1") (lib_symbols (symbol "{LIB}:{PART}" {body}))\n'
             +"\n".join(page)+'\n(sheet_instances (path "/" (page "1"))))')
    table = ('(sym_lib_table (version 7) (lib (name "InspectionOnly") (type "KiCad") '
             '(uri "${KIPRJMOD}/Inspection.kicad_sym") (options "") (descr "Disposable synthetic preview")))')
    return {"Inspection.kicad_sym":lib, "Preview.kicad_sch":sheet,
            "Preview.kicad_pro":"{}", "sym-lib-table":table}


def create(destination):
    raw = str(destination)
    if not re.fullmatch(r"/workspace/c02g-preview-[A-Za-z0-9]{1,32}",raw) or str(Path(raw).resolve())!=raw:
        raise ValueError("Requires /workspace/c02g-preview-<alphanumeric run ID>")
    files = generate()
    os.mkdir(raw,0o700)
    directory = os.open(raw,os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        for name,value in files.items():
            fd = os.open(name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=directory)
            with os.fdopen(fd,"w",encoding="utf-8") as handle:
                handle.write(value+"\n")
    finally:
        os.close(directory)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out",required=True)
    try:
        create(cli.parse_args().out)
    except (ValueError,OSError) as exc:
        cli.error(str(exc))
