"""Supplemental native controls. Preserve frozen observations and exercise clean ERC."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
import json
from pathlib import Path
import re

from corpus import ROOT, cases, encode, hash_bytes
from experiment import DIGEST, MANIFEST, capture, digest, probe, subprocess
from measure import read

# Scale only integer-coordinate cases by exactly 1.27. Keep topology, edits,
# pin names, rule and diagnostic expectations. No change to ERC configuration.
CLEAR = [f"T{i:02}" for i in range(12)] + [
    "G_wire","G_collinear","G_cross","G_same","P_signal","P_optional",
    "P_rail","P_return","R_valid","H_down","H_nested","H_repeated","L_base"]
FAULT = ["P_driver_dnp","R_dnp_return","R_junction_stub","I_unplaced","E_value",
         "I_wire","I_coincident","E_marker","E_lost","G_duplicate","G_conflict",
         "G_bare_pin","U_dynamic_power","L_label","L_attach"]
SPEC = ROOT/"validation/C02SV_grid_controls.json"


class Grid:
    def __init__(self, case):
        self.original=case
        self.key=case.key
        self.want=case.want
        self.project=case.project

    def files(self):
        def rescale(m):
            xy=[str(Decimal(v)*Decimal("1.27")) for v in m.groups()[1:]]
            return "("+m[1]+" "+" ".join(xy)
        # Only our writer's coordinate literals. This is not a native file reader.
        return {name:re.sub(r"\((at|xy) (-?\d+) (-?\d+)(?=[ )])",rescale,data.decode()).encode()
                for name,data in self.original.files().items()}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze",action="store_true")
    parser.add_argument("--native",type=Path)
    parser.add_argument("--out",type=Path)
    args=parser.parse_args()
    if digest(MANIFEST)!=DIGEST:
        raise ValueError("Changed primary specification")
    controls=[Grid(c) for c in cases() if c.key in CLEAR+FAULT]
    contract={c.key:dict(strict="accept" if c.key in CLEAR else "reject",
                         inputs={n:hash_bytes(data) for n,data in c.files().items()}) for c in controls}
    if args.freeze:
        with SPEC.open("x") as file:
            file.write(encode(contract)+"\n")
        return
    if read(SPEC)!=contract or len(controls)!=len(CLEAR+FAULT):
        raise ValueError("Changed grid controls")
    out=args.out.resolve() if args.out else args.native.resolve()
    if out.is_relative_to(ROOT):
        parser.error("Use a new external directory")
    out.mkdir(mode=0o700)
    with ThreadPoolExecutor(4) as pool:
        if not args.out:
            if subprocess.check_output(["kicad-cli","version"],text=True).strip()!="10.0.9":
                raise ValueError("Wrong CLI")
            for key,status in pool.map(lambda c:capture(c,out),controls):
                print(key,status,flush=True)
        else:
            tool=ROOT/"scripts/verification/verify_kicad_source.py"
            for key,result in pool.map(lambda c:probe(c.want,args.native,out,tool),controls):
                cmd=result.get("combined",{}).get("exit")
                findings=read(out/key/"combined.json").get("findings",[])
                count=read(args.native/key/"capture.json").get("counts")
                print(key,contract[key]["strict"],cmd,json.dumps(count),sorted({f["rule"] for f in findings}))


if __name__=="__main__":
    main()
