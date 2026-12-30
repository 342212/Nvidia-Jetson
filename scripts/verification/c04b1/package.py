"""Run from the repository root. Package only the explicit private evidence list."""

import json, hashlib, tempfile, zipfile, os, shutil, csv
from pathlib import Path
import fitz
from .controls import evidence, conflicting

I = Path(os.environ["I"])
O = Path(os.environ["O"])
W = O.parent
prefix = "ORION-X64-C04B1-"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(name):
    return json.loads((O / (name + ".json")).read_text())


def verify(path):
    for line in (path / "SHA256SUMS").read_text().splitlines():
        code, file = line.split(maxsplit=1)
        assert sha(path / file) == code, file


sources = json.loads((I / "base/sources.json").read_text())
assert len(sources) == 21
for name, v in sources.items():
    assert sha(I / name) == v["sha256"]
for m in (I / "base", I / "model", I / "artwork/ORION-Footprint-Inspection"):
    verify(m)
assert (
    sha(I / "base.zip")
    == "1c982c26e66129912f8b4e811b4ed1a94133baa4e2d9737d2200f8cf800609b4"
)
assert (
    sha(I / "reference.csv")
    == "c745f35a1a1be727ef6ab00b07afbb9bb74252be11738b3d6027407df0d4be58"
)
evidence(O)
assert len(load("native")["cycles"]) == 10
assert len(load("fit")["alternatives"]) == 48
assert len(load("drills")["hits"]) == 4 and all(
    map(conflicting, load("drills")["hits"].values())
)
checks = load("controls")
assert len(checks) == 21 and all(t["observed"] == t["expected"] for t in checks)
g = load("clearance")
assert len(g["gaps"]) == 19 and min(v["mm"] for v in g["gaps"]) > 3.073
pairs = g["overlap_candidates"]
positive = {(p["i"], p["j"]) for p in pairs if p["volume_mm3"] and p["volume_mm3"] > 0}
unknown = {(p["i"], p["j"]) for p in pairs if p["volume_mm3"] is None}
strict = {
    (p["i"], p["j"])
    for p in load("witness")
    if p["interior"] and min(p["boundary_mm"]) > 0.031
}
assert (
    len(pairs) == 58
    and len(positive) == 13
    and len(positive | strict) == 17
    and len(unknown) == 3
    and unknown <= strict
)
assert {(p["i"], p["j"]) for p in load("retry")} == unknown
with fitz.open(O / (prefix + "Audit.pdf")) as pdf:
    assert len(pdf) == 10
    for p in pdf:
        assert "HOLD" in p.get_text()
        assert not p.get_images()
        assert all(p.rect.contains(fitz.Rect(*b[:4])) for b in p.get_text("blocks"))
with (O / (prefix + "Tolerances.csv")).open() as f:
    rows = list(csv.reader(f))
    assert len(rows) == 31 and all(len(v) == 10 for v in rows)
(O / "input-digests.json").write_text(
    json.dumps(
        {n: sha(I / n) for n in sorted([*sources, "base.zip", "reference.csv"])},
        indent=1,
    )
)
for p in Path("validation").glob("C04B1_*.csv"):
    shutil.copyfile(p, O / p.name)
shutil.copyfile(
    "engineering/reviews/C04-B1_MOUNTING_INTERFACE.md",
    O / (prefix + "Mounting-Correction-v1.md"),
)
names = [
    n + ".json"
    for n in "xcaf fit native kicad interval drills clearance retry witness controls input-digests".split()
]
names += [
    prefix + n
    for n in [
        "Audit.pdf",
        "Tolerances.csv",
        "Registration.json",
        "Mounting-Correction-v1.md",
    ]
]
names += [
    "C04B1_" + n + ".csv"
    for n in ["acceptance_matrix", "findings", "remaining_evidence"]
]
manifest = O / "SHA256SUMS"
manifest.write_text("".join(f"{sha(O/f)}  {f}\n" for f in sorted(names)))
verify(O)
path = W / (prefix + "Evidence.zip")
with zipfile.ZipFile(path, "x", compression=zipfile.ZIP_DEFLATED) as archive:
    for f in sorted(names + ["SHA256SUMS"]):
        archive.write(O / f, f)
with zipfile.ZipFile(path) as archive:
    assert archive.testzip() is None and set(archive.namelist()) == set(
        names + ["SHA256SUMS"]
    )
    fresh = Path(tempfile.mkdtemp(dir=W, prefix="Independent archive check "))
    archive.extractall(fresh)
    verify(fresh)
    evidence(fresh)
    assert sha(fresh / "SHA256SUMS") == sha(manifest)
(W / "SHA256SUMS").write_text(
    "".join(
        f"{sha(p)}  {p.relative_to(W)}\n"
        for p in [path, manifest] + [O / f for f in sorted(names)]
    )
)
print(len(names), sha(path), sha(manifest))
