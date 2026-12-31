"""Private extraction only. Preserve native refdes, AML alternatives and unmatched pins."""

import csv, json, io, zipfile, tarfile, hashlib, math, re, os
from pathlib import Path
from collections import defaultdict, Counter
import fitz, openpyxl


def csvfile(path, rows):
    with path.open("w", newline="") as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run():
    w, o, i = [Path(os.environ[v]) for v in ("W", "O", "I")]
    paths = [
        *i.glob("P3737*"),
        *i.glob("Jetson*pdf"),
        *Path(os.environ["B"], "input").glob("*.pdf"),
        *w.glob("*.nvxlsx"),
        Path("/workspace/sv/policy/electrical_policy.csv"),
        Path("/workspace/sv/history/review/independent.json"),
    ]
    with fitz.open(next(i.glob("*Series_Design*pdf"))) as d:
        assert len(d.embfile_names()) == 4
        for n in d.embfile_names():
            assert d.embfile_get(n) == (w / n).read_bytes()
    (o / "source-hashes.json").write_text(
        json.dumps({p.name: digest(p) for p in paths}, indent=2)
    )
    picks = []
    for p in sorted(w.glob("*.nvxlsx")):
        book = openpyxl.load_workbook(
            io.BytesIO(p.read_bytes()), data_only=True, read_only=True
        )
        for s in book:
            for j, r in enumerate(s.values, 1):
                v = " | ".join(
                    f"{openpyxl.utils.get_column_letter(k)}={x}"
                    for k, x in enumerate(r, 1)
                    if x is not None
                )
                if re.search(
                    "volt|SYS_VIN|PMIC|power|discharg|back.?driv|reset|PWR|VDD|current|supply|shut.?down|ground|\\bGND\\b|ramp|inrush|sequence|sleep|wake|standby|V[Bb]us",
                    v,
                    re.I,
                ):
                    picks.append(dict(file=p.name, sheet=s.title, row=j, cells=v))
    csvfile(o / "workbook-index.csv", picks)
    bom = {}
    refs = []
    wb = openpyxl.load_workbook(next(i.glob("*BOM*")), read_only=True, data_only=True)
    for n, (part, qty, grp, mpn, maker) in enumerate(wb.active.values, 1):
        if n <= 6:
            continue
        if part or grp:
            refs = re.findall(r"\b[A-Z]+\d+\b", str(grp))
            for ref in refs:
                assert ref not in bom, (n, ref)
                bom[ref] = dict(row=n, description=part, qty=qty, aml=[])
        if mpn or maker:
            for ref in refs:
                bom[ref]["aml"].append([n, maker, mpn])
    nets = defaultdict(dict)
    layout = {}
    with zipfile.ZipFile(next(i.glob("*ascii*"))) as z:
        assert not z.testzip()
        for k, b in enumerate(z.open(z.namelist()[0]), 1):
            if b.startswith(b"A!"):
                header = b
            elif b.startswith(b"S!"):
                if header.startswith(b"A!NET_NAME_SORT!NODE_SORT!"):
                    _, _, _, net, ref, pin, name, *_ = b.decode("latin1").split("!")
                    nets[ref][pin] = dict(net=net, pin_name=name, line=k)
                if header.startswith(b"A!SYM_TYPE!SYM_NAME!REFDES!"):
                    _, _, pkg, ref, side, rot, x, y, *_ = b.decode("latin1").split("!")
                    layout[ref] = [k, pkg, x, y, side, rot]
    odb = {}
    with zipfile.ZipFile(next(i.glob("*ODB*"))) as z:
        assert not z.testzip()
        with tarfile.open(
            fileobj=io.BytesIO(
                z.read(next(n for n in z.namelist() if n.endswith(".tgz")))
            )
        ) as t:

            def read(s):
                (m,) = [m for m in t.getmembers() if m.name.endswith(s)]
                return t.extractfile(m).read().decode("latin1")

            names = [
                line.split()[1]
                for line in read("/eda/data").splitlines()
                if line.startswith("NET ")
            ]
            for side in ["top", "bot"]:
                for ln, line in enumerate(
                    read("/comp_+_" + side + "/components").splitlines(), 1
                ):
                    if line.startswith("CMP "):
                        a = line.split()
                        ref = a[6]
                        odb[ref] = dict(side=side, line=ln, xy=a[2:4], pins={})
                    if line.startswith("TOP "):
                        a = line.split(";")[0].split()
                        if len(a) > 8:
                            odb[ref]["pins"][a[8]] = names[int(a[6])]
    assembly = {}
    for n in [1, 2]:
        for s in (w / f"ASS{n}.txt").read_text().splitlines():
            assembly[s.strip()] = n
    pages = defaultdict(list)
    missing = []
    for page in range(1, 39):
        words = json.loads((w / f"A{page}.json").read_text())
        no = [a[:2] for a in words if a[4] == "NO"]
        for x, y, u, v, ref, *_ in words:
            ref = {"5Q61": "Q61", "1RS502": "RS502"}.get(ref, ref)
            if (
                page in (3, 4, 5)
                and re.fullmatch("[A-L]([1-9]|[1-5][0-9]|6[0-5])", ref)
                and ref != "J3"
                and (page, ref) not in [(5, "J13"), (5, "D34")]
            ):
                continue
            if re.fullmatch("[A-Z]{1,4}[0-9]{1,4}", ref) and (
                ref in bom
                or ref in nets
                or ref in odb
                or ref in layout
                or ref in assembly
            ):
                d = min([math.dist([x, y + 14], a) for a in no] or [999])
                pages[ref].append([page, round(x, 2), round(y, 2), round(d, 2)])
            elif re.fullmatch(r"(?:R|C|Q|U|L|D|FB|J|F)\d+", ref):
                missing.append([page, x, y, ref])
    allrefs = sorted(set(pages) | set(layout) | set(bom) | set(nets) | set(odb))
    rec = {}
    pins = []
    summary = []
    for ref in allrefs:
        if not ref:
            continue
        al = bom.get(ref, {})
        ob = odb.get(ref, {})
        hits = pages[ref]
        near = any(a[-1] < 7 for a in hits)
        pop = (
            ("BOM_LISTED" if not near else "REVIEW_NEAR_MARK")
            if al
            else ("DNP_CANDIDATE" if near else "UNRESOLVED_ABSENT_BOM")
        )
        for pin, data in nets[ref].items():
            other = ob.get("pins", {}).get(pin, "")
            pins.append(
                dict(
                    ref=ref,
                    pin=pin,
                    **data,
                    odb=other,
                    comparison=(
                        "MATCH"
                        if other == data["net"]
                        else "UNMATCHED" if not other else "REVIEW"
                    ),
                )
            )
        rec[ref] = dict(
            schematic=hits,
            bom=al,
            layout=layout.get(ref),
            assembly_page=assembly.get(ref),
            odb=ob,
            allegro=nets[ref],
            population=pop,
        )
        summary.append(
            dict(
                ref=ref,
                population=pop,
                concept_page_x_y_near_mark=json.dumps(hits),
                bom_row=al.get("row"),
                part=al.get("description"),
                AML_row_maker_MPN=json.dumps(al.get("aml", [])),
                assembly_page=assembly.get(ref),
                layout_line_pkg_xy_side_angle=json.dumps(layout.get(ref)),
                odb_side=ob.get("side"),
                odb_line=ob.get("line"),
                pin_nets=" | ".join(
                    f"{p} {n['pin_name']}={n['net']}" for p, n in nets[ref].items()
                ),
            )
        )
    csvfile(o / "pin-crosscheck.csv", pins)
    csvfile(o / "components.csv", summary)
    (w / "ref.json").write_text(json.dumps(rec))
    (w / "unmatched.json").write_text(json.dumps(missing))
    print(
        len(bom),
        len(layout),
        len(odb),
        len(summary),
        len(picks),
        Counter(p["comparison"] for p in pins),
        len(missing),
    )


if __name__ == "__main__":
    run()
