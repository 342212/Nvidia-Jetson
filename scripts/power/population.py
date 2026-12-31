"""Join private visual decisions to the exact schematic page and design AML."""

import json, os
from pathlib import Path
from contracts import read, write, check, sha

o = Path(os.environ["O"])
w = Path(os.environ["W"])
check(
    sha(next(Path(os.environ["I"]).glob("*Concept*pdf")))
    == json.loads((o / "source-hashes.json").read_text())[
        "P3737_A05_Concept_schematics.pdf"
    ],
    "Concept changed",
)
records = read(o / "circuit-register.csv")
data = json.loads((w / "ref.json").read_text())
absent = {p for c in records for p in c["absent_from_AML"].split()}
review = {}
for line in (o / "population-review.txt").read_text().splitlines():
    page, ref, label, remark = line.split("|")
    check(not data[ref]["bom"] and ref not in review, "conflicting decision")
    review[ref] = (page, label, remark)
check(set(review) == absent, "reinspect omissions")
rows = []
for c in records:
    for ref in c["designators"].split():
        v = data[ref]
        page, label, remark = review.get(ref, (None, None, None))
        coords = [
            s[:3]
            for s in v["schematic"]
            if str(s[0]) in c["sheets"].split(",")
            and (page is None or str(s[0]) == page)
        ]
        check(coords, ref)
        aml = json.loads(c["device_records"])[ref]["bom"]
        check(bool(aml) == bool(v["bom"]), ref)
        if ref in ("D43", "D45", "J42"):
            remark = "Nearby NO STUFF does not qualify this symbol"
        rows.append(
            dict(
                group=c["id"],
                ref=ref,
                concept_sheet_x_y=json.dumps(coords),
                population="DNP_CROSSED_SYMBOL" if page else "DESIGN_BOM_LISTED",
                basis=(
                    "Rendered cross or NO STUFF on this symbol and absent from K AML"
                    if page
                    else "K Design AML only"
                ),
                omitted_label_only=label or "",
                application=remark or c["circuit"],
                layout=bool(v["layout"]),
                odb=bool(v["odb"]),
                order_codes=(
                    "See components.csv AML alternatives"
                    if aml
                    else "UNKNOWN / no design AML entry"
                ),
            )
        )
write(o / "population-review.csv", rows)
print(len(rows), "device links", len(review), "DNP sites reviewed")
