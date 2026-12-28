"""Publish the checked synthetic inspection kit to a fresh external folder."""
import argparse
import csv
import json
from pathlib import Path
import re
import shutil
import zipfile

import fitz

from check_preview_containment import Audit, CONTRACT, hashfile, origin, suffix
from preview_evidence import OUTPUTS


def table(path,rows):
    with path.open("x",newline="") as file:
        writer=csv.DictWriter(file,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def kit(preview,twin,evidence,raw):
    if not re.fullmatch(r"/workspace/c02g-package-[A-Za-z0-9]{1,32}",raw) or str(Path(raw).resolve())!=raw:
        raise ValueError("Require new /workspace/c02g-package-<alphanumeric ID>")
    audit=Audit()
    result=audit.run(preview,evidence=evidence)
    if not result["contained"]:
        raise ValueError(result["violations"])
    other=Audit().run(twin,evidence=evidence)
    if not other["contained"] or result["inputs"]!=other["inputs"] or Path(preview).samefile(twin):
        raise ValueError("Require a separate byte-identical controlled build")
    out=Path(raw)
    out.mkdir(mode=0o700)
    (out/"evidence/units").mkdir(parents=True)
    (out/"reports").mkdir()
    (out/"images").mkdir()
    proof=out/"evidence"
    for name in OUTPUTS+["policy.json","capture.json"]:
        shutil.copyfile(Path(evidence)/name,proof/name)
    run=json.loads((proof/"capture.json").read_bytes())
    if hashfile(proof/"capture.json")!=result["capture_sha256"] or any(
            hashfile(proof/name)!=sig for name,sig in run["hashes"].items()):
        raise ValueError("Changed evidence during packaging")
    if hashfile(proof/"policy.json")!=run["inputs"]["policy.json"]:
        raise ValueError("Changed source policy")
    reports=out/"reports"
    table(reports/"C02G_erc_dispositions.csv",audit.dispositions)
    rows=[]
    for n,name in enumerate(OUTPUTS):
        command=(run["commands"]+run["exports"])[min(n,4)]
        rows.append(dict(file=name,cli=run["version"],command=" ".join(command["argv"]),exit=command["exit"],
                         sha256=hashfile(proof/name),result="EXPECTED_OPEN_ERRORS" if n==0 else "PASS"))
    table(reports/"C02G_export_results.csv",rows)
    result["production_sha256"]=CONTRACT["production_sha256"]
    result["inventory_sha256"]=CONTRACT["inventory_sha256"]
    reproduction=dict(inventory=CONTRACT["inventory_sha256"],first=result["inputs"],second=other["inputs"],
                      identical=True,qualifying_capture=result["capture_sha256"],scope="Native source bytes")
    for name,data in [("containment_results",result),("determinism",reproduction)]:
        (reports/f"C02G_{name}.json").write_text(json.dumps(data,indent=2,sort_keys=True)+"\n")
    with fitz.open(proof/"Preview.pdf") as doc:
        page=doc[0]
        page.get_pixmap(matrix=fitz.Matrix(2,2)).save(out/"images/overview.png")
        for i in (1,9,19,30):
            x,y=[v*1.27 for v in origin(i)]
            crop=fitz.Rect(*[n*72/25.4 for n in (x-58,y-51,x+58,y+51)])
            page.get_pixmap(matrix=fitz.Matrix(6,6),clip=crop).save(out/f"images/ZP1{suffix(i)}.png")
    template=Path(__file__).with_name("preview_inspector.html").read_text()
    info=[dict(u,ref="ZP1"+suffix(u["unit"])) for u in audit.units]
    (out/"index.html").write_text(template.replace("/*INVENTORY*/",json.dumps(info,separators=(",",":"))))
    (out/"README.txt").write_text(
        "ENGINEERING PREVIEW  /  ELECTRICALLY UNQUALIFIED  /  DO NOT CONNECT  /  NOT FOR MANUFACTURING\n\n"
        "Extract this archive. Open index.html locally or view evidence/Preview.pdf. "
        "Open native/Preview.kicad_pro with KiCad 10.0.9 for isolated inspection.\n"
        "Synthetic component only. Keep it separate from all real projects. The 856 ERC errors are retained. "
        "Editing or opening the project may change the file set and invalidates this inspection.\n")
    with zipfile.ZipFile(out/"Unit-SVGs.zip","x",zipfile.ZIP_DEFLATED) as svg:
        for f in sorted((proof/"units").glob("*.svg")):
            svg.write(f,f.name)
    assets=[f for f in sorted(out.rglob("*")) if f.is_file() and f.suffix!=".zip"]
    kitfile=out/"Synthetic-699-Preview.zip"
    with zipfile.ZipFile(kitfile,"x",zipfile.ZIP_DEFLATED) as archive:
        for f in assets:
            archive.write(f,f.relative_to(out))
        for name in result["inputs"]:
            archive.write(Path(preview)/name,"native/"+name)
    with zipfile.ZipFile(kitfile) as archive:
        if archive.testzip() or any(hashfile(Path(preview)/n)!=h or archive.read("native/"+n)!=(Path(preview)/n).read_bytes()
                                   for n,h in result["inputs"].items()):
            raise ValueError("Corrupt or changed project")
    print(kitfile,hashfile(kitfile))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ("preview","twin","evidence","destination"):
        parser.add_argument(arg)
    a=parser.parse_args()
    kit(a.preview,a.twin,a.evidence,a.destination)
