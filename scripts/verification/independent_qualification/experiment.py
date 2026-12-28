"""Run the frozen corpus outside the checkout, using only public command interfaces."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from time import perf_counter
from xml.etree import ElementTree as ET

from corpus import MANIFEST, ROOT, cases, encode, freeze, hash_bytes

DIGEST = "66578a4834dace7f5f99a1e0bbceb506a6d77e4df28af9998fcd55c2e1abe037"
SCH = "probe.kicad_sch"
PRO = "probe.kicad_pro"
COMMANDS = [
    "kicad-cli sch erc --format json --severity-all --exit-code-violations -o erc.json "+SCH,
    "kicad-cli sch export netlist --format kicadxml -o net.xml "+SCH]


def digest(file):
    return hash_bytes(file.read_bytes())


def write(file, content):
    file.write_text(encode(content)+"\n")


def capture(c, base):
    d = base/c.key
    d.mkdir()
    for name,data in c.files().items():
        (d/name).write_bytes(data)
    if c.want["edit"]=="delete child":
        (d/"cell.kicad_sch").rename(d/"withheld")
    config = d/"config"/"kicad"/"10.0"
    config.mkdir(parents=True)
    (config/"sym-lib-table").write_text("(sym_lib_table (version 7))\n")
    env = dict(os.environ, TMPDIR=str(d), XDG_CACHE_HOME=str(d/"cache"),
               XDG_CONFIG_HOME=str(d/"config"), LC_ALL="C")
    inputs = {f.name:digest(f) for f in d.iterdir() if f.is_file() and f.name!="withheld"}
    record = dict(commands=[], project=PRO, root=SCH, configuration=c.project, inputs=inputs,
                  time=datetime.now(timezone.utc).isoformat(), version="10.0.9",
                  config_sha256=hash_bytes(encode(c.project).encode()))
    for index,line in enumerate(COMMANDS):
        try:
            r=subprocess.run(line.split(),cwd=d,env=env,capture_output=True,timeout=90)
            for stream in ("stdout","stderr"):
                (d/f"{index}.{stream}").write_bytes(getattr(r,stream))
            status=r.returncode
        except subprocess.TimeoutExpired:
            status="timeout"
        record["commands"].append(dict(argv=line.split(),exit=status))
    if (d/"erc.json").is_file() and (d/"net.xml").is_file():
        erc=json.loads((d/"erc.json").read_text())
        entries=[v for page in erc["sheets"] for v in page["violations"]]
        record.update(report_format="json",report_sha256=digest(d/"erc.json"),netlist_sha256=digest(d/"net.xml"),
                      ignored=erc["ignored_checks"],included=erc["included_severities"],
                      counts=Counter(v["severity"] for v in entries),
                      excluded=sum(bool(v.get("excluded")) for v in entries))
    write(d/"capture.json",record)
    return c.key, [v["exit"] for v in record["commands"]]


def challenge(source, path, edit):
    # Replay captured bytes in a fresh directory. Never alter originals.
    record=json.loads((source/"capture.json").read_text())
    for name in [*record["inputs"], "erc.json","net.xml"]:
        if (source/name).exists():
            shutil.copyfile(source/name,path/name)
    for name,signature in record["inputs"].items():
        if signature!=digest(path/name):
            raise ValueError("Input drift "+name)
    if "report_sha256" not in record:
        return False
    if digest(path/"net.xml")!=record["netlist_sha256"] or digest(path/"erc.json")!=record["report_sha256"]:
        raise ValueError("Native evidence drift")
    if edit in ("xml","erc","change child","stale_lib"):
        name={"xml":"net.xml","erc":"erc.json","change child":"cell.kicad_sch","stale_lib":"QA.kicad_sym"}[edit]
        with (path/name).open("ab") as f:
            f.write(b"\n")
    elif edit=="embedded":
        file=path/SCH
        file.write_text(file.read_text().replace("TESTPOINT","MODIFIED"))
    elif edit=="config":
        write(path/PRO,{"erc":{"rule_severities":{"pin_not_connected":"warning"}}})
    elif edit in ("marker","identity","lost","value","wrong_sheet"):
        # Adversarial, internally re-hashed XML, distinct from stale digest tests.
        tree=ET.parse(path/"net.xml")
        comp=tree.find("components/comp")
        net=tree.find("nets/net")
        if edit=="marker":
            pin=net.find("node")
            assert pin.get("pintype").endswith("+no_connect")
            pin.set("pintype","passive")
        if edit=="identity":
            comp.set("ref","Z99")
        if edit=="lost":
            net.remove(net.find("node"))
        if edit=="value":
            comp.find("value").text="REPLACEMENT"
        if edit=="wrong_sheet":
            comp.find("sheetpath").set("tstamps","/foreign/")
        tree.write(path/"net.xml",encoding="utf-8")
        record["netlist_sha256"]=digest(path/"net.xml")
    write(path/"run.json",record)
    return True


def invoke(directory,args,key):
    # Linux wait4 measures this process alone, including Python startup.
    with (directory/(key+".log")).open("wb") as log:
        start=perf_counter()
        with subprocess.Popen(args,cwd=directory,stdout=log,stderr=subprocess.STDOUT) as proc:
            _,status,usage=os.wait4(proc.pid,0)
            proc.returncode=os.waitstatus_to_exitcode(status)
    return dict(exit=proc.returncode,ms=round((perf_counter()-start)*1000,2),peak_kib=usage.ru_maxrss)


def probe(spec, base, destination, tool):
    key=spec["id"]
    d=destination/key
    d.mkdir()
    evidence=challenge(base/key,d,spec["edit"])
    cmd=[sys.executable,str(tool),"--offline","--schematic",SCH,"--project",PRO,
         "--library","QA=QA.kicad_sym","--policy","rules.json"]
    results=dict(source=invoke(d,cmd+["--output","source.json"],"source"))
    if evidence:
        strict=cmd+["--strict","--netlist","net.xml","--erc-report","erc.json",
                    "--evidence","run.json","--output","combined.json"]
        results["combined"]=invoke(d,strict,"combined")
    write(d/"resource.json",results)
    return key,results


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path,help="new output directory")
    parser.add_argument("--replay",type=Path,help="existing raw run, otherwise capture native evidence")
    parser.add_argument("--tool",type=Path,default=ROOT/"scripts/verification/verify_kicad_source.py")
    args=parser.parse_args()
    if digest(MANIFEST)!=DIGEST or freeze()!=MANIFEST.read_bytes():
        raise ValueError("Frozen manifest mismatch")
    dest=args.directory.resolve()
    if dest.is_relative_to(ROOT):
        parser.error("Use a fresh directory outside the repository")
    dest.mkdir(mode=0o700)
    with ThreadPoolExecutor(4) as pool:
        if not args.replay:
            if subprocess.check_output(["kicad-cli","version"],text=True).strip()!="10.0.9":
                raise ValueError("Wrong native CLI")
            runs=pool.map(lambda c:capture(c,dest),cases())
        else:
            runs=pool.map(lambda c:probe(c,args.replay.resolve(),dest,args.tool.resolve()),
                          json.loads(MANIFEST.read_text())["cases"])
        for name,status in runs:
            print(name,status,flush=True)


if __name__=="__main__":
    main()
