"""Build an auditable circuit-to-passive join from the private analyst's worksheet."""

import json, os, re, csv
from pathlib import Path
from reference import csvfile

w, o = map(lambda k: Path(os.environ[k]), ["W", "O"])
d = json.loads((w / "ref.json").read_text())


def links(c):
    return {a["net"] for a in c["allegro"].values()} - {"GND"}


out = []
for k, line in enumerate((w / "circuits.txt").read_text().splitlines(), 1):
    page, title, parts, source, dest, control, note = line.split("|")
    pages = set(map(int, page.split(",")))
    refs = parts.split()
    nets = set.union(*(links(d[r]) for r in refs if r != "J3"))

    def same(c):
        return [a[:3] for a in c["schematic"] if a[0] in pages]

    def fields(r):
        a = d[r]
        return {key: a[key] for key in ("population", "bom", "assembly_page")} | dict(
            xy=same(a),
            side=a["odb"].get("side"),
            allegro_line=(a["layout"] or [None])[0],
        )

    near = {r for r, v in d.items() if same(v) and r[0] in "RCL" and links(v) & nets}
    nodes = sorted(near | set(refs))
    feedback = {
        r: sorted(links(d[r]))
        for r in nodes
        if any(
            re.search("_FB|COMP|SENSE|_CS[PNS]|_MID|BODE|_TH$|ISET|ILIM", net)
            for net in links(d[r])
        )
    }
    missing = [r for r in refs if not same(d[r])]
    if missing:
        print(title, missing)
    out.append(
        dict(
            id="REF%02d" % k,
            circuit=title,
            sheets=page,
            inputs=source,
            outputs=dest,
            control_monitor=control,
            designators=parts,
            interpretation=note,
            confidence="REVIEW" if missing else "TOPOLOGY_ONLY",
            absent_from_AML=" ".join(r for r in refs if not d[r]["bom"]),
            feedback_sense_candidates=json.dumps(feedback),
            device_records=json.dumps({r: fields(r) for r in refs}),
            same_sheet_passives=" ".join(sorted(near)),
            passive_values=json.dumps(
                {r: d[r]["bom"].get("description") for r in sorted(near)}
            ),
        )
    )
csvfile(o / "circuit-register.csv", out)
pins = list(csv.DictReader((o / "pin-crosscheck.csv").open()))
assert len(pins) == 5253 and all(p["comparison"] == "MATCH" for p in pins)
assert len(out) >= 40 and d["R324"]["bom"] and d["R1184"]["bom"]
assert all(not d[r]["bom"] for r in "Q22 Q515 Q506 Q514 Q111".split())
print(
    len(out),
    "circuits",
    sum(len(v["designators"].split()) for v in out),
    "device links",
)
