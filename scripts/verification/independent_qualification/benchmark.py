"""Serial paired measurements on frozen full-size inputs, one CLI process per check."""
import argparse
import json
from pathlib import Path

from experiment import DIGEST, MANIFEST, ROOT, digest, probe
from measure import audit_large, read


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("native",type=Path)
    parser.add_argument("baseline_checkout",type=Path)
    parser.add_argument("destination",type=Path)
    args=parser.parse_args()
    out=args.destination.resolve()
    if out.is_relative_to(ROOT) or digest(MANIFEST)!=DIGEST:
        parser.error("Require fresh external directory and frozen manifest")
    out.mkdir(mode=0o700)
    manifest=read(MANIFEST)
    result={"manifest_sha256":DIGEST,"measure":"Linux wait4 peak RSS in KiB and elapsed ms including startup",
            "before":{}, "after":{}}
    for edition in ("before","after"):
        (out/edition).mkdir()
    for spec in manifest["cases"]:
        if not spec["id"].startswith("L_"):
            continue
        for edition,root in [("before",args.baseline_checkout),("after",ROOT)]:
            tool=root/"scripts/verification/verify_kicad_source.py"
            probe(spec,args.native.resolve(),out/edition,tool)
    # Large JSON reads increase the parent's resident set. Only audit after
    # the last wait4 so the pre-exec fork cannot inherit that high watermark.
    for spec in manifest["cases"]:
        key=spec["id"]
        if not key.startswith("L_"):
            continue
        for edition in ("before","after"):
            record=audit_large(spec,out/edition,manifest["scale"])
            src=read(out/edition/key/"source.json")
            coords=sorted([p["ref"]+"."+p["number"],p["unit"],p["sheet"],*p["xy"]]
                          for p in src["objects"] if p["kind"]=="pin")
            record.update(endpoints_match=coords==spec["endpoints"],
                          rules=sorted({f["rule"] for f in src["findings"]}))
            result[edition][key]=record
    (out/"C02SV_full_scale_results.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")


if __name__=="__main__":
    main()
