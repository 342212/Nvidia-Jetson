"""Independent closed-format audit for the C02-G synthetic preview."""
import argparse
from collections import Counter
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import subprocess
from xml.etree.ElementTree import ParseError
from uuid import uuid5, NAMESPACE_URL

from validate_kicad_structure import fields, one, read_tree, value

ROOT = Path(__file__).resolve().parents[2]
ARCH = ROOT/"engineering/architecture/preview"
PRODUCTION = ROOT/"hardware/kicad"
CONTRACT = json.loads((ARCH/"allowlist.json").read_text())
LIB = "Inspection.kicad_sym"
SCH = "Preview.kicad_sch"
ITEM = CONTRACT["component"]
FULL = CONTRACT["nickname"]+":"+ITEM
STEP = Decimal("1.27")
RULES = """PATH FILES PRODUCTION MANIFEST VERSION PROJECT IDENTITY OBJECT SYMBOL PROPERTY
 EXCLUSION UNIT INVENTORY OWNERSHIP TYPE PIN PAIR ENDPOINT WARNING STATUS PLACEMENT
 INSTANCE SOURCE XML BOM ERC PDF SVG EVIDENCE""".split()
NATIVE = {"EVIDENCE","XML","BOM","ERC","PDF","SVG","SOURCE"}


def hashfile(path):
    return sha256(path.read_bytes()).hexdigest()


def approved(raw, evidence=False):
    prefix = CONTRACT["evidence_prefix" if evidence else "prefix"]
    return bool(re.fullmatch(re.escape(prefix)+r"[a-zA-Z0-9]{1,32}",str(raw))
                and str(Path(raw).resolve())==str(raw) and not Path(raw).is_symlink())


def production_digest(root):
    hashes = []
    if root.resolve()!=root or not root.is_dir():
        raise ValueError("Unexpected production root")
    for f in sorted(root.rglob("*")):
        if f.is_symlink():
            raise ValueError("Production alias "+str(f))
        if f.is_dir():
            continue
        if not f.is_file() or f.stat().st_nlink!=1:
            raise ValueError("Non-regular production input")
        if f.name in ("sym-lib-table","fp-lib-table") and any(
                x in f.read_text().lower() for x in ("inspectiononly","preview","inspection.kicad_sym")):
            raise ValueError("Preview registration in "+f.name)
        if f.suffix!=".kicad_prl":
            hashes.append(f.relative_to(root).as_posix()+":"+hashfile(f)+"\n")
    return sha256("".join(hashes).encode()).hexdigest()


def identifier(key):
    return str(uuid5(NAMESPACE_URL,"urn:c02g:synthetic:"+str(key)))


def suffix(i):
    return ("A" if i>26 else "")+"ABCDEFGHIJKLMNOPQRSTUVWXYZ"[(i-1)%26]


def unit_title(unit):
    return "ZP1"+suffix(unit["unit"])+"  /  "+unit["title"]


def role(p):
    if p["status"]!="CANDIDATE":
        return p["status"]
    if p["role"]=="RETURN":
        return "RET"
    return {"input":"IN","output":"OUT","bidirectional":"I/O","passive":"PASS"}[p["type"]]


def origin(i):
    row,col=divmod(i-1,6)
    return (61+108*col,60+88*row)


def slot(j):
    return (-41 if j<12 else 41,18-3*(j%12))


def absolute(i,j):
    x,y=origin(i)
    dx,dy=slot(j)
    return (x+dx)*STEP,(y-dy)*STEP


def effects(size,heavy=False):
    font=["font",["size",str(size),str(size)]]
    if heavy:
        font.append(["bold","yes"])
    return ["effects",font]


def grid(field):
    return [Decimal(v)/STEP for v in field[1:3]]


class Rejected(ValueError):
    pass


class Audit:
    def __init__(self):
        self._reset()

    def _reset(self):
        self.dispositions=[]
        self.rules=dict.fromkeys(RULES,"NOT_RUN")
        self.where=dict(file=None,object=None,pin=None,unit=None)
        self.summary={"rules":self.rules,"violations":[],"contained":False,
                      "electrical_release":False,"contract":CONTRACT["contract"]}

    def context(self,file,obj,unit=None,pin=None):
        self.where=dict(file=str(file),object=obj,pin=pin,unit=unit)

    def require(self,test,rule,message):
        self.current=rule
        if not test:
            self.rules[rule]="FAIL"
            self.summary["violations"].append(dict(self.where,rule=rule,detail=str(message)))
            raise Rejected(rule)

    def destination(self,path):
        """Read-only preflight for a new creation target, distinct from inspecting existing files."""
        self._reset()
        self.context(path,"new destination")
        try:
            self.require(approved(path) and not Path(path).exists(),"PATH","Forbidden or existing target")
            self.rules["PATH"]="PASS"
        except Rejected:
            pass
        return self.summary

    def closed(self,tree,start,allowed,rule):
        for obj in tree[start:]:
            if isinstance(obj,list) and obj[0] not in allowed:
                self.where["object"]=obj[0]+(" "+value(obj,"uuid") if fields(obj,"uuid") else "")
                if rule=="OBJECT":
                    points=fields(obj,"at")+[xy for pts in fields(obj,"pts") for xy in fields(pts,"xy")]
                    positions={tuple(Decimal(x) for x in point[1:3]) for point in points}
                    for u in self.units:
                        for j,p in enumerate(u["pins"]):
                            if absolute(u["unit"],j) in positions:
                                self.where.update(unit=u["unit"],pin=p["id"])
            self.require(isinstance(obj,list) and obj[0] in allowed,rule,
                         "Unexpected field "+str(obj[0] if isinstance(obj,list) else obj))

    def properties(self,symbol,instance=False):
        for flag,want in CONTRACT["excluded"].items():
            self.require(fields(symbol,flag)==[[flag,want]],"EXCLUSION",flag)
        props=fields(symbol,"property")
        wanted={"Reference":"ZP1" if instance else "ZP","Value":ITEM}
        if not instance:
            wanted["ki_locked"]=""
        self.require([p[1] for p in props]==list(wanted),"PROPERTY","Closed property inventory")
        for p in props:
            self.require(p[2]==wanted[p[1]],"IDENTITY","Wrong "+p[1])
            self.require(p[3:]==[["at","0","0","0"],["hide","yes"],effects(1.27)],
                         "PROPERTY","Unreviewed property syntax")

    def graphics(self,block,unit):
        i=unit["unit"]
        warnings=CONTRACT["warnings"]
        wanted=[(warnings[0],0,32,1.55),(unit_title(unit),0,26.5,2.1),
                (warnings[1],0,-23.5,1.35),(warnings[2],0,-28,1.65),(warnings[3],0,-32.5,1.35)]
        strokes="28 73 106 1"
        frames=[(-33,36,33,-36,"0.45",strokes,None),
                (-33,23,33,36,"0.25",strokes,"216 235 244 1"),
                (-33,-20,33,-36,"0.25",strokes,"236 242 244 1")]
        for j,p in enumerate(unit["pins"]):
            x,y=(-9 if j<12 else 9),slot(j)[1]
            wanted.append((role(p),x,y,1.05))
            if p["status"]!="CANDIDATE":
                paint={"HOLD":"255 233 200 1","REVIEW":"246 225 247 1","BLOCK":"255 207 206 1"}
                border="178 68 32 1" if p["status"]=="HOLD" else "118 43 125 1"
                frames.append((x-5,y+1.25,x+5,y-1.25,"0.18",border,paint[p["status"]]))
        labels=fields(block,"text")
        self.require(len(labels)==len(wanted),"WARNING","Graphic count")
        for k,(label,(name,x,y,size)) in enumerate(zip(labels,wanted)):
            self.where.update(object="text "+name,pin=None if k<5 else unit["pins"][k-5]["id"])
            bold=k<5 or unit["pins"][k-5]["status"]!="CANDIDATE"
            self.require(len(label)==4 and label[1]==name and label[2][0]=="at" and
                         grid(label[2])==[x,y] and label[2][3:]==["0"] and label[3]==effects(size,bold),
                         "WARNING" if k<5 else "STATUS","Visible text, style and position required")
        boxes=fields(block,"rectangle")
        self.where.update(object="frame",pin=None)
        self.require(len(boxes)==len(frames),"STATUS","Unexpected frame count")
        for rect,(x1,y1,x2,y2,width,color,fill) in zip(boxes,frames):
            stroke=["stroke",["width",width],["type","default"],["color",*color.split()]]
            paint=["fill",["type","color"],["color",*fill.split()]] if fill else ["fill",["type","none"]]
            self.require(len(rect)==5 and rect[1][0]=="start" and rect[2][0]=="end"
                         and len(rect[1])==len(rect[2])==3 and all(abs(Decimal(s)-Decimal(v)*STEP)<=Decimal("0.0005")
                         for s,v in zip(rect[1][1:]+rect[2][1:],(x1,y1,x2,y2)))
                         and rect[3:]==[stroke,paint],"STATUS","Noncanonical frame or mask")

    def definition(self,symbol,file):
        self.context(file,"library symbol")
        self.require(symbol[1]==(ITEM if file==LIB else FULL),"IDENTITY","Component identity")
        self.closed(symbol,2,CONTRACT["symbol_fields"],"SYMBOL")
        self.require(fields(symbol,"pin_names")==[["pin_names",["offset","1.27"]]],"SYMBOL","Pin names")
        self.properties(symbol)
        blocks=fields(symbol,"symbol")
        self.require(len(blocks)==30,"UNIT","Exactly 30 definitions")
        seen=set()
        owner={p["id"]:u["unit"] for u in self.units for p in u["pins"]}
        for block,unit in zip(blocks,self.units):
            i=unit["unit"]
            self.context(file,block[1],i)
            self.require(block[1]==f"{ITEM}_{i}_1","UNIT","Unit identifier or alternate body")
            self.closed(block,2,["pin",*CONTRACT["graphics"]],"SYMBOL")
            pins=fields(block,"pin")
            numbers=[value(p,"number") for p in pins]
            expected=[p["id"] for p in unit["pins"]]
            for n in numbers:
                self.where["pin"]=n
                self.require(n in owner and n not in seen,"INVENTORY","Duplicate or extra identifier")
                self.require(owner[n]==i,"OWNERSHIP","Unexpected owner")
                seen.add(n)
            lost=sorted(set(expected)-set(numbers))
            self.where["pin"]=lost[0] if lost else None
            self.require(not lost,"INVENTORY","Missing pin")
            coords=[grid(one(p,"at")) for p in pins]
            for j,xy in enumerate(coords):
                self.where["pin"]=numbers[j]
                self.require(xy not in coords[:j],"ENDPOINT","Coincident local contact")
            self.require(numbers==expected,"PAIR","Changed physical order")
            for j,(p,record) in enumerate(zip(pins,unit["pins"],strict=True)):
                self.context(file,"electrical pin",i,record["id"])
                self.require(not fields(p,"hide"),"PIN","Hidden contact")
                self.require(p[1]==record["type"] and p[1] in CONTRACT["types"],"TYPE","Candidate changed")
                self.require(p[2]=="line" and [n[0] for n in p[3:]]==["at","length","name","number"]
                             and p[4:]==[["length","10.160"],["name",record["name"],effects(1.4)],
                                          ["number",record["id"],effects(1.27)]],"PIN","Pin syntax or visibility")
                self.require(coords[j]==list(slot(j)) and p[3][3:]==["0" if j<12 else "180"],
                             "ENDPOINT","Grid, orientation or slot")
                if record["pair"] and record["name"].endswith("_P"):
                    self.require(j+1<len(pins) and coords[j+1]==[coords[j][0],coords[j][1]-3],
                                 "PAIR","Separated differential pair")
            self.context(file,"unit artwork",i)
            self.graphics(block,unit)
        self.require(len(seen)==699,"INVENTORY","Physical contact count")

    def placement(self,sheet):
        self.context(SCH,"schematic")
        self.closed(sheet,1,CONTRACT["schematic"],"OBJECT")
        root=identifier("root")
        self.require(one(sheet,"generator")==["generator","c02g"] and one(sheet,"paper")==["paper","A1"]
                     and one(sheet,"uuid")==["uuid",root] and
                     one(sheet,"sheet_instances")==["sheet_instances",["path","/",["page","1"]]],
                     "PROJECT","Invalid page settings or root")
        titles=[("SYNTHETIC 699   /   ENGINEERING PREVIEW   /   ZP1","11.430",4.5),
                ("30 UNITS     93 PAIRS     245 RETURNS     279 RESTRICTED     /     DO NOT CONNECT","21.590",2.5)]
        self.require(fields(sheet,"text")==[["text",s,["at","420.370",y,"0"],effects(z,True),
                                             ["uuid",identifier(s)]] for s,y,z in titles],"WARNING","Page title")
        placed=fields(sheet,"symbol")
        present=Counter(value(s,"unit") for s in placed)
        for i in range(1,31):
            self.context(SCH,"unit",i)
            self.require(present[str(i)]==1,"PLACEMENT","Incomplete or duplicated unit")
        self.require(len(placed)==30,"PLACEMENT","Extra instance")
        self.endpoints={}
        occupied=set()
        for s in placed:
            i=int(value(s,"unit"))
            self.context(SCH,value(s,"uuid"),i)
            self.closed(s,1,{"unit","at","uuid","instances","lib_id","property","pin","dnp",
                             *CONTRACT["excluded"]},"INSTANCE")
            self.require(one(s,"lib_id")==["lib_id",FULL],"IDENTITY","Foreign library or value")
            self.properties(s,True)
            self.require(one(s,"dnp")==["dnp","no"],"EXCLUSION","Strikeout not permitted")
            self.require(one(s,"uuid")==["uuid",identifier(i)] and one(s,"unit")==["unit",str(i)]
                         and fields(s,"instances")==[["instances",["project","Preview",
                         ["path","/"+root,["reference","ZP1"],["unit",str(i)]]]]],
                         "INSTANCE","Root, unit or reference evidence")
            pos=one(s,"at")
            self.where["pin"]=self.units[i-1]["pins"][0]["id"]
            self.require(grid(pos)==list(origin(i)) and pos[3:]==["0"],"ENDPOINT","Moved or rotated unit")
            actual=fields(s,"pin")
            expected=self.units[i-1]["pins"]
            self.require(len(actual)==len(expected),"INSTANCE","Incomplete instance inventory")
            for j,(p,want) in enumerate(zip(actual,expected)):
                n=want["id"]
                self.where["pin"]=n
                self.require(p==["pin",n,["uuid",identifier(n)]],"INSTANCE","Pin instance identity")
                xy=absolute(i,j)
                self.require(xy not in occupied and all(t%STEP==0 for t in xy),"ENDPOINT","Shared endpoint")
                occupied.add(xy)
                self.endpoints[identifier(n)]=dict(want,unit=i,xy=xy)
        self.require(len(occupied)==699,"INVENTORY","Endpoint count")
        self.summary["unique_endpoints"]=len(occupied)

    def inspect(self,raw,manifest,production):
        self.context(raw,"directory")
        self.require(approved(raw),"PATH","Location or alias")
        self.d=Path(raw)
        self.current="FILES"
        changes=sorted({p.name for p in self.d.iterdir()} ^ set(CONTRACT["files"]))
        if changes:
            self.context(changes[0],"file inventory")
            self.require(False,"FILES","Unexpected or missing file")
        for p in self.d.iterdir():
            self.context(p.name,"file")
            self.require(p.is_file() and not p.is_symlink() and p.stat().st_nlink==1,"FILES","File alias")
        self.inputs={name:hashfile(self.d/name) for name in CONTRACT["files"]}
        self.summary["inputs"]=self.inputs
        self.context(production/"sym-lib-table","production native tree")
        self.current="PRODUCTION"
        self.require(production_digest(production)==CONTRACT["production_sha256"],"PRODUCTION","Native tree drift")
        self.context(manifest.name,"trusted inventory")
        self.require(hashfile(manifest)==CONTRACT["inventory_sha256"],"MANIFEST","Unreviewed inventory")
        self.units=json.loads(manifest.read_bytes())["units"]
        pins=[p for u in self.units for p in u["pins"]]
        stats=Counter(p["status"] for p in pins)
        pairs=Counter(p["pair"] for p in pins if p["pair"])
        self.summary["inventory"]=dict(units=len(self.units),contacts=len(pins),pairs=len(pairs),
            returns=sum(p["role"]=="RETURN" for p in pins),restricted=len(pins)-stats["CANDIDATE"],
            HOLD=stats["HOLD"],REVIEW=stats["REVIEW"],BLOCK=stats["BLOCK"])
        self.require(self.summary["inventory"]==CONTRACT["counts"] and set(pairs.values())=={2},
                     "MANIFEST","Counts")
        self.context("Preview.kicad_pro","project")
        self.require((self.d/"Preview.kicad_pro").read_bytes()==b"{}\n","PROJECT","Unreviewed project configuration")
        self.context("sym-lib-table","library table")
        self.require((self.d/"sym-lib-table").read_text().strip()=='(sym_lib_table (version 7) '
                     '(lib (name "InspectionOnly") (type "KiCad") (uri "${KIPRJMOD}/Inspection.kicad_sym") '
                     '(options "") (descr "Disposable synthetic preview")))','IDENTITY',"Library table")
        parsed={}
        for name,kind in [(LIB,"kicad_symbol_lib"),(SCH,"kicad_sch")]:
            self.context(name,"native root")
            self.current="VERSION"
            version=CONTRACT["versions"][kind]
            tree=read_tree(self.d/name,kind,version)
            self.require(one(tree,"version")==["version",version],"VERSION","Wrong version")
            parsed[name]=tree
        lib=parsed[LIB]
        self.require(len(lib)==4 and one(lib,"generator")==["generator","c02g"],"SYMBOL","Library scope")
        baseline=one(lib,"symbol")
        self.definition(baseline,LIB)
        sheet=parsed[SCH]
        self.placement(sheet)
        cache=one(sheet,"lib_symbols")
        self.require(len(cache)==2,"SYMBOL","Extra symbol or power object")
        embedded=one(cache,"symbol")
        self.definition(embedded,SCH)
        self.require(embedded[2:]==baseline[2:],"SYMBOL","Embedded library drift")
        for rule in set(RULES)-NATIVE:
            self.rules[rule]="PASS"

    def run(self,path,manifest=ARCH/"inventory.json",production=PRODUCTION,evidence=None,capture=False):
        self._reset()
        self.current="PATH"
        try:
            self.inspect(path,manifest,production)
            if evidence:
                from preview_evidence import qualify
                qualify(self,evidence,capture)
                self.summary["contained"]=all(v=="PASS" for v in self.rules.values())
        except Rejected:
            pass
        except (ValueError,KeyError,TypeError,IndexError,OSError,ArithmeticError,RuntimeError,
                AttributeError,ParseError,subprocess.SubprocessError) as exc:
            self.rules[self.current]="FAIL"
            self.summary["violations"].append(dict(self.where,rule=self.current,detail=str(exc)))
        return self.summary


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("directory",nargs="?")
    cli.add_argument("--guard-production",action="store_true",help="Read-only production integration guard")
    cli.add_argument("--evidence",help="Approved evidence directory")
    cli.add_argument("--capture",action="store_true",help="Run KiCad into fresh evidence directory")
    args=cli.parse_args()
    if args.guard_production:
        if args.directory or args.evidence or args.capture:
            cli.error("Use production guard alone")
        try:
            ok=production_digest(PRODUCTION)==CONTRACT["production_sha256"]
        except (ValueError,OSError):
            ok=False
        print(json.dumps({"production_unchanged":ok,"rule":"PRODUCTION"}))
        sys.exit(0 if ok else 1)
    if not args.directory or not args.evidence:
        cli.error("Specify a preview directory and --evidence")
    result=Audit().run(args.directory,evidence=args.evidence,capture=args.capture)
    print(json.dumps(result,indent=2,sort_keys=True))
    sys.exit(0 if result["contained"] else 1)
