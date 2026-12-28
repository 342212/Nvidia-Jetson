"""Score saved reports without importing parser, checker or project fixture code."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
from xml.etree import ElementTree as ET

from experiment import DIGEST, MANIFEST, digest

# Translation of the frozen diagnostic vocabulary into public report IDs.
CODES = {
    "forbidden attachment":"FORBIDDEN_CONNECTION", "hidden":"HIDDEN_PIN",
    "stack":"STACKED_PIN", "duplicate":"DUPLICATE_NUMBER DUPLICATE_TERMINAL",
    "type change":"TYPE_CHANGE", "alternate":"ALTERNATE_SELECTED", "library":"LIBRARY_SUBSTITUTION",
    "missing contact":"MISSING_CONTACT", "unplaced unit":"UNPLACED_UNIT UNIT_SELECTION",
    "name change":"PIN_RENAMED", "moved pin":"PIN_MOVED", "ownership":"UNIT_CHANGE",
    "mandatory open":"MANDATORY_OPEN", "mandatory marker":"MANDATORY_MARKER",
    "domain":"WRONG_DOMAIN", "hold":"HELD_CONNECTION", "driver":"FORBIDDEN_DRIVER",
    "unresolved":"MODE_UNVERIFIED INTERNAL_PATH", "resistance":"RESISTANCE",
    "missing resistor":"MISSING_RESISTOR", "bypass":"RESISTOR_BYPASS",
    "destination":"WRONG_DESTINATION", "configuration":"ERC_CONFIGURATION_DIFFERENCE",
    "stale evidence":"STALE_EVIDENCE", "xml discrepancy":"NETLIST_ONLY_DISCREPANCY"
}


def read(file):
    return json.loads(file.read_text()) if file.is_file() else {}


def physical(report):
    return sorted(sorted(".".join(pin) for pin in group) for group in report["source_nets"])


def native(folder, spec):
    run=read(folder/"capture.json")
    codes=[r["exit"] for r in run["commands"]]
    data=dict(native="LOADED",erc_exit=codes[0],xml_exit=codes[1],erc_entries=0,erc_types="",
              erc_expected="unavailable",raw_xml="unavailable",xml_expected="unavailable",
              xml_sha256=run.get("netlist_sha256",""),erc_sha256=run.get("report_sha256",""))
    if "report_sha256" not in run or codes[0] not in (0,5) or codes[1]!=0:
        data["native"]="LOAD_FAILURE" if any("Failed to load" in f.read_text() for f in folder.glob("*.stderr")) else "TOOL_FAILURE"
        return data
    xml=ET.parse(folder/"net.xml")
    nodes=xml.findall("nets/net/node")
    groups=sorted(sorted(n.get("ref")+"."+n.get("pin") for n in net.findall("node"))
                  for net in xml.findall("nets/net") if net.findall("node"))
    same=groups==spec["partition"]
    xml_test=spec["xml"]
    verdict={
        "partition":same,
        "explore":"explore",
        "split into singletons":groups==[["Z7.1"],["Z8.1"]],
        "extra unit":len(xml.findall("components/comp/units/unit"))==2 and same,
        "collapsed duplicate":len(xml.findall("components/comp/units/unit/pins/pin"))<len(spec["endpoints"]),
        "marker flag lost":same and not any("+no_connect" in n.get("pintype","") for n in nodes),
        "inconsistent supplied export":"see challenge"
    }[xml_test]
    erc=read(folder/"erc.json")
    types=Counter(v["type"] for sheet in erc["sheets"] for v in sheet["violations"])
    want=spec["erc"]
    data.update(erc_entries=sum(types.values()),erc_types=" ".join(f"{k}={v}" for k,v in sorted(types.items())),
                erc_expected="explore" if want=="explore" else not types if want=="clean" else want in types,
                raw_xml="same" if same else "different",xml_expected=verdict)
    return data


def score(spec, raw, trial):
    key=spec["id"]
    d=trial/key
    src=read(d/"source.json")
    merged=read(d/"combined.json")
    perf=read(d/"resource.json")
    code=perf["source"]["exit"]
    pts=sorted([n["ref"]+"."+n["number"],n["unit"],n["sheet"],*n["xy"]]
               for n in src.get("objects",[]) if n["kind"]=="pin")
    points=pts==spec["endpoints"] if src else None
    partition=physical(src)==spec["partition"] if src else None
    srules={item["rule"] for item in src.get("findings",[])}
    mrules={item["rule"] for item in merged.get("findings",[])}
    diag=spec["diagnostic"]
    label=spec["label"]
    if label=="unsupported":
        outcome="DETECTED_UNSUPPORTED" if code in (2,3) else "UNDETECTED_UNSUPPORTED"
    elif label=="valid":
        outcome="FALSE_POSITIVE" if code else "ACCEPTED" if points and partition else "INCORRECT_INTERPRETATION"
    elif diag=="invalid input":
        outcome="DETECTED" if code==2 else "FALSE_NEGATIVE"
    else:
        combined=diag in ("xml discrepancy","stale evidence")
        rules=mrules if combined else srules
        hit=bool(set(CODES[diag].split()) & rules)
        if label=="indeterminate":
            outcome="HELD" if hit and code==4 else "MISSING_HOLD"
        else:
            outcome="DETECTED" if hit else "FALSE_NEGATIVE"
    return dict(id=key,label=label,required=diag,outcome=outcome,coordinates=points,partition=partition,
                source_exit=code,source_findings=" ".join(sorted(srules)),
                combined_exit=perf.get("combined",{}).get("exit",""),
                additional_findings=" ".join(sorted(mrules-srules)),
                classes=" ".join(merged.get("classifications",[])),
                **native(raw/key,spec),**{a+"_sha256":digest(d/(a+".json")) if (d/(a+".json")).exists() else ""
                                        for a in ("source","combined")})


def audit_large(spec, trial, scale):
    d=trial/spec["id"]
    report=read(d/"source.json")
    pins=[p for p in report["objects"] if p["kind"]=="pin"]
    inventory={n:(u,name,t) for n,u,name,t,_ in scale}
    actual={p["number"]:(p["unit"],p["name"],p["type"]) for p in pins}
    by_name={p["name"]:p for p in pins}
    pairs=0
    for i in range(1,94):
        a,b=(by_name.get(f"PAIR{i:03}_{pol}") for pol in ("P","N"))
        if a and b and a["unit"]==b["unit"] and a["xy"][1]==b["xy"][1] and a["number"]!=b["number"]:
            pairs+=1
    return dict(performance=read(d/"resource.json"),units=len(report["symbols"]),contacts=len(pins),
                distinct=len(actual),hidden=sum(p["hidden"] for p in pins),pairs=pairs,
                returns=sum(p["name"].startswith("RET") for p in pins),
                held_schedule=sorted(n for n,u,name,t,held in scale if held)==report["policy_scope"]["Z7"],
                inventory_differences=sorted(n for n in inventory if inventory[n]!=actual.get(n)),
                attached_holds=sorted(p["number"] for p in pins if p["number"]>="K421" and p["attached"]),
                target=spec["target"])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("raw","trial","output"):
        parser.add_argument(key,type=Path)
    args=parser.parse_args()
    if digest(MANIFEST)!=DIGEST:
        raise ValueError("Changed manifest")
    manifest=read(MANIFEST)
    rows=[score(s,args.raw,args.trial) for s in manifest["cases"]]
    scale={s["id"]:audit_large(s,args.trial,manifest["scale"]) for s in manifest["cases"] if s["id"].startswith("L_")}
    with args.output.with_suffix(".csv").open("x",newline="") as file:
        writer=csv.DictWriter(file,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    counts={k:Counter(r[k] for r in rows) for k in ("outcome","native","label")}
    with args.output.with_suffix(".json").open("x") as file:
        json.dump(dict(manifest_sha256=DIGEST,counts=counts,scale=scale),file,indent=2)
        file.write("\n")
    print(counts)


if __name__=="__main__":
    main()
