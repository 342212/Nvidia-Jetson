"""KiCad 10.0.9 capture and audit for a fresh private C02-B run."""
import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
from decimal import Decimal
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

import fitz

from check_orin_private_preview import captions, endpoint, flag, geometry, inspect, labels, preflight, uid
from check_preview_containment import hashfile, suffix
from kicad_source.erc_evidence import ERC, XML, fingerprint, profile
from kicad_source.reconcile import verify
from verify_orin_preview_manifest import checked_file, encode, private, require, PINNED
import orin_preview_profile as spec

PDF = spec.STEM+".pdf"
SVG = [f"units/{spec.PART}_unit{i}.svg" for i in range(1,31)]
ART = ["erc.json","net.xml","bom.csv",PDF,*SVG]
COMMANDS = [[*ERC,spec.SHEET],[*XML,spec.SHEET],["sch","export","bom","-o","bom.csv",spec.SHEET],
            ["sch","export","pdf","-e","--exclude-pdf-property-popups","-o",PDF,spec.SHEET],
            ["sym","export","svg","-s",spec.PART,"-o","units",spec.LIBRARY]]


def pins(units):
    return {p["id"]:(u,p) for u in units for p in u["pins"]}


def policy(units):
    # Inspection only. The authoritative production obligations remain in the private manifest.
    rules = {n:dict(type=p["type"],rules=["NO_RELEASE","MUST_REMAIN_UNCONNECTED"])
             for n,(_,p) in pins(units).items()}
    return {"symbols":{"U1":{"library":spec.IDENTITY, "units":list(range(1,31)), "pins":rules}}}


def capture(folder, units, destination):
    initial = inspect(folder,units)
    out = private(destination,"evidence",new=True)
    (out/"units").mkdir()
    (out/"policy.json").write_bytes(encode(policy(units)))
    run = dict(time=datetime.now(timezone.utc).isoformat(),root=spec.SHEET,project=spec.PROJECT,
               configuration={},config_sha256=fingerprint({}),report_format="json",manifest=PINNED,
               inputs={**initial,"policy.json":hashfile(out/"policy.json")})
    with TemporaryDirectory(dir=out) as temp:
        tmp = Path(temp)
        for n in spec.NATIVE:
            shutil.copyfile(Path(folder)/n,tmp/n)
        cfg = tmp/"config/kicad/10.0"
        cfg.mkdir(parents=True)
        (cfg/"sym-lib-table").write_text("(sym_lib_table (version 7))\n")
        env = dict(os.environ,LC_ALL="C",XDG_CONFIG_HOME=str(tmp/"config"),XDG_CACHE_HOME=str(tmp/"cache"),TMPDIR=temp)
        run["version"] = subprocess.check_output(["kicad-cli","version"],text=True,env=env).strip()
        require(run["version"]=="10.0.9","KiCad version")
        calls = []
        for i,args in enumerate(COMMANDS):
            cmd = ["kicad-cli",*args]
            r = subprocess.run(cmd,cwd=tmp,env=env,capture_output=True,text=True,timeout=150)
            calls.append(dict(argv=cmd,exit=r.returncode))
            require(r.returncode==(5 if i==0 else 0),str(cmd)+r.stderr[:250])
        require(all(hashfile(tmp/n)==sig for n,sig in initial.items()),"KiCad changed inputs")
        for name in ART:
            shutil.copyfile(tmp/name,out/name)
    run.update(commands=calls[:2],exports=calls[2:],hashes={n:hashfile(out/n) for n in ART},
               netlist_sha256=hashfile(out/"net.xml"),report_sha256=hashfile(out/"erc.json"),
               **profile(json.loads((out/"erc.json").read_bytes())))
    (out/"capture.json").write_bytes(encode(run))
    return out


def expected_erc(units):
    expected = set()
    for n,(_,p) in pins(units).items():
        if p["type"] != "no_connect":
            expected.add((uid(n),"pin_not_connected"))
        if p["type"] in ("input","power_in"):
            expected.add((uid(n),"pin_not_driven" if p["type"]=="input" else "power_pin_not_driven"))
    return expected


def diagnostics(units,out):
    report = json.loads((out/"erc.json").read_bytes())
    require(report["source"]==spec.SHEET and report["coordinate_units"]=="mm" and len(report["sheets"])==1
            and report["sheets"][0]["uuid_path"]=="/"+uid("root"), "ERC source")
    identities = {uid(n):(u,p) for n,(u,p) in pins(units).items()}
    expected = expected_erc(units)
    ledger = []
    for index,v in enumerate(report["sheets"][0]["violations"],1):
        require(len(v["items"])==1 and v["severity"]=="error" and not v.get("excluded"), "ERC scope")
        item = v["items"][0]
        key = item["uuid"],v["type"]
        require(key in expected, f"Unexpected ERC {index} {key}")
        expected.remove(key)
        u,p = identities[key[0]]
        pos = tuple(Decimal(str(item["pos"][k])) for k in "xy")
        require(pos==endpoint(u,p) and item["description"].startswith(f'Symbol U1 Pin {p["id"]} [{p["name"]},'),
                f'ERC mismatch {index} {p["id"]}')
        ledger.append(dict(ordinal=index,contact=p["id"],unit=u["ref"],uuid=key[0],rule=key[1],
                           severity=v["severity"],x=str(pos[0]),y=str(pos[1]),release="DENIED",
                           disposition="EXPECTED_ISOLATED_PREVIEW"))
    require(not expected, "Missing expected ERC violations")
    return ledger


def exports(units,out):
    with (out/"bom.csv").open() as f:
        require(list(csv.reader(f))==[["Refs","Value","Footprint","Qty","DNP"]], "BOM leakage")
    xml = ET.parse(out/"net.xml")
    parts = xml.findall("components/comp")
    require(len(parts)==1 and parts[0].get("ref")=="U1", "Multiple components")
    part = parts[0]
    require(part.findtext("value")==spec.VALUE and not part.findtext("footprint") and
            not part.findtext("fields/field[@name='Footprint']") and
            {"exclude_from_board","exclude_from_bom"} <= {x.get("name") for x in part.findall("property")},
            "PCB/BOM association")
    require(Counter(part.findtext("tstamps").split()) == Counter(uid(i) for i in range(1,31)), "UUID inventory")
    require(len(part.findall("units/unit"))==30,"XML units")
    for u in units:
        parts = part.findall(f"units/unit[@name='{suffix(u['unit'])}']")
        require(len(parts)==1 and Counter(p.get("num") for p in parts[0].findall("pins/pin"))==
                Counter(p["id"] for p in u["pins"]), "Unit assignment "+u["ref"])
    missing = pins(units)
    for net in xml.findall("nets/net"):
        nodes = net.findall("node")
        require(len(nodes)==1 and nodes[0].get("ref")=="U1", "Non-singleton or foreign node")
        node = nodes[0]
        n = node.get("pin")
        require(n in missing, "Unexpected or duplicated position")
        _,p = missing.pop(n)
        require(node.get("pintype")==p["type"] and node.get("pinfunction")==p["name"]+"_"+n,
                "XML type or name "+n)
    require(not missing, "Lost XML membership")


def area(u, margin=2):
    _,x,y,h = geometry(u)
    return fitz.Rect(*[n*1.27*72/25.4 for n in (x-46-margin,y-margin,x+46+margin,y+h+margin)])


def graphics(units,out):
    pt = 72/25.4
    with fitz.open(out/PDF) as doc:
        require(len(doc)==1, "Page count")
        page = doc[0]
        require(abs(page.rect.width/pt-841)<0.1 and abs(page.rect.height/pt-594)<0.1, "Page size")
        words = page.get_text("words")
        page_rect = page.rect
    regions = []
    checks = []
    for u in units:
        ref = u["ref"]
        rect = area(u)
        require(rect in page_rect and all(not rect.intersects(prev) for prev in regions), ref+" region")
        regions.append(rect)
        expected = labels(u)
        local = [w for w in words if fitz.Rect(w[:4]) in rect]
        for p in u["pins"]:
            expected.extend((p["id"],p["name"],flag(p)[0]))
            x,y = map(float,endpoint(u,p))
            s = 1 if p["side"]=="left" else -1
            for text,low,high,dy in [(p["id"],0,5.1,-1.05),(p["name"],5,36,0)]:
                hits = [w for w in local if w[4]==text and
                        low < ((w[0]+w[2])/(2*pt)-x)*s < high and abs((w[1]+w[3])/(2*pt)-y-dy)<.35]
                require(len(hits)==1,ref+" misplaced label "+p["id"]+" "+text)
        require(Counter(w[4] for w in local)==Counter(" ".join(expected).split()),ref+" PDF text")
        for i,w in enumerate(local):
            require(not any(fitz.Rect(w[:4]).intersects(fitz.Rect(t[:4])) for t in local[:i]),
                    ref+" text overlap "+w[4])
        svg = ET.parse(out/SVG[u["unit"]-1])
        visible = [g.text for g in svg.findall(".//{*}g[@class='stroked-text']/{*}desc")]
        require(Counter(visible)==Counter(expected), ref+" missing SVG stroke label")
        _,_,width,height = map(float,svg.getroot().get("viewBox").split())
        for t in svg.findall(".//{*}text"):
            x,y,length,size = [float(t.get(k)) for k in ("x","y","textLength","font-size")]
            left = x-length*{"start":0,"end":1,"middle":0.5}[t.get("text-anchor")]
            require(left>=0 and left+length<width and y-size>=0 and y<height,ref+" clipped SVG")
        checks.append(dict(unit=ref,contacts=len(u["pins"]),pdf_words=len(local),svg_labels=len(visible),
                           height_mm=round(geometry(u)[3]*1.27,2),width_mm=106.68,overlaps=0,clipped=0))
    outside = [w for w in words if not any(fitz.Rect(w[:4]) in rect for rect in regions)]
    require(Counter(w[4] for w in outside)==Counter(" ".join(t for t,_,_ in captions()).split()),"Page captions")
    return checks


def audit(folder, units, evidence):
    source = Path(folder)
    sig = inspect(folder,units)
    out = private(evidence,"evidence")
    files = set(ART+["policy.json","capture.json"])
    require({p.relative_to(out).as_posix() for p in out.rglob("*")}==files|{"units"} and
            not (out/"units").is_symlink(), "Evidence inventory")
    for name in files:
        checked_file(out/name)
    run = json.loads((out/"capture.json").read_bytes())
    require(run["manifest"]==PINNED and run["inputs"]=={**sig,"policy.json":hashfile(out/"policy.json")}
            and (out/"policy.json").read_bytes()==encode(policy(units)), "Evidence inputs")
    require(run["commands"]+run["exports"]==[dict(argv=["kicad-cli",*cmd],exit=5 if i==0 else 0)
            for i,cmd in enumerate(COMMANDS)] and run["hashes"]=={n:hashfile(out/n) for n in ART},
            "Changed command or export")
    ledger = diagnostics(units,out)
    exports(units,out)
    visual = graphics(units,out)
    result = verify(source/spec.SHEET,source/spec.PROJECT,{spec.NICK:source/spec.LIBRARY},
                    out/"policy.json",out/"net.xml",out/"erc.json",out/"capture.json",strict=True)
    require(result["classifications"]==["REVIEW_REQUIRED"] and not result["findings"] and result["exit"]==1,
            "Strict verifier "+str(result["findings"][:2]))
    require(len(result["nets"])==len(result["objects"])==699, "Source connectivity")
    remaining = pins(units)
    for obj in result["objects"]:
        u,p = remaining.pop(obj["number"])
        require(obj["kind"]=="pin" and not any(obj[k] for k in ("hidden","attached","markers","power"))
                and obj["uuid"]==uid(p["id"]) and obj["unit"]==u["unit"]
                and tuple(Decimal(k)/100000 for k in obj["xy"])==endpoint(u,p), "Source pin "+p["id"])
    require(not remaining,"Incomplete source audit")
    summary = dict(profile="C02-B.1",manifest=PINNED,native=sig,capture=hashfile(out/"capture.json"),
                   contacts=699,units=30,pairs=93,ground_banks=[49]*5,restricted=279,quarantine=55,
                   representation=Counter(p["type"] for _,p in pins(units).values()),
                   singleton_nets=699,connections=0,footprint=None,board_excluded=True,bom_entries=0,
                   erc=Counter(r["rule"] for r in ledger),erc_errors=len(ledger),erc_exit=5,excluded=0,
                   source_exit=1,source_status="REVIEW_REQUIRED",source_findings=0,
                   contained=True,electrical_release=False)
    return summary,ledger,visual


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("manifest")
    cli.add_argument("native")
    cli.add_argument("evidence")
    cli.add_argument("--capture",action="store_true")
    args = cli.parse_args()
    units = preflight(args.manifest)
    if args.capture:
        capture(args.native,units,args.evidence)
    print(json.dumps(audit(args.native,units,args.evidence)[0],indent=2))
