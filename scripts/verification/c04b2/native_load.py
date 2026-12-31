"""Read-only load-location sensitivity from the C04-A inspection assembly."""

from pathlib import Path
import os, hashlib, json, math, shutil, tempfile
import FreeCAD as App, Part

b = Path(os.environ["B"])
out = Path(os.environ["O"])
(src,) = (b / "Controlled inputs/base").glob("*.FCStd")
h = hashlib.sha256(src.read_bytes()).hexdigest()
assert h == "36ee386b564630872e887db32c432830e608106213330403bade51555a5900d5"
with tempfile.TemporaryDirectory(dir=out.parent, prefix="Load study ") as td:
    p = Path(td) / src.name
    shutil.copyfile(src, p)
    doc = App.openDocument(str(p))
    doc.recompute()
    points = [tuple(e.Curve.Center) for e in doc.Projection.Shape.Edges]
    assert len(points) == 699 and all(abs(z) < 1e-8 for x, y, z in points)
    center = [math.fsum(v[i] for v in points) / len(points) for i in [0, 1]]
    j = list(doc.Axis003.Shape.Vertexes[0].Point)[:2]
    axes = sorted({tuple(v.Point)[:2] for v in doc.Holes.Shape.Vertexes})
    assert (
        axes == [(0.0, 0.0), (0.0, 92.0), (79.0, 0.0), (79.0, 92.0)]
        and math.dist(j, [39.5, 71.565]) < 1e-7
    )
    ref = json.loads((b / "evidence/kicad.json").read_text())["nm"]
    check = [
        j[i] + (1, -1)[i] * sum(a[i] for a in ref.values()) / 699000000 for i in [0, 1]
    ]
    assert math.dist(check, center) < 1e-9
    bmid = [(max(v[i] for v in points) + min(v[i] for v in points)) / 2 for i in [0, 1]]
    result = dict(
        source=h,
        version=App.Version()[:3],
        axes=axes,
        J3=j,
        area_midpoint=bmid,
        land_centroid=center,
        check=check,
        all_equal_load_assumption=True,
    )
    App.closeDocument(doc.Name)
    assert hashlib.sha256(src.read_bytes()).hexdigest() == h
    (out / "native_load.json").write_text(json.dumps(result, indent=1))
    print(result)
