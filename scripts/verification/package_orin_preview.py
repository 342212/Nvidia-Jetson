"""Publish one private, checksummed kit and re-export it after fresh extraction."""
import argparse
import csv
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import uuid
import zipfile
import fitz

from check_orin_private_preview import endpoint, flag, preflight
from orin_native_evidence import ART, PDF, SVG, area, audit, capture, pins
from verify_orin_preview_manifest import PINNED, guard, hashfile, load, private, require
import orin_preview_profile as spec

CROPS = {1:"Main-Power", 2:"Ground-1", 12:"UPHY", 17:"MIPI-CSI", 19:"Display",
         22:"UART", 11:"Reserved", 8:"Critical", 15:"Clocks", 7:"Standby", 10:"Exceptions"}
ARCHIVE = spec.STEM+"-C02-C.1.zip"
UNIT_ARCHIVE = "ORION-AGX-Orin-Units.zip"


def write_json(path,value):
    path.write_text(json.dumps(value,sort_keys=True,indent=2)+"\n")


def table(path,records):
    with path.open("x",newline="") as fp:
        writer = csv.DictWriter(fp,fieldnames=list(records[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def contacts(units,ledger):
    result = []
    for n,(unit,p) in pins(units).items():
        x,y = endpoint(unit,p)
        result.append(dict(contact=n,signal=p["name"],owner=unit["ref"],group=p["group"],
            side=p["side"],x_mm=str(x),y_mm=str(y),pair=p["pair"],polarity=p["polarity"],
            candidate=p["candidate"],native=p["type"],review=p["disposition"],approval=p["approval"],
            hold=p["hold"],label=flag(p)[0],quarantine=p["quarantine"],findings=" ".join(p["findings"]),
            sources=json.dumps(p["sources"]),rules=" ".join(p["rules"]),permission=p["permission"],
            erc=" ".join(r["rule"] for r in ledger if r["contact"]==n),
            library="MATCH",embedded="MATCH",xml="ISOLATED",drawing="VISIBLE"))
    return result


def assets(out,manifest,units):
    with fitz.open(out/PDF) as pdf:
        page = pdf[0]
        page.get_pixmap(matrix=fitz.Matrix(2,2)).save(out/"ORION-AGX-Orin-Overview.png")
        for i,title in CROPS.items():
            clip = area(units[i-1],3)
            page.get_pixmap(matrix=fitz.Matrix(6,6),clip=clip).save(out/"images"/(title+".png"))
    with zipfile.ZipFile(out/UNIT_ARCHIVE,"x",zipfile.ZIP_DEFLATED) as archive:
        for name in SVG:
            archive.write(out/"evidence"/name,Path(name).name)
    template = Path(__file__).with_name("orin_inspector.html").read_text()
    data = json.dumps(load(manifest),separators=(",",":")).replace("<",r"\u003c")
    (out/"index.html").write_text(template.replace("/*MANIFEST*/",data))
    (out/"README.txt").write_text("""ORION-X64   /   REV-A   /   ABDERRAHIM AKABL
C02-C.1   /   Worksheet clearance revision   /   C02-B.1 contact manifest
NVIDIA Jetson AGX Orin 64GB commercial module
RESTRICTED ENGINEERING PREVIEW   /   PRIVATE   /   NO REDISTRIBUTION
ELECTRICALLY UNQUALIFIED   /   DO NOT CONNECT
NO FOOTPRINT ASSIGNED   /   NOT FOR MANUFACTURING

Extract the whole ZIP. Check SHA256SUMS before opening the project.
Open index.html in a local browser. Use the pin buttons to see sources,
candidate types, holds, findings and the opposite differential terminal.
Use the full-sheet PDF for placement and SVGs for individual library units.
Open native/ORION-AGX-Orin-Preview.kicad_pro in KiCad 10.0.9 on a disposable
copy. The private library table uses the project directory. Never register
it globally or in production. Changes invalidate qualification.

All 699 positions are open. Boxed text denotes an extra restriction.
QUAR means a template quarantine. BLOCK forbids electrical use regardless
of candidate direction. 0R TO GND describes a future series obligation only.
NC crosses belong to visible no_connect library pin types. There are no
schematic no-connect markers. PWR is a KiCad power input, including returns.
The native report retains 1,076 errors. Never suppress or wire around them.

evidence/erc.json, net.xml, bom.csv and units/ are original native exports.
The PDF is at archive root. Capture metadata records temporary paths from
the original execution. Those paths are not project dependencies.
reports/contacts.csv and erc.csv are position and diagnostic ledgers.
manifest.json is a private frozen derivative, subject to source restrictions.
Source keys PIN 1.5, DG 1.81, DS 1.81 and MUX 2.2 refer to the documents
listed in that manifest. Keep vendor originals separate.
See REGENERATION.md for controlled reproduction. No electrical, procurement,
manufacturing or personnel approval is conveyed.
""")
    doc = Path(__file__).resolve().parents[2]/"documentation/PRIVATE_ORIN_PREVIEW_REGENERATION.md"
    shutil.copyfile(doc,out/"REGENERATION.md")


def verify_archive(out,units,original):
    """Extract the packaged files and run the complete native qualification again."""
    with TemporaryDirectory(dir=out.parent) as scratch:
        token = uuid.uuid4().hex
        target = Path(scratch)
        with zipfile.ZipFile(out/ARCHIVE) as z:
            names = set(z.namelist())
            require(len(z.namelist())==len(names) and not z.testzip() and all(
                not Path(n).is_absolute() and ".." not in Path(n).parts for n in names), "Archive paths")
            z.extractall(target)
        sums = (target/"SHA256SUMS").read_text().splitlines()
        hashes = {n:h for h,n in (s.split("  ",1) for s in sums)}
        require(names==set(hashes)|{"SHA256SUMS"} and len(hashes)==len(sums)
                and all(hashfile(target/n)==sig for n,sig in hashes.items()), "Archive integrity")
        require(hashfile(target/"manifest.json")==PINNED,"Manifest drift")
        with zipfile.ZipFile(target/UNIT_ARCHIVE) as z:
            require(len(z.namelist())==30 and not z.testzip() and all(
                z.read(Path(n).name)==(target/"evidence"/n).read_bytes() for n in SVG),"SVG archive")
        # Relocate only the extracted native folder, unchanged, to a permitted private input name.
        relocated = Path("/workspace/c02b-native-"+token)
        private(relocated,"native",new=True)
        for f in (target/"native").iterdir():
            f.rename(relocated/f.name)
        evidence = capture(relocated,units,"/workspace/c02b-evidence-"+token)
        replay,_,_ = audit(relocated,units,evidence)
        require({k:v for k,v in replay.items() if k!="capture"} ==
                {k:v for k,v in original.items() if k!="capture"}, "Portability difference")
        return dict(archive_sha256=hashfile(out/ARCHIVE),files=len(names),checksums=len(hashes),
                    extracted_capture=replay["capture"],native_reload=True,export_replay=True)


def publish(manifest,one,two,first,second,dest):
    units = preflight(manifest)
    require(not Path(one).samefile(two) and not Path(first).samefile(second),"Two independent builds required")
    summary,ledger,visual = audit(one,units,first)
    twin,_,vis2 = audit(two,units,second)
    require(visual==vis2 and all(twin[k]==v for k,v in summary.items() if k!="capture"), "Twin drift")
    out = private(dest,"package",new=True)
    for folder in ("images","native","evidence/units","reports"):
        (out/folder).mkdir(parents=True)
    for n in spec.NATIVE:
        shutil.copyfile(Path(one)/n,out/"native"/n)
        require(hashfile(out/"native"/n)==summary["native"][n],"Source changed")
    for n in ART+["policy.json","capture.json"]:
        shutil.copyfile(Path(first)/n,out/n if n==PDF else out/"evidence"/n)
    record = json.loads((out/"evidence/capture.json").read_bytes())
    require(hashfile(out/"evidence/capture.json")==summary["capture"] and
            hashfile(out/"evidence/policy.json")==record["inputs"]["policy.json"] and
            all(hashfile(out/n if n==PDF else out/"evidence"/n)==record["hashes"][n] for n in ART),
            "Evidence changed")
    shutil.copyfile(Path(manifest)/"manifest.json",out/"manifest.json")
    reports = out/"reports"
    table(reports/"contacts.csv",contacts(units,ledger))
    table(reports/"erc.csv",ledger)
    write_json(reports/"containment.json",summary)
    write_json(reports/"visual.json",visual)
    write_json(reports/"determinism.json",dict(manifest=PINNED,first=summary["native"],second=twin["native"],
        captures=[summary["capture"],twin["capture"]],identical=True,scope="Four native source files"))
    assets(out,manifest,units)
    guard()
    files = [p for p in sorted(out.rglob("*")) if p.is_file()]
    sums = out/"SHA256SUMS"
    sums.write_text("".join(hashfile(p)+"  "+p.relative_to(out).as_posix()+"\n" for p in files))
    with zipfile.ZipFile(out/ARCHIVE,"x",zipfile.ZIP_DEFLATED) as z:
        for p in files+[sums]:
            z.write(p,p.relative_to(out))
    proof = verify_archive(out,units,summary)
    guard()
    write_json(out/"portability.json",proof)
    print(json.dumps(proof,indent=2))


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for arg in ("manifest","first_native","second_native","first_evidence","second_evidence","destination"):
        cli.add_argument(arg)
    a = cli.parse_args()
    publish(a.manifest,a.first_native,a.second_native,a.first_evidence,a.second_evidence,a.destination)
