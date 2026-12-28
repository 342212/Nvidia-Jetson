"""Independent C02-SV specification. Pure data and native writer, no verifier imports."""
import argparse
from collections import defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
from uuid import NAMESPACE_DNS, uuid5

ROOT = Path(__file__).resolve().parents[3]
MANIFEST = ROOT/"validation/C02SV_independent_manifest.json"
STYLE = "(effects (font (size 1 1)))"
ONE = "Z7.1"
TWO = "Z8.1"
BOTH = "Z7.1 Z8.1"
OPEN = "MUST_REMAIN_UNCONNECTED"


def hash_bytes(data):
    return sha256(data).hexdigest()


def encode(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"))


def at(xy, angle=""):
    return f"(at {xy[0]} {xy[1]} {angle})"


def prop(key, value):
    return f'(property "{key}" "{value}" (at 0 0 0) {STYLE})'


@dataclass(frozen=True)
class Pad:
    num: str = "1"
    name: str = "TESTPOINT"
    typ: str = "passive"
    unit: int = 1
    x: int = 0
    y: int = 0
    face: int = 0
    extra: str = ""
    style: int = 1


def render(part, pads, attr):
    groups = defaultdict(list)
    for p in pads:
        groups[p.unit, p.style].append(
            f'(pin {p.typ} line {at((p.x,p.y), p.face)} (length 3.81) {p.extra} '
            f'(name "{p.name}" {STYLE}) (number "{p.num}" {STYLE}))')
    return (f'(symbol "{part}" {attr} (in_bom yes) (on_board yes) '
            + prop("Reference", "#PWR" if attr.startswith("(power") else "Z") + prop("Value", part.split(":")[-1])
            + "".join(f'(symbol "{part.split(":")[-1]}_{u}_{s}" {" ".join(lines)})'
                      for (u,s),lines in groups.items()) + ")")


class Case:
    def __init__(self, key, intent, fault="", *, groups=(), xml="partition", erc="explore",
                 isolation="unrestricted", policy="clear", edit="", target=""):
        self.key = key
        self.want = dict(id=key, intent=intent, diagnostic=fault or "none",
                         label={"unsupported":"unsupported", "unresolved":"indeterminate"}.get(
                             fault, "invalid" if fault else "valid"),
                         isolation=isolation, policy=policy, xml=xml, erc=erc, edit=edit, target=target)
        self.groups = groups
        self.anchors = []
        self.pages = {"probe":[]}
        self.scope = {"probe":[self.path()]}
        self.used = defaultdict(set)
        self.approved = {"Jack":[Pad()]}
        self.embedded = {}
        self.attr = {}
        self.project = {}
        self.rules = {"symbols":{}, "erc":{}, "resistors":["QA:Link"]}
        self.count = 0

    def uid(self, key):
        return str(uuid5(NAMESPACE_DNS, "sv.orion.invalid/"+self.key+"/"+key))

    def path(self):
        return "/"+self.uid("page-probe")

    def token(self):
        self.count += 1
        return self.uid(str(self.count))

    def add(self, text, page="probe"):
        self.pages[page].append(text)

    def constrain(self, rule, ref="Z7", n="1", **fields):
        spec = self.rules["symbols"].setdefault(ref, {"pins":{}})
        spec["pins"][n] = dict(rules=[rule] if rule else [], **fields)

    def branch(self, child, name, x, parent="probe", port=""):
        uid = self.uid(name)
        path = self.scope[parent][0]
        self.scope.setdefault(child, []).append(path+"/"+uid)
        self.pages.setdefault(child, [])
        socket = f'(pin "{port}" input (at {x} 40 180) {STYLE} (uuid "{self.token()}"))' if port else ""
        self.add(f'(sheet (at {x} 32) (size 24 24) (uuid "{uid}") '
                 +prop("Sheetname", name)+prop("Sheetfile", child+".kicad_sch")+socket
                 +f'(instances (project "probe" (path "{path}" (page "{len(self.scope)+len(self.scope[child])-1}")))))', parent)

    def put(self, ref="Z7", pos=(40,40), part="Jack", unit=1, page="probe", *,
            rotation=0, flip="", anchors=None, value=None, alternate="", extra="", dnp=False):
        names = [ref] if isinstance(ref,str) else ref
        self.used[page].add(part)
        paths = list(zip(self.scope[page], names, strict=True))
        records = "".join(f'(path "{s}" (reference "{r}") (unit {unit}))' for s,r in paths)
        pins = []
        for p in self.embedded.get(part,self.approved[part]):
            if p.unit not in (0,unit) or p.style > 1:
                continue
            pin_id = self.token()
            self.last_pin = pin_id
            pins.append(f'(pin "{p.num}" (uuid "{pin_id}") {alternate})')
            # Transformed examples use tabulated sheet coordinates supplied by the author.
            if anchors is None:
                assert not (rotation or flip)
                xy = (Decimal(str(pos[0]))+p.x, Decimal(str(pos[1]))-p.y)
            else:
                xy = anchors[p.num]
            for path,r in paths:
                self.anchors.append([r+"."+p.num,unit,path,*(int(Decimal(str(v))*100000) for v in xy)])
        mirror = f"(mirror {flip})" if flip else ""
        self.add(f'(symbol (lib_id "QA:{part}") {at(pos,rotation)} {mirror} (unit {unit}) '
                 f'(in_bom yes) (on_board yes) (dnp {"yes" if dnp else "no"}) (uuid "{self.token()}") {extra}'
                 +prop("Reference",names[0])+prop("Value",value or part)+"".join(pins)
                 +f'(instances (project "probe" {records})))',page)

    def line(self, start, end, page="probe", kind="wire"):
        self.add(f'({kind} (pts (xy {start[0]} {start[1]}) (xy {end[0]} {end[1]})) '
                 f'(stroke (width 0) (type default)) (uuid "{self.token()}"))', page)

    def tag(self, text, pos=(40,40), kind="label", page="probe"):
        shape = "(shape input)" if kind!="label" else ""
        self.add(f'({kind} "{text}" {shape} {at(pos,0)} {STYLE} (uuid "{self.token()}"))', page)

    def mark(self, xy=(40,40), kind="no_connect", page="probe"):
        self.add(f'({kind} {at(xy)} (uuid "{self.token()}"))', page)

    def files(self):
        out = {"QA.kicad_sym":'(kicad_symbol_lib (version 20251024) (generator "sv")\n'
               +"\n".join(render(k,v,self.attr.get(k,"")) for k,v in self.approved.items())+")",
               "sym-lib-table":'(sym_lib_table (version 7) (lib (name "QA") (type "KiCad") '
                               '(uri "${KIPRJMOD}/QA.kicad_sym") (options "") (descr "")))',
               "probe.kicad_pro":encode(self.project), "rules.json":encode(self.rules)}
        for page,items in self.pages.items():
            libs = [render("QA:"+k,self.embedded.get(k,self.approved[k]),self.attr.get(k,""))
                    for k in sorted(self.used[page])]
            origin = '(sheet_instances (path "/" (page "1")))' if page=="probe" else ""
            out[page+".kicad_sch"] = (f'(kicad_sch (version 20260306) (generator "sv") '
                f'(uuid "{self.uid("page-"+page)}") (paper "A0") (lib_symbols '
                +"\n".join(libs)+")\n"+"\n".join(items)+origin+")")
        return {k:(v+"\n").encode() for k,v in out.items()}

    def specification(self):
        joined = [sorted(g.split()) for g in self.groups]
        terminals = {row[0] for row in self.anchors if not row[0].startswith("#")}
        for g in joined:
            assert set(g) <= terminals
            terminals -= set(g)
        return dict(self.want, endpoints=sorted(self.anchors),
                    partition=sorted(joined+[[k] for k in terminals]),
                    inputs={k:hash_bytes(v) for k,v in self.files().items()})


def transforms():
    # Local contacts (7,3) facing west and (-2,-5) facing north.
    # Independent paper layout relative to (40,40), with differing X/Y offsets.
    vectors = [
        (0,"",(47,37),(38,45)), (90,"",(37,33),(45,42)),
        (180,"",(33,43),(42,35)), (270,"",(43,47),(35,38)),
        (0,"x",(47,43),(38,35)), (0,"y",(33,37),(42,45)),
        (90,"x",(37,47),(45,38)), (90,"y",(43,33),(35,42)),
        (180,"x",(33,37),(42,45)), (180,"y",(47,43),(38,35)),
        (270,"x",(43,33),(35,42)), (270,"y",(37,47),(45,38))]
    for i,(rot,flip,a,b) in enumerate(vectors):
        c = Case(f"T{i:02}", f"Asymmetric pair {rot} deg mirror {flip or 'none'}",
                 groups=(BOTH,"Z7.2 Z9.1"))
        c.approved["Offset"] = [Pad(x=7,y=3,face=180),Pad("2","OTHER",x=-2,y=-5,face=90)]
        c.put(part="Offset",rotation=rot,flip=flip,anchors={"1":a,"2":b})
        c.put("Z8",a)
        c.put("Z9",b)
        yield c
    for i,(x,y,dx) in enumerate([(-123,-34,0),("50.12345","17.54321",0),(905,701,0),
                                  (40,40,"0.00001"),(40,40,"-0.00002")]):
        c = Case(f"T{i+12}", f"Offset {x},{y} separation {dx} mm", groups=() if dx else (BOTH,),
                 isolation="separate" if dx else "unrestricted")
        c.put(pos=(x,y))
        c.put("Z8",(Decimal(x)+Decimal(dx),y))
        if dx:
            c.constrain(OPEN)
            c.mark((Decimal(x)+Decimal(dx),y))
        yield c

A, B, C, D, J = (40,40), (80,40), (60,20), (60,60), (60,40)


def geometry():
    for key, edges, joins, fault in [
        ("wire",[(A,B)],(BOTH,),""), ("collinear",[(A,J),(J,B)],(BOTH,),""),
        ("t",[(A,J),(J,B),(J,D)],(BOTH+" Z9.1",),""),
        ("cross",[(A,B),(C,D)],(BOTH,"Z9.1 Z10.1"),""),
        ("junction",[(A,B),(C,D)],(BOTH+" Z9.1 Z10.1",),""),
        ("fanout",[(A,B),(A,C),(A,D)],(BOTH+" Z9.1 Z10.1",),""),
        ("unsplit",[(A,B),(D,J)],(BOTH,),"unsupported"),
        ("overlap",[(A,(70,40)),((55,40),B)],(),"unsupported"),
        ("duplicate",[(A,B),(B,A)],(BOTH,),"unsupported"),
        ("zero",[(A,A)],(),"unsupported"),
        ("float",[(C,J)],(),""),
        ("bare_pin",[(A,B)],(BOTH,),"unsupported"),
        ("anchored_cross",[(A,B),(C,D)],(BOTH,"Z9.1 Z10.1"),"unsupported")]:
        c = Case("G_"+key,key+" geometry",fault,groups=joins,xml="explore" if fault else "partition")
        c.put()
        c.put("Z8",B)
        if key in ("cross","junction","anchored_cross","fanout"):
            c.put("Z9",C)
            c.put("Z10",D)
        if key in ("t","unsplit"):
            c.put("Z9",D)
        if key in ("bare_pin","anchored_cross"):
            c.put("Z11",J)
        if key in ("junction","t"):
            c.mark(J,"junction")
        for s,e in edges:
            c.line(s,e)
        yield c
    for key in ["same","interior","conflict","multiple","distinct"]:
        fault = "unsupported" if key=="conflict" else ""
        c = Case("G_"+key,key+" label topology",fault,groups=() if key=="distinct" else (BOTH,),
                 xml="explore" if fault else "partition")
        c.put()
        c.put("Z8",B)
        if key=="interior":
            c.line(A,(70,40))
        if key in ("conflict","multiple"):
            c.line(A,B)
        c.tag("NODE",J if key=="interior" else A)
        c.tag("RETURN" if key in ("conflict","distinct") else "NODE",B)
        yield c


def hierarchy():
    for key in ("down","up","nested","repeated","global","broken","missing","stale","common","distributed"):
        fault = {"broken":"unsupported","missing":"invalid input","stale":"stale evidence"}.get(key,"")
        groups = {"repeated":("Z7.1 Z9.1","Z8.1 Z10.1"),
                  "global":("Z7.1 Z8.1 Z9.1 Z10.1",),"broken":(),"missing":(),
                  "common":(),"distributed":()}.get(key,(BOTH,))
        c = Case("H_"+key,key+" sheet relationship",fault,groups=groups,
                 edit={"missing":"delete child","stale":"change child"}.get(key,""),
                 xml="explore" if key in ("broken","common","missing") else "partition")
        if key in ("repeated","global"):
            c.branch("cell","West",72)
            c.branch("cell","East",108)
            c.put(["Z7","Z8"],page="cell")
            c.put(["Z9","Z10"],B,page="cell")
            c.line(A,B,"cell")
            c.tag("NET_Q",A,"global_label" if key=="global" else "label","cell")
        elif key in ("common","distributed"):
            c.branch("cell","Lower",72)
            c.approved["Split"] = [Pad(),Pad("2","SECOND",unit=2)]
            if key=="common":
                c.approved["Split"].append(Pad("3","SHARED",unit=0,y=10))
            c.put(part="Split")
            c.put(part="Split",unit=2,page="cell")
        else:
            c.branch("cell","Floor",80,port="Q")
            c.put("Z8" if key=="up" else "Z7")
            c.line(A,B)
            c.tag("MISMATCH" if key=="broken" else "Q",A,"hierarchical_label","cell")
            leaf="cell"
            if key=="nested":
                c.line(A,B,"cell")
                c.branch("sub","Basement",80,"cell","INNER")
                c.tag("INNER",A,"hierarchical_label","sub")
                leaf="sub"
            if key!="missing":
                c.put("Z7" if key=="up" else "Z8",page=leaf)
        yield c


def restrictions():
    for key,groups in [("wire",(BOTH,)), ("label",()), ("junction",(BOTH,)),
                       ("coincident",(BOTH,)), ("marker_wire",(BOTH,)), ("nc_type",(BOTH,)),
                       ("stub",()), ("ground",())]:
        c = Case("I_"+key,"Reserved terminal "+key,"forbidden attachment",groups=groups,
                 isolation="violated",policy="deny",target=ONE,
                 xml={"marker_wire":"marker flag lost", "nc_type":"split into singletons"}.get(key,"partition"),
                 erc="no_connect_connected" if key in ("nc_type","marker_wire") else "explore")
        c.constrain(OPEN)
        if key=="nc_type":
            c.approved["Jack"]=[Pad(typ="no_connect")]
        c.put()
        if key in ("label","ground"):
            c.tag("GND" if key=="ground" else "IN_USE")
        elif key=="coincident":
            c.constrain(OPEN,ref="Z8")
            c.put("Z8")
        elif key=="stub":
            c.line(A,J)
        else:
            c.put("Z8",B)
            c.line(A,B)
            if key=="junction":
                c.mark(A,"junction")
            if key=="marker_wire":
                c.mark()
        yield c
    for key,issue in [
            ("active_hidden","hidden"), ("stack","stack"), ("triple","stack"),
            ("gpio","type change"),("missing","missing contact"),("dup","duplicate"),
            ("output","type change"),("alternate","alternate"),("other","library"),
            ("unplaced","unplaced unit"),("rename","name change"),("moved","moved pin")]:
        joins = {"stack":("Z7.1 Z7.2",),"triple":("Z7.1 Z7.2 Z7.3",)}.get(key,())
        c = Case("I_"+key,key+" inventory challenge",issue,groups=joins,
                 xml={"unplaced":"extra unit", "dup":"collapsed duplicate"}.get(key,"partition"))
        pins = [Pad()]
        alt = ""
        spec = {"pins":{}, "library":"QA:Jack"}
        c.rules["symbols"]["Z7"] = spec
        if key in ("stack","triple","missing","dup","unplaced"):
            pins.append(Pad("2","OTHER",x=10,unit=2 if key=="unplaced" else 1))
        if key=="triple":
            pins.append(Pad("3","THIRD",x=20))
        if key=="gpio":
            pins[0]=Pad(name="RESERVED",typ="no_connect")
        if key=="alternate":
            pins[0]=Pad(extra='(alternate "ROLE" output line)')
            alt='(alternate "ROLE")'
        c.approved["Jack"]=pins
        actual=list(pins)
        if key in ("stack","triple"):
            actual=[replace(p,x=0) for p in pins]
        if key=="missing":
            actual.pop()
        if key=="dup":
            actual[1]=replace(actual[1],num="1")
        if key=="active_hidden":
            actual[0]=Pad(typ="output",extra="(hide yes)")
        if key in ("gpio","output"):
            actual[0]=Pad(name="GPIO",typ="output")
        if key=="rename":
            actual[0]=Pad(name="RENAMED")
        if key=="moved":
            actual[0]=Pad(x=1)
        if key=="unplaced":
            spec["units"]=[1,2]
        c.embedded["Jack"]=actual
        c.approved["Clone"]=pins
        c.put(part="Clone" if key=="other" else "Jack",alternate=alt)
        yield c
    c=Case("I_near","Adjacent terminal marked instead of mandatory pin","mandatory open",
           isolation="separate",policy="deny",target=ONE)
    c.put()
    c.put("Z8",("40.00001",40))
    c.mark(("40.00001",40))
    c.constrain("MUST_CONNECT")
    yield c

def networks():
    for key,rule,diag in [
        ("signal","MUST_CONNECT",""), ("mandatory_nc","MUST_CONNECT","mandatory marker"),
        ("rail","MUST_CONNECT_SUPPLY",""), ("return","MUST_CONNECT_GROUND",""),
        ("crossed","MUST_CONNECT_SUPPLY","domain"),("supply_nc","MUST_CONNECT_SUPPLY","mandatory marker"),
        ("gnd_nc","MUST_CONNECT_GROUND","mandatory marker"),
        ("conditional","CONDITIONAL_CONNECTION","unresolved"),("software","FIRMWARE_DEPENDENT","unresolved"),
        ("mode","MODE_DEPENDENT","unresolved"),("internal","INTERNAL_CONNECTION","unresolved"),
        ("optional","OPTIONAL_CONNECTION",""),("review","REVIEW_HOLD","hold"),
        ("blocked","ELECTRICAL_BLOCKED","hold"),("unused",OPEN,""),("driver","","driver"),
        ("driver_dnp","MUST_CONNECT","mandatory open")]:
        wired=key not in ("unused","optional") and not key.endswith("_nc")
        c=Case("P_"+key,rule+" "+key,diag,groups=(BOTH,) if wired else (),
               isolation="separate" if not wired else "unrestricted",target=ONE,
               policy="hold" if diag=="unresolved" else "deny" if diag else "clear")
        options={}
        if rule.endswith(("GROUND","SUPPLY")):
            options["destination"]="GND" if rule.endswith("GROUND") else "V_A"
        if key=="driver":
            options["forbid_drive"]=True
        c.constrain(rule,**options)
        c.put()
        if wired:
            c.approved["Feed"]=[Pad(typ="output" if key=="driver" else "passive")]
            c.put("Z8",B,"Feed",dnp=key=="driver_dnp")
            c.line(A,B)
            if options.get("destination"):
                c.tag("GND" if key=="crossed" else options["destination"],B)
        else:
            c.mark()
        yield c
    for key,fault in [("valid",""),("value","resistance"), ("absent","missing resistor"),
                      ("wrong","destination"), ("bypass","bypass"), ("branch","bypass"),
                      ("series","destination"), ("notation","resistance"),("anonymous","destination"),
                      ("floating","destination"), ("bare_label","destination"),("dnp","missing resistor"),
                      ("junction_stub","bypass"),("dnp_return","destination")]:
        groups=["Z7.1 R4.1","R4.2 Z8.1"]
        if key=="absent":
            groups=[BOTH]
        if key=="bypass":
            groups=["Z7.1 R4.1 R4.2 Z8.1"]
        if key=="branch":
            groups[0]+=" Z9.1"
        if key=="series":
            groups[1:]=["R4.2 R5.1","R5.2 Z8.1"]
        if key in ("floating","bare_label"):
            groups.pop()
        c=Case("R_"+key,"Dedicated fitted zero-ohm return "+key,fault,groups=groups,
               target=ONE,policy="deny" if fault else "clear")
        c.constrain("MUST_CONNECT_THROUGH_COMPONENT",destination="GND")
        c.approved["Link"]=[Pad(),Pad("2","B",x=10,face=180)]
        c.put()
        if key=="absent":
            c.line(A,B)
        else:
            c.put("R4",(50,40),"Link",value={"value":"1R0","notation":"0?"}.get(key,"0.00R"),dnp=key=="dnp")
            c.line(A,(50,40))
            if key=="series":
                c.put("R5",J,"Link",value="2k")
                c.line((70,40),B)
            elif key!="bare_label":
                c.line(J,B)
            if key=="bypass":
                c.line((50,40),J)
            if key in ("branch","junction_stub"):
                c.line(A,(40,60))
                if key=="branch":
                    c.put("Z9",(40,60))
        if key not in ("floating","bare_label"):
            c.put("Z8",B,dnp=key=="dnp_return")
        if key!="anonymous":
            c.tag("GND" if key!="wrong" else "V_A",J if key=="bare_label" else B)
        yield c


def evidence():
    for key,diag in [
        ("severity","configuration"),("exclude","configuration"),("config","stale evidence"),
        ("embedded","stale evidence"),("xml","stale evidence"),("erc","stale evidence"),
        ("marker","xml discrepancy"),("identity","xml discrepancy"),("lost","xml discrepancy"),
        ("value","xml discrepancy"),("wrong_sheet","xml discrepancy"),("stale_lib","stale evidence")]:
        pair=key in ("lost","identity","value","wrong_sheet")
        c=Case("E_"+key,"Native provenance "+key,diag,groups=(BOTH,) if pair else (),
               edit=key if key not in ("severity","exclude") else "",
               erc="pin_not_connected" if key in ("severity","exclude") else "clean",
               xml="partition" if diag!="xml discrepancy" else "inconsistent supplied export")
        c.put()
        if pair:
            c.put("Z8",B)
            c.line(A,B)
        elif key=="severity":
            c.project={"erc":{"rule_severities":{"pin_not_connected":"warning"}}}
        elif key=="exclude":
            entry="|".join(["pin_not_connected","4000000","4000000",c.last_pin]+["00000000-0000-0000-0000-000000000000"]*3)
            c.project={"erc":{"erc_exclusions":[entry]}}
        else:
            c.mark()
        yield c


def boundaries():
    for key in ("bus","alias","entry","hidden_supply","global_supply","local_supply","inherit",
                "style","text","field","wire_field","lib_field","dynamic_power"):
        power=key in ("global_supply","local_supply","dynamic_power")
        c=Case("U_"+key,"Scope boundary "+key,"" if key=="global_supply" else "unsupported",
               xml="partition" if key=="global_supply" else "explore",
               groups=(BOTH,) if power or key=="wire_field" else ())
        if key=="hidden_supply":
            c.approved["Jack"]=[Pad(typ="power_in",extra="(hide yes)")]
        if key=="inherit":
            c.approved["Base"]=[Pad()]
            c.attr["Jack"]='(extends "Base")'
        if key=="style":
            c.approved["Jack"].append(Pad(style=2,x=12))
        if key=="lib_field":
            c.attr["Jack"]="(future_power_alias yes)"
        c.put(extra="(drive_override yes)" if key=="field" else "")
        if key=="bus":
            c.line(A,B,kind="bus")
            c.tag("LANE[0..3]")
        if key=="entry":
            c.add(f'(bus_entry (at 40 40) (size 3 3) (uuid "{c.token()}"))')
        if key=="alias":
            c.add('(bus_alias "SUB" (members "A" "B"))')
        if key=="text":
            c.tag("${PROJECTNAME}")
        if key=="wire_field":
            c.put("Z8",B)
            c.add(f'(wire (pts (xy 40 40) (xy 80 40)) (future_mode virtual) (uuid "{c.token()}"))')
        if power:
            c.approved["Source"]=[Pad(name="SYN",typ="power_in")]
            c.attr["Source"]="(power local)" if key=="local_supply" else "(power)"
            c.put("Z8",B)
            for i,p in enumerate((A,B)):
                c.put("#PWR0"+str(i+1),p,"Source",value="${PROJECTNAME}" if key=="dynamic_power" else "SYN")
        yield c

def scale_pads():
    # Row-major synthetic inventory. A small subset of returns is also held.
    rows=[]
    for unit in range(1,31):
        for slot in range(24 if unit<=8 or unit==30 else 23):
            n=len(rows)+1
            if n<=186:
                name=f"PAIR{(n+1)//2:03}"+("_P" if n%2 else "_N")
            elif n<=431:
                name=f"RET{n-186:03}"
            else:
                name=f"AUX{n-431:03}"
            rows.append(Pad(f"K{n:03}",name,"input" if n<=186 else "passive",
                            unit, x=8 if slot%2 else -8,y=-3*(slot//2),face=180 if slot%2 else 0))
    assert len(rows)==699
    return rows


def large():
    for key,n,diag in [("base",0,""),("conceal",11,"hidden"),("duplicate",144,"duplicate"),
                       ("transfer",257,"ownership"),("type",374,"type change"),
                       ("attach",468,"forbidden attachment"),("stack",558,"stack"),
                       ("label",649,"forbidden attachment"),("last",699,"missing contact")]:
        pads=scale_pads()
        target="Z7."+pads[n-1].num if n else ""
        c=Case("L_"+key,"699 terminal assembly "+key,diag,target=target,
               policy="deny" if n>=421 and key in ("attach","label","last") else "clear",
               isolation="violated" if key in ("attach","label","stack") else "separate",
               groups=("Z7.K557 Z7.K558",) if key=="stack" else (),
               xml="collapsed duplicate" if key=="duplicate" else "partition")
        c.approved["Array"]=pads
        c.rules["symbols"]["Z7"]={"library":"QA:Array","units":list(range(1,31)),"pins":{}}
        for p in pads[420:]:
            c.constrain(OPEN,n=p.num)
        changed=list(pads)
        if n:
            old=pads[n-1]
            change={"conceal":dict(extra="(hide yes)"), "duplicate":dict(num=pads[n-2].num),
                    "transfer":dict(unit=old.unit+1,x=17),"type":dict(typ="output"),
                    "stack":dict(x=pads[n-2].x,y=pads[n-2].y)}.get(key,{})
            changed[n-1]=replace(old,**change)
            if key=="last":
                changed.pop()
        c.embedded["Array"]=changed
        for u in range(1,31):
            x,y=60+120*((u-1)%6),45+95*((u-1)//6)
            c.put(part="Array",unit=u,pos=(x,y))
            for p in changed:
                if p.unit!=u:
                    continue
                pos=(x+p.x,y-p.y)
                if p.num==target[3:] and key=="attach":
                    c.line(pos,(pos[0]+4,pos[1]))
                elif p.num==target[3:] and key=="label":
                    c.tag("NOT_ALLOWED",pos)
                else:
                    c.mark(pos)
        yield c


def cases():
    for section in (transforms,geometry,hierarchy,restrictions,networks,evidence,boundaries,large):
        yield from section()


def freeze():
    specs=[c.specification() for c in cases()]
    assert len(specs)==len({s["id"] for s in specs})
    header=dict(baseline="d1d1a337790e8afb215a5d7fc122393bff85b7c4",version="10.0.9",
                generator=hash_bytes(Path(__file__).read_bytes()),
                endpoint_columns=["ref.pin","unit","instance","x_10nm","y_10nm"],
                contract="Partition lists populated physical terminals once, excluding virtual power. "
                         "Duplicate numbers retain all endpoint occurrences. Unsupported topology is provisional. "
                         "Valid requires clean source, invalid requires specified diagnostic, indeterminate requires hold. "
                         "Evidence challenges use the combined report. Score native XML and ERC separately. "
                         "Explore means no native oracle. Unspecified branches on a dedicated strap are forbidden.",
                scale=[[p.num,p.unit,p.name,p.typ,p.num>="K421"] for p in scale_pads()])
    return (encode(header)[:-1]+',"cases":[\n'+",\n".join(map(encode,specs))+"]}\n").encode()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze",action="store_true")
    options=parser.parse_args()
    output=freeze()
    if options.freeze:
        with MANIFEST.open("xb") as file:
            file.write(output)
    if output!=MANIFEST.read_bytes():
        raise SystemExit("Frozen specification has changed")
    print(hash_bytes(output),len(json.loads(output)["cases"]))
