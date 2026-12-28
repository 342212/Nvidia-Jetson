"""Capture native evidence from a copy, then independently compare to the reviewed inventory."""
from collections import Counter
import csv
from datetime import datetime, timezone
from decimal import Decimal
import json
import os
from pathlib import Path
from shutil import copyfile
import subprocess
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

import fitz

from check_preview_containment import (ARCH, CONTRACT, ITEM, LIB, SCH, FULL, approved, hashfile,
                                       identifier, unit_title, origin, role, suffix)
from kicad_source.erc_evidence import ERC, XML, profile, fingerprint
from kicad_source.reconcile import verify

COMMANDS = [[*ERC,SCH],[*XML,SCH],["sch","export","bom","-o","bom.csv",SCH],
            ["sch","export","pdf","-e","--exclude-pdf-property-popups","-o","Preview.pdf",SCH],
            ["sym","export","svg","-s",ITEM,"-o","units",LIB]]
OUTPUTS = ["erc.json","net.xml","bom.csv","Preview.pdf"]+[f"units/{ITEM}_unit{i}.svg" for i in range(1,31)]


def policy(a):
    pins={p["id"]:{"type":p["type"],"rules":["MUST_REMAIN_UNCONNECTED"]} for p in a.endpoints.values()}
    return {"symbols":{"ZP1":{"library":FULL,"units":list(range(1,31)),"pins":pins}}}


def capture_run(a,out):
    out.mkdir(mode=0o700)
    (out/"units").mkdir()
    run = dict(time=datetime.now(timezone.utc).isoformat(),root=SCH,project="Preview.kicad_pro",
               configuration={},config_sha256=fingerprint({}),report_format="json",
               inventory=CONTRACT["inventory_sha256"],allowlist=hashfile(ARCH/"allowlist.json"))
    (out/"policy.json").write_text(json.dumps(policy(a),sort_keys=True))
    run["inputs"]=dict(a.inputs,**{"policy.json":hashfile(out/"policy.json")})
    with TemporaryDirectory(dir=out) as folder:
        d=Path(folder)
        for name in a.inputs:
            copyfile(a.d/name,d/name)
        cfg=d/"config"/"kicad"/"10.0"
        cfg.mkdir(parents=True)
        (cfg/"sym-lib-table").write_text("(sym_lib_table (version 7))\n")
        env=dict(os.environ,LC_ALL="C",XDG_CONFIG_HOME=str(d/"config"),XDG_CACHE_HOME=str(d/"cache"),TMPDIR=folder)
        run["version"]=subprocess.check_output(["kicad-cli","version"],text=True,env=env).strip()
        a.require(run["version"]=="10.0.9","EVIDENCE","Wrong native tool")
        calls=[]
        for i,args in enumerate(COMMANDS):
            cmd=["kicad-cli",*args]
            result=subprocess.run(cmd,cwd=d,env=env,timeout=120,capture_output=True,text=True)
            calls.append(dict(argv=cmd,exit=result.returncode))
            a.require(result.returncode==(5 if i==0 else 0),"EVIDENCE",str(cmd)+result.stderr[:200])
        a.require(all(hashfile(d/n)==h for n,h in a.inputs.items()),"EVIDENCE","Changed source during capture")
        for name in OUTPUTS:
            copyfile(d/name,out/name)
    run.update(commands=calls[:2],exports=calls[2:],hashes={n:hashfile(out/n) for n in OUTPUTS},
               netlist_sha256=hashfile(out/"net.xml"),report_sha256=hashfile(out/"erc.json"),
               **profile(json.loads((out/"erc.json").read_text())))
    (out/"capture.json").write_text(json.dumps(run,indent=2,sort_keys=True)+"\n")


def check_erc(a,out):
    a.context("erc.json","ERC profile")
    a.current="ERC"
    doc=json.loads((out/"erc.json").read_text())
    a.require(doc["source"]==SCH and doc["coordinate_units"]=="mm" and len(doc["sheets"])==1
              and doc["sheets"][0]["uuid_path"]=="/"+identifier("root"),"ERC","Report identity")
    expected={(uid,"pin_not_connected") for uid in a.endpoints}
    expected.update((uid,"pin_not_driven") for uid,p in a.endpoints.items() if p["type"]=="input")
    rows=[]
    for k,event in enumerate(doc["sheets"][0]["violations"],1):
        a.require(len(event["items"])==1,"ERC","Unexpected related object")
        item=event["items"][0]
        uid=item["uuid"]
        pin=a.endpoints.get(uid,{})
        a.context("erc.json",uid,pin.get("unit"),pin.get("id"))
        key=uid,event["type"]
        a.require(key in expected and not event.get("excluded") and event["severity"]=="error",
                  "ERC","Unexpected, repeated or excluded violation")
        expected.remove(key)
        pos=tuple(Decimal(str(item["pos"][axis])) for axis in "xy")
        a.require(pos==pin["xy"] and item["description"].startswith(
            f'Symbol ZP1 Pin {pin["id"]} [{pin["name"]},'),"ERC","Terminal identity or coordinate mismatch")
        rows.append(dict(ordinal=k,unit=pin["unit"],contact=pin["id"],uuid=uid,
                         x_mm=str(pos[0]),y_mm=str(pos[1]),type=event["type"],severity="error",
                         disposition="EXPECTED_ISOLATED_OPEN" if key[1]=="pin_not_connected"
                         else "EXPECTED_UNDRIVEN_INPUT",electrical_release="DENIED"))
    a.require(not expected,"ERC","Missing expected open-pin evidence")
    a.summary["erc"]=dict(entries=len(rows),counts=Counter(row["type"] for row in rows),
                          excluded=0,clean=False)
    a.rules["ERC"]="PASS"
    return rows


def check_exports(a,out):
    a.context("bom.csv","default BOM")
    a.current="BOM"
    with (out/"bom.csv").open() as fp:
        a.require(list(csv.reader(fp))==[["Refs","Value","Footprint","Qty","DNP"]],"BOM","Not header only")
    a.rules["BOM"]="PASS"
    a.context("net.xml","ZP1")
    a.current="XML"
    doc=ET.parse(out/"net.xml")
    parts=doc.findall("components/comp")
    a.require(len(parts)==1 and parts[0].get("ref")=="ZP1","XML","Component inventory")
    part=parts[0]
    props={v.get("name") for v in part.findall("property")}
    a.require({"exclude_from_bom","exclude_from_board"}<=props and not part.findtext("footprint")
              and not part.findtext("fields/field[@name='Footprint']"),"XML","Manufacturing exclusion missing")
    a.require(Counter(part.findtext("tstamps").split())==Counter(identifier(i) for i in range(1,31))
              and len(part.findall("units/unit"))==30,"XML","Unit coverage")
    exported=part.findall("units/unit")
    remaining=set()
    for unit in a.units:
        index=unit["unit"]
        matches=[u for u in exported if u.get("name")==suffix(index)]
        a.context("net.xml","ZP1"+suffix(index),index)
        a.require(len(matches)==1,"XML","Missing or duplicate unit")
        actual=Counter(pin.get("num") for pin in matches[0].findall("pins/pin"))
        a.require(actual==Counter(p["id"] for p in unit["pins"]),"XML","Incorrect unit ownership")
        remaining.update(actual)
    nets=doc.findall("nets/net")
    a.require(len(nets)==699 and all(len(g.findall("node"))==1 for g in nets),"XML","Not 699 singleton nets")
    for g in nets:
        n=g.find("node")
        pin=a.endpoints.get(identifier(n.get("pin")))
        a.context("net.xml",g.get("name"),pin and pin["unit"],n.get("pin"))
        a.require(n.get("ref")=="ZP1" and n.get("pin") in remaining,"XML","Duplicate or foreign pin")
        remaining.remove(n.get("pin"))
        a.require(pin and n.get("pintype")==pin["type"] and n.get("pinfunction")==pin["name"]+"_"+pin["id"],
                  "XML","Terminal mismatch")
    a.require(not remaining,"XML","Missing terminal")
    a.rules["XML"]="PASS"
    a.summary["exports"]=dict(bom_rows=0,board_excluded=True,singletons=len(nets),footprint=None)


def graphical(a,out):
    a.current="PDF"
    a.context("Preview.pdf","page")
    doc=fitz.open(out/"Preview.pdf")
    a.require(len(doc)==1,"PDF","Single sheet required")
    page=doc[0]
    pt=72/25.4
    a.require(abs(page.rect.width/pt-841)<1 and abs(page.rect.height/pt-594)<1,"PDF","Page size")
    for u in a.units:
        i=u["unit"]
        x,y=[v*1.27 for v in origin(i)]
        rect=fitz.Rect(*[v*pt for v in (x-54,y-48,x+54,y+48)])
        a.context("Preview.pdf","unit title and labels",i)
        expected=CONTRACT["warnings"]+[unit_title(u)]
        for p in u["pins"]:
            expected.extend([p["id"],p["name"],role(p)])
        words=page.get_text("words",clip=rect)
        a.require(rect in page.rect and Counter(w[4] for w in words)==Counter(" ".join(expected).split()),
                  "PDF","Clipped or unexpected word inventory")
        for j,w in enumerate(words):
            box=fitz.Rect(w[:4])
            a.require(box in rect and not any(box.intersects(fitz.Rect(t[:4])) for t in words[:j]),
                      "PDF","Overlapping text "+w[4])
        fname=f"units/{ITEM}_unit{i}.svg"
        a.context(fname,"stroked labels",i)
        svg=ET.parse(out/fname)
        descriptions=[n.text for n in svg.findall(".//{*}g[@class='stroked-text']/{*}desc")]
        a.require(Counter(descriptions)==Counter(expected),"SVG","Incomplete unit text")
        extent=list(map(float,svg.getroot().get("viewBox").split()))
        for t in svg.findall(".//{*}text"):
            px,py,length,size=[float(t.get(k)) for k in ("x","y","textLength","font-size")]
            left=px-length*{"start":0,"end":1,"middle":0.5}[t.get("text-anchor")]
            a.require(left>=0 and left+length<extent[2] and py-size>=0 and py<extent[3],
                      "SVG","Clipped label "+str(t.text))
    a.rules.update(PDF="PASS",SVG="PASS")
    a.summary["exports"].update(svg_units=30,pdf_units=30)


def qualify(a,raw,capture):
    out=Path(raw)
    a.context(raw,"evidence")
    a.require(approved(raw,True),"PATH","Unapproved evidence location")
    a.current="EVIDENCE"
    if capture:
        capture_run(a,out)
    names=set(OUTPUTS)|{"capture.json","policy.json"}
    a.require(not any(p.is_symlink() for p in out.rglob("*")) and
              {p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}==names
              and all((out/n).stat().st_nlink==1 for n in names),"EVIDENCE","Evidence file set")
    run=json.loads((out/"capture.json").read_text())
    for filename,signature in a.inputs.items():
        a.context(filename,"capture.json input hash")
        a.require(run["inputs"].get(filename)==signature,"EVIDENCE","Input drift")
    a.context("capture.json","capture metadata")
    a.require(run["inventory"]==CONTRACT["inventory_sha256"] and run["allowlist"]==hashfile(ARCH/"allowlist.json")
              and run["inputs"]==dict(a.inputs,**{"policy.json":hashfile(out/"policy.json")})
              and json.loads((out/"policy.json").read_bytes())==policy(a),"EVIDENCE","Input changed")
    a.require(run["version"]==CONTRACT["versions"]["cli"],"EVIDENCE","Wrong capture version")
    a.require(run["commands"]+run["exports"]==[dict(argv=["kicad-cli",*cmd],exit=5 if i==0 else 0)
              for i,cmd in enumerate(COMMANDS)],"EVIDENCE","Unreviewed command")
    for name in OUTPUTS:
        a.context(name,"SHA-256")
        a.require(hashfile(out/name)==run["hashes"][name],"EVIDENCE","Changed output")
    a.rules["EVIDENCE"]="PASS"
    a.summary["capture_sha256"]=hashfile(out/"capture.json")
    check_exports(a,out)
    a.dispositions=check_erc(a,out)
    graphical(a,out)
    a.context(SCH,"C02-S verification")
    a.current="SOURCE"
    report=verify(a.d/SCH,a.d/"Preview.kicad_pro",{"InspectionOnly":a.d/LIB},out/"policy.json",
                  out/"net.xml",out/"erc.json",out/"capture.json",strict=True)
    contacts=[p for p in report["objects"] if p["kind"]=="pin"]
    a.require(not report["findings"] and report["exit"]==1 and report["classifications"]==["REVIEW_REQUIRED"]
              and len(report["nets"])==len(contacts)==len(report["objects"])==699
              and all(not p["attached"] and not p["markers"] and not p["hidden"] and
                      tuple(Decimal(z)/100000 for z in p["xy"])==a.endpoints[p["uuid"]]["xy"] for p in contacts),
              "SOURCE",str(report["findings"][:2]) or "Unexpected strict assessment")
    a.summary["source"]=dict(strict_exit=1,findings=0,connections=0,isolated=699,
                             classes=report["classifications"],electrically_qualified=False)
    a.rules["SOURCE"]="PASS"
