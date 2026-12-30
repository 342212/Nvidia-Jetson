"""Cross-reference every hit at the mounting axes, including other owners."""

from pathlib import Path
import io, zipfile, tarfile, re, json, os
import openpyxl

O = Path(os.environ["O"])
I = Path(os.environ["I"])
fit = json.loads((O / "fit.json").read_text())
axes = {n: tuple(p) for n, p in fit["carrier"].items() if n != "J3"}
hits = {n: dict(allegro=set(), odb=[], nc=[]) for n in axes}
with zipfile.ZipFile(next(I.glob("*ascii*zip"))) as z:
    for line in z.open(z.namelist()[0]):
        if b"!PIN!" not in line or not (
            b"NTH_600P!" in line or b"PTH_500C275P_005TOL!" in line
        ):
            continue
        r = line.decode("latin1").split("!")
        if r[5:7] != ["PIN", "SOLDERMASK_TOP"]:
            continue
        for name, pt in axes.items():
            if pt == tuple(map(float, r[10:12])):
                hits[name]["allegro"].add((r[4], r[3], r[23]))
with zipfile.ZipFile(next(I.glob("*ODB*zip"))) as z:
    with tarfile.open(
        fileobj=io.BytesIO(z.read(next(n for n in z.namelist() if n.endswith(".tgz"))))
    ) as t:
        (f,) = [m for m in t if m.name.endswith("/steps/cad/layers/drill/features")]
        raw = t.extractfile(f).read().decode("latin1")
        assert "UNITS=MM" in raw
        types = dict(re.findall(r"^\$(\d+) r(\d+)$", raw, re.M))
        geoms = dict(re.findall(r"^&(\d+) (\S+)$", raw, re.M))
        for line in raw.splitlines():
            if not line.startswith("P "):
                continue
            r = line.split()
            for name, pt in axes.items():
                if pt == tuple(map(float, r[1:3])):
                    id = re.search(r"1=(\d+),", line)[1]
                    hits[name]["odb"].append((types[r[3]], geoms[id]))
with zipfile.ZipFile(next(I.glob("*Gerber*zip"))) as z:
    data = z.read("ncdrill-1-10.tap").decode("ascii").replace("\r", "")
assert "METRIC,TZ" in data and "G90" in data
tools = dict(re.findall(r"^;(T\d+) Holesize [^=]+ = (.*)$", data, re.M))
for tool in ["T10", "T22"]:
    block = data.split("\n" + tool + "\n")[1].splitlines()
    xy = {}
    for line in block:
        if line.startswith(("T", "M")):
            break
        assert re.fullmatch(r"(?:[XY]-?\d+)+", line)
        xy.update({a: int(b) / 10000 for a, b in re.findall(r"([XY])(-?\d+)", line)})
        (n,) = [n for n, p in axes.items() if p == (xy["X"], xy["Y"])]
        hits[n]["nc"].append(tool)
for n, h in hits.items():
    h["allegro"] = sorted(h["allegro"])
    assert len(h["allegro"]) == 2 and {r[0] for r in h["allegro"]} == {n, "MEC25"}, h
    assert sorted(h["odb"]) == [
        ("2750", "PTH_500C275P_005TOL"),
        ("6000", "NTH_600P"),
    ], h
    assert h["nc"] == ["T10", "T22"]
book = openpyxl.load_workbook(next(I.glob("*xlsx")), read_only=True)
refs = {n: [] for n in [*axes, "MEC25", "J3"]}
for sheet in book:
    for i, row in enumerate(sheet.values, 1):
        for n in refs:
            if re.search(r"\b" + n + r"\b", str(row)):
                refs[n].append([sheet.title, i])
print(hits["MEC17"], refs)
(O / "drills.json").write_text(
    json.dumps(
        dict(
            axes=axes,
            hits=hits,
            tools={k: tools[k] for k in ["T10", "T22"]},
            bom_rows=refs,
        ),
        indent=1,
    )
)
