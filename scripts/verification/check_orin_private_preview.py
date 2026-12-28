"""Closed independent C02-B source, identity and geometric checks. No generator imports."""
from collections import Counter
from decimal import Decimal
from uuid import NAMESPACE_URL, uuid5

from check_preview_containment import effects, hashfile, suffix
from validate_kicad_structure import read_tree
from verify_orin_preview_manifest import checked_file, guard, load, private, require, validate
import orin_preview_profile as spec

FLAGS = [["exclude_from_sim","yes"],["in_bom","no"],["on_board","no"]]
TOP = (53,147,195,269,361)
GRID = Decimal("1.27")


def mm(n):
    return format(GRID * Decimal(str(n)), ".3f")


def uid(key):
    return str(uuid5(NAMESPACE_URL, f"urn:orion:c02b:{key}"))


def geometry(u):
    row, col = next((i,ids.index(u["unit"])) for i,(_,ids) in enumerate(spec.ROWS) if u["unit"] in ids)
    height = 24+max(p["slot"] for p in u["pins"])
    require(height % 2 == 0 and TOP[row]+height <= (TOP+(453,))[row+1]-16, "Row overflow")
    return row, 61+col*108, TOP[row], height


def endpoint(u,p):
    _,cx,top,_ = geometry(u)
    return (GRID*(cx+(-46 if p["side"]=="left" else 46)), GRID*(top+12+p["slot"]))


def flag(pin):
    hold = pin["hold"]
    if not hold:
        return spec.TAGS[pin["type"]], None
    if hold in ("DIRECTION_HOLD","DRIVE_HOLD"):
        style = "block"
    elif hold == "TEMPLATE_QUARANTINE":
        style = "quarantine"
    elif hold in ("COMMERCIAL_OPEN","RESERVED_OPEN","LEGACY_OPEN"):
        style = "open"
    else:
        style = "review"
    return spec.HOLDS[hold], style


def preflight(manifest):
    guard()
    units = load(manifest)["units"]
    pins = [p for u in units for p in u["pins"]]
    validate(pins)
    points = set()
    for i,u in enumerate(units,1):
        require((u["unit"],u["ref"]) == (i,"U1"+suffix(i)), "Unit reference")
        _,cx,top,h = geometry(u)
        require(cx-46 > 0 and (cx+46)*GRID < 841 and (top+h)*GRID < 577, "Sheet fit")
        if (cx+46)*GRID >= 720:
            require((top+h)*GRID < 549, "Default A1 title block collision")
        for p in u["pins"]:
            point = endpoint(u,p)
            require(point not in points and p["unit"]==u["key"] and p["slot"]%2==0, p["id"]+" slot")
            points.add(point)
            require(len(p["name"])*1.2+1 < 24 and len(p["id"])<=3, "Text envelope")
            label,style = flag(p)
            require(bool(style)==bool(p["hold"]) and (style=="block")==(p["disposition"]=="BLOCKED")
                    and (style=="quarantine")==p["quarantine"] and len(label)<=10, "Status")
    require(len(points)==699, "Endpoint conservation")
    return units


def properties(instance):
    props = [("Reference","U1" if instance else "U"),("Value","JETSON_AGX_ORIN_64GB")]
    if not instance:
        props.append(("ki_locked",""))
    return [["property",k,v,["at","0","0","0"],["hide","yes"],effects(1.27)] for k,v in props]


def labels(u):
    count = sum(bool(p["hold"]) for p in u["pins"])
    return [u["ref"]+"  /  "+u["title"],
            f'PREVIEW    /    {len(u["pins"])} CONTACTS    /    {count} RESTRICTED',
            "    /    ".join(spec.WARNINGS[:2]),"    /    ".join(spec.WARNINGS[2:])]


def rectangle(item, left, top, right, bottom, width, ink="28 73 106 1", fill=None):
    paint = ["fill",["type","none"]] if not fill else ["fill",["type","color"],["color",*fill.split()]]
    require(len(item)==5 and item[0]=="rectangle" and item[1][0]=="start" and item[2][0]=="end"
            and len(item[1])==len(item[2])==3 and item[3]==["stroke",["width",width],
                ["type","default"],["color",*ink.split()]] and item[4]==paint, "Frame or overlay")
    for actual,n in zip(item[1][1:]+item[2][1:], (left,top,right,bottom)):
        require(abs(Decimal(actual)-GRID*Decimal(str(n)))<=Decimal("0.0005"), "Frame coordinates")


def check_definition(symbol, units):
    prefix = [["pin_names",["offset","1.27"]],*FLAGS,*properties(False)]
    require(symbol[2:2+len(prefix)]==prefix and len(symbol)==2+len(prefix)+30, "Symbol fields")
    for u,block in zip(units,symbol[2+len(prefix):],strict=True):
        i = u["unit"]
        row,_,_,height = geometry(u)
        h = height//2
        require(block[:2]==["symbol",f"{spec.PART}_{i}_1"], "Alternate or wrong unit")
        rectangle(block[2],-42,h,42,-h,"0.4")
        rectangle(block[3],-42,h,42,h-9,"0.25",fill=spec.HEADERS[row])
        rectangle(block[4],-42,-h+9,42,-h,"0.25",fill="237 243 247 1")
        for item,name,y,size in zip(block[5:9],labels(u),(h-3,h-7,6.5-h,2.8-h),(2.1,1.1,1.32,1.24),strict=True):
            require(item==["text",name,["at","0.000",mm(y),"0"],effects(size,True)], u["ref"]+" warning")
        cursor = 9
        for p in u["pins"]:
            n = p["id"]
            sign = 1 if p["side"]=="right" else -1
            y = h-12-p["slot"]
            require(block[cursor]==["pin",p["type"],"line",["at",mm(sign*46),mm(y),"180" if sign==1 else "0"],
                ["length","5.080"],["name",p["name"],effects(1.27)],["number",n,effects(1.27)]],
                u["ref"]+" "+n+" pin definition")
            cursor += 1
            tag, color = flag(p)
            x = sign*10
            if color:
                rectangle(block[cursor],x-8,y+.85,x+8,y-.85,"0.15",*spec.PALETTE[color])
                cursor += 1
            require(block[cursor]==["text",tag,["at",mm(x),mm(y),"0"],effects(1.02,bool(color))], n+" status")
            cursor += 1
        require(len(block)==cursor, "Extra pin or artwork")


def captions():
    yield spec.TITLE,15,5.4
    yield "ORION-X64    /    REV-A    /    ABDERRAHIM AKABL",23,2.4
    yield "RESTRICTED ENGINEERING PREVIEW    /    U1    /    699 CONTACTS    /    30 UNITS",29,2.5
    yield "    /    ".join(spec.WARNINGS),36,1.85
    for (name,_), top in zip(spec.ROWS,TOP):
        yield name,top-6,2.55
    yield "CANDIDATE TYPES ONLY    /    QUAR = PINMUX QUARANTINE    /    ALL CONNECTIONS DENIED",451,2.2


def inspect(folder, units):
    guard()
    path = private(folder,"native")
    require({p.name for p in path.iterdir()}==set(spec.NATIVE), "Project inventory")
    hashes = {n: hashfile(checked_file(path/n)) for n in spec.NATIVE}
    require((path/spec.PROJECT).read_bytes()==b"{}\n" and (path/"sym-lib-table").read_text()==spec.TABLE,
            "Configuration or table")
    lib = read_tree(path/spec.LIBRARY,"kicad_symbol_lib","20251024")
    sheet = read_tree(path/spec.SHEET,"kicad_sch","20260306")
    require(len(lib)==4 and lib[1:3]==[["version","20251024"],["generator","c02b"]]
            and lib[3][:2]==["symbol",spec.PART], "Library identifier")
    root = uid("root")
    title = ["title_block",["title",spec.TITLE],["rev","REV-A"],["company","ORION-X64"],
             ["comment","1",spec.STATUS],["comment","2","Designer - "+spec.OWNER]]
    require(sheet[1:6]==[["version","20260306"],["generator","c02b"],["uuid",root],["paper","A1"],title]
            and len(sheet[6])==2 and sheet[6][0]=="lib_symbols", "Root identity")
    embedded = sheet[6][1]
    require(embedded[:2]==["symbol",spec.IDENTITY] and embedded[2:]==lib[3][2:], "Embedded drift")
    check_definition(lib[3],units)
    check_definition(embedded,units)
    expected = [["text",t,["at",mm(331),mm(y),"0"],effects(s,True),["uuid",uid(t)]] for t,y,s in captions()]
    for u in units:
        _,x,top,height = geometry(u)
        i = u["unit"]
        pins = [["pin",p["id"],["uuid",uid(p["id"])]] for p in u["pins"]]
        expected.append(["symbol",["lib_id",spec.IDENTITY],["at",mm(x),mm(top+height//2),"0"],
            ["unit",str(i)],*FLAGS,["dnp","no"],["uuid",uid(i)],*properties(True),*pins,
            ["instances",["project",spec.STEM,["path","/"+root,["reference","U1"],["unit",str(i)]]]]])
    expected.append(["sheet_instances",["path","/",["page","1"]]])
    require(sheet[7:]==expected,"Forbidden schematic object, field, instance or identity")
    return hashes
