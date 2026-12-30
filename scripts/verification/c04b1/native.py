"""Open only disposable documents in an otherwise empty directory."""

import FreeCAD as App, Part
import json, tempfile, hashlib, os, shutil, zipfile, math
from pathlib import Path

I = Path(os.environ["I"])
O = Path(os.environ["O"])
src = next((I / "base").glob("*.FCStd"))
fit = json.loads((O / "fit.json").read_text())
geom = json.loads((O / "xcaf.json").read_text())
pads = json.loads((I / "base/projection-B-mm.json").read_text())
mounts = list(fit["carrier"].values())[:4]
t = fit["selected"]["t"]


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def points(o):
    return [tuple(v.Point) for v in o.Shape.Vertexes]


def error(a, b):
    assert len(a) == len(b)
    return max(math.dist(i, j) for i, j in zip(a, b))


def table(d):
    return {
        o.Name: dict(
            label=o.Label,
            type=o.TypeId,
            expr=o.ExpressionEngine,
            dependencies=[v.Name for v in o.OutList],
            placement=str(getattr(o, "Placement", getattr(o, "Position", ""))),
        )
        for o in d.Objects
    }


def measure(d, h):
    d.recompute()
    assert (
        abs(d.Study.Separation.Value - h) < 1e-8 and d.Study.StepSHA256 == geom["step"]
    )
    assert all(
        o.isValid() and all(v.Document == d for v in o.OutList) for o in d.Objects
    )
    assert {k: v["expr"] for k, v in table(d).items()} == {
        k: v["expr"] for k, v in tree.items()
    }
    err = {}
    shape = d.Source.Shape
    assert [
        len(getattr(shape, x))
        for x in ["Solids", "Shells", "Faces", "Edges", "Vertexes"]
    ] == [19, 33, 2021, 5531, 3540]
    err["vertices"] = error(points(d.Source), [(x, y, z + h - 8) for x, y, z in start])
    err["source"] = math.dist(d.Source.Placement.Base, (*t, h))
    err["plane"] = error(
        points(d.DatumPlane), [(-9, -9, 0), (-9, 101, 0), (88, -9, 0), (88, 101, 0)]
    )
    err["holes"] = error(
        sorted(points(d.Holes)), sorted((x, y, z) for x, y in mounts for z in (-2, 25))
    )
    # Actual source cylinders, independent of construction lines
    for x, y in mounts:
        assert any(
            isinstance(f.Surface, Part.Cylinder)
            and abs(f.Surface.Radius - 1.75) < 1e-7
            and math.dist(tuple(f.Surface.Center)[:2], (x, y)) < 1e-7
            and abs(f.BoundBox.ZMin - h) < 1e-7
            for f in shape.Faces
        )
    curves = [e.Curve for e in d.Projection.Shape.Edges]
    assert len(curves) == len(d.Projection.Shape.Faces) == len(pads) == 699
    disks = {tuple(round(x, 7) for x in c.Center): c.Radius for c in curves}
    err["pads"] = max(abs(disks[(*p, 0)] - 0.25) for p in pads.values())
    err["thermal"] = max(abs(p[2] - h - 11.18) for p in points(d.TTPFace))
    err["area"] = abs(d.TTPFace.Shape.Area - top["area"])
    err["top"] = abs(shape.BoundBox.ZMax - h - 11.18)
    err["connector"] = abs(
        shape.Solids[connector["index"]].BoundBox.ZMin - h - connector["box"][2]
    )
    for x, y in fit["recesses"]:
        err[str(x)] = min(
            math.dist((x + t[0], y + t[1], h + 0.65), p) for p in points(d.Recesses)
        )
    origins = [
        (0, 0, 0),
        (*fit["carrier"]["J3"], 0),
        (*t, h),
        (fit["S"][0][3] + t[0], fit["S"][1][3] + t[1], h),
        (39.5, 46, h + 11.18),
    ]
    for i in range(15):
        p = origins[i // 3]
        q = list(p)
        q[i % 3] += -8 if i in [10, 11] else 8
        err["axis" + str(i)] = error(
            points(d.getObject("Axis" + (str(i).zfill(3) if i else ""))), [p, q]
        )
    for o in d.Objects:
        if o.TypeId == "App::Annotation":
            err[o.Name] = abs(
                o.Position.z - labels[o.Name] - (h - 8 if o.ExpressionEngine else 0)
            )
    assert max(err.values()) < 1e-6, err
    return err


top = max(
    [p for p in geom["planes"] if p["child"].startswith("320-")],
    key=lambda p: p["area"],
)
(connector,) = [
    dict(s, index=i)
    for i, s in enumerate(geom["solids"])
    if s["child"].startswith("080")
]
before = digest(src)
assert before == "36ee386b564630872e887db32c432830e608106213330403bade51555a5900d5"
with zipfile.ZipFile(src) as z:
    xml = z.read("Document.xml")
    assert not any(
        x in xml
        for x in (b"file://", b"/workspace/", b"PropertyXLink", b'.stp"', b'.step"')
    )
directory = Path(tempfile.mkdtemp(prefix="Fresh native audit ", dir=O.parent))
copy = directory / "Input inspection.FCStd"
shutil.copyfile(src, copy)
d = App.openDocument(str(copy))
tree = table(d)
labels = {o.Name: o.Position.z for o in d.Objects if o.TypeId == "App::Annotation"}
start = points(d.Source)
report = dict(
    source=before,
    tree=tree,
    version=App.Version()[:3],
    occ=Part.OCC_VERSION,
    initial=measure(d, 8),
    cycles=[],
)
for i, h in enumerate([7.85, 8.53, 7.923, 8.15, 7.87, 8.314, 8, 8.53, 7.85, 8]):
    d.Study.Separation = h
    first = measure(d, h)
    d.Source.touch()
    second = measure(d, h)
    dest = directory / f"Round trip {i}.FCStd"
    d.saveAs(str(dest))
    App.closeDocument(d.Name)
    d = App.openDocument(str(dest))
    reopened = measure(d, h)
    report["cycles"].append(
        dict(d=h, first=first, recompute=second, reopen=reopened, sha256=digest(dest))
    )
    print(i, h, max(reopened.values()), flush=True)
App.closeDocument(d.Name)
assert digest(src) == before
(O / "native.json").write_text(json.dumps(report, indent=1))
