"""Adversarial edits to disposable projects. Expected rules come from the frozen contract."""
import argparse
from contextlib import contextmanager
import csv
import json
from pathlib import Path
import re
import shutil
import sys
import os
import subprocess
from tempfile import TemporaryDirectory
import uuid

from check_preview_containment import ARCH, PRODUCTION, ROOT, Audit, LIB, SCH, approved

sys.path.insert(0,str(ROOT/"scripts/generation"))
from generate_restricted_preview import create


@contextmanager
def scratch(evidence=False):
    # TemporaryDirectory may choose an underscore, outside the input grammar.
    prefix="c02g-evidence-" if evidence else "c02g-preview-"
    for _ in range(32):
        with TemporaryDirectory(dir="/workspace",prefix=prefix) as name:
            if approved(name,evidence):
                yield Path(name)
                return
    raise RuntimeError("Cannot allocate isolated directory")


def replace(file,old,new):
    raw=file.read_text()
    if old not in raw:
        raise ValueError(f"Mutation target missing: {old}")
    file.write_text(raw.replace(old,new,1))


def mutate(d,n):
    lib,sch=d/LIB,d/SCH
    point="(at 25.400 53.340)"
    token=f'(uuid "{uuid.UUID(int=n)}")'
    objects={
        1:"wire (pts (xy 25.4 53.34) (xy 17.78 53.34)) (stroke (width 0) (type default))",
        3:'global_label "FAULT" (shape input) (at 25.4 53.34 0)',
        4:'label "TAP" (at 25.4 53.34 0)',17:"no_connect "+point,
        18:"bus_entry "+point+" (size 1.27 1.27)",
        19:'hierarchical_label "OUT" (shape output) (at 25.4 53.34 0)',
        40:"junction "+point+" (diameter 0) (color 0 0 0 0)"}
    if n in objects:
        replace(sch,"(sheet_instances",f"({objects[n]} {token}) (sheet_instances")
        return
    line=next(s for s in lib.read_text().splitlines() if '(number "S001"' in s)
    hold=next(s for s in lib.read_text().splitlines() if '(text "HOLD"' in s)
    warn=next(s for s in lib.read_text().splitlines() if '(text "DO NOT CONNECT"' in s)
    if n==46:
        raw=sch.read_text()
        a,b=re.findall(r'\(pin "S00[12]" \(uuid "([^"]+)"',raw)
        sch.write_text(raw.replace(a,"SWAP").replace(b,a).replace("SWAP",b))
        return
    if n==45:
        (d/"stray.kicad_pcb").write_text("forbidden")
        return
    changes={
        2:(sch,"(at 214.630 76.200 0)","(at 181.610 76.200 0)"),
        5:(lib,"(pin_names","(power) (pin_names"),
        6:(lib,"(pin output line","(pin power_in line (hide yes)"),
        7:(lib,"52.070 19.050","52.070 22.860"),
        8:(lib,'(number "S002"','(number "S001"'),
        9:(lib,line,""),
        10:(sch,next(s for s in sch.read_text().splitlines() if s.startswith("(symbol (lib_id")),""),
        11:(lib,"(pin output line","(pin input line"),
        12:(lib,"(pin output line",'(pin output line (alternate "FUNC" passive line)'),
        13:(sch,"(dnp no)",'(dnp no) (property "Footprint" "Foreign:Part" (at 0 0 0))'),
        14:(sch,'(lib_id "InspectionOnly:', '(lib_id "Other:'),
        15:(lib,warn,""),16:(lib,hold,hold.replace("HOLD","OK")),
        20:(sch,"(at 214.630 76.200 0)","(at 77.470 76.200 0)"),
        21:(lib,"(pin_names",'(extends "Other") (pin_names'),
        22:(lib,'PREVIEW_1_1"','PREVIEW_1_2"'),
        23:(lib,'(number "S001"','(number "S025"'),
        24:(lib,"52.070 19.050","52.070 18.000"),
        25:(sch,"(on_board no) (dnp no)","(dnp no)"),
        26:(lib,"(in_bom no)","(in_bom yes)"),
        31:(lib,"(generator " , "(generator  "),
        32:(lib,"(pin output line","(pin output line (drive_mode force)"),
        33:(d/"Preview.kicad_pro","{}",'{"erc":{"rule_severities":{"pin_not_connected":"ignore"}}}'),
        35:(sch,'(instances (project "Preview"','(instances (project "Wrong"'),
        36:(lib,"20251024","20990101"),
        37:(sch,"(at 214.630 76.200 0)","(at 181.61001 76.200 0)"),
        38:(lib,'(symbol "SYNTHETIC_699_PREVIEW"','(symbol "ORDINARY"'),
        39:(lib,warn,warn.replace("(effects","(hide yes) (effects")),
        43:(lib,'(property "ki_locked"', '(property "ki_fp_filters" "Bag*") (property "ki_locked"'),
        47:(sch,"(exclude_from_sim yes)","(exclude_from_sim no)"),
        48:(lib,line,line+"\n"+line.replace("S001","S700"))}
    replace(*changes[n])


def refuse_both(path):
    try:
        create(path)
    except (OSError,ValueError):
        return Audit().destination(path)
    raise RuntimeError("Generator wrote to prohibited path")


def probe_mutation(d,preview):
    """Load the changed native target only. A native load never overrides a rejection."""
    with TemporaryDirectory(dir="/workspace") as temp:
        dst=Path(temp)
        cfg=dst/"cfg"/"kicad"/"10.0"
        cfg.mkdir(parents=True)
        (cfg/"sym-lib-table").write_text("(sym_lib_table (version 7))\n")
        env=dict(os.environ,LC_ALL="C",TMPDIR=temp,XDG_CONFIG_HOME=str(dst/"cfg"),XDG_CACHE_HOME=str(dst/"cache"))
        if (d/LIB).read_bytes()!=(preview/LIB).read_bytes():
            mode="library"
            cmd=["sym","export","svg","-o",temp,LIB]
        else:
            mode="schematic"
            cmd=["sch","export","netlist","--format","kicadxml","-o",str(dst/"x.xml"),SCH]
        r=subprocess.run(["kicad-cli",*cmd],cwd=d,env=env,capture_output=True,timeout=90)
        loaded=(dst/"x.xml").is_file() if mode=="schematic" else any(dst.glob("*.svg"))
        return mode,r.returncode,"LOADED" if r.returncode==0 and loaded else "REJECTED_OR_FAILED"


def trial(n,preview,evidence):
    with scratch() as d,TemporaryDirectory(dir="/workspace") as other:
        extra=Path(other)
        if n in (28,29,41,42):
            if n==42:
                return refuse_both(d)
            if n==41:
                test=Path("/workspace/c02g-preview-"+uuid.uuid4().hex)
                test.symlink_to(d,target_is_directory=True)
                try:
                    return refuse_both(test)
                finally:
                    test.unlink()
            path=extra/("manufacturing" if n==28 else "misc")
            path.mkdir()
            return refuse_both(path/"trial")
        shutil.copytree(preview,d,dirs_exist_ok=True)
        if n==27:
            prod=extra/"hardware/kicad"
            shutil.copytree(PRODUCTION,prod)
            replace(prod/"sym-lib-table","(version 7)",'(version 7) (lib (name "InspectionOnly"))')
            return Audit().run(d,production=prod)
        if n==34:
            file=extra/"inventory.json"
            file.write_bytes((ARCH/"inventory.json").read_bytes()+b" ")
            return Audit().run(d,manifest=file)
        if n in (30,44):
            with scratch(True) as ev:
                shutil.copytree(evidence,ev,dirs_exist_ok=True)
                if n==30:
                    record=json.loads((ev/"capture.json").read_text())
                    record["inputs"][SCH]="0"*64
                    (ev/"capture.json").write_text(json.dumps(record))
                else:
                    replace(ev/"net.xml","<value>","<value>DRIFT")
                return Audit().run(d,evidence=ev)
        mutate(d,n)
        result=Audit().run(d,evidence=evidence if n==31 else None)
        if n not in (31,33,45):
            result["probe"]=probe_mutation(d,preview)
        return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("preview",type=Path)
    parser.add_argument("twin",type=Path)
    parser.add_argument("evidence",type=Path)
    args=parser.parse_args()
    for path in (args.preview,args.twin):
        result=Audit().run(path,evidence=args.evidence)
        if not result["contained"]:
            raise ValueError(result["violations"])
    if subprocess.check_output(["kicad-cli","version"],text=True).strip()!="10.0.9":
        raise RuntimeError("KiCad version mismatch")
    writer=csv.writer(sys.stdout,lineterminator="\n")
    writer.writerow("id change required actual file object pin unit native_target native_exit native_result matched".split())
    errors=[]
    for spec in json.loads((ARCH/"mutations.json").read_text()):
        key=spec["id"]
        result=trial(int(key[1:]),args.preview,args.evidence)
        hit=next(iter(result["violations"]),{})
        ok=hit.get("rule")==spec["required"] and not result["contained"]
        if not ok:
            errors.append(key)
        file=Path(hit.get("file") or "").name
        if hit.get("rule")=="PATH":
            file="disposable"
        writer.writerow([key,spec["change"],spec["required"],hit.get("rule"),file,
                         hit.get("object"),hit.get("pin"),hit.get("unit"),*result.get("probe",("","","NOT_RUN")),ok])
        sys.stdout.flush()
    if errors:
        raise SystemExit("Unmatched: "+str(errors))


if __name__=="__main__":
    main()
