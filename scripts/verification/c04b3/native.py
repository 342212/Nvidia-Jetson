"""Read the TraceParts exchange file with FreeCAD and cache an unmodified BRep."""

import os, hashlib, json
from pathlib import Path
import FreeCAD as App, Part
from collections import Counter

src = Path(os.environ["I"]) / "2034560003.stp"
w = Path(os.environ["W"])
o = Path(os.environ["O"])
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "af99d9fe2f479d0eedb352983c0de541384bd5212342aad2131bfb2dcc82b2bd"
)
s = Part.read(str(src))


def bounds(b):
    return [b.XMin, b.YMin, b.ZMin, b.XMax, b.YMax, b.ZMax]


print(s.ShapeType, bounds(s.BoundBox), flush=True)
s.exportBrep(str(w / "native.brp"))
rec = dict(
    version=App.Version()[:3],
    occ=Part.OCC_VERSION,
    bounds=bounds(s.optimalBoundingBox(False, False)),
    topology={
        k: len(getattr(s, k))
        for k in ("Solids", "Shells", "Faces", "Edges", "Vertexes")
    },
    closed=[a.isClosed() for a in s.Shells],
    volume=s.Volume,
)
print(rec, flush=True)
faces = []
for i, f in enumerate(s.Faces):
    t = f.Surface
    kind = type(t).__name__
    entry = dict(index=i, kind=kind, b=bounds(f.BoundBox), area=f.Area)
    if kind in ["Cylinder", "Sphere", "Cone"]:
        entry.update(c=tuple(t.Center), r=t.Radius)
    if kind in ["Cylinder", "Cone", "Plane"]:
        entry.update(axis=tuple(t.Axis))
    if kind == "Plane":
        entry.update(normal=tuple(f.normalAt(0, 0)))
    faces.append(entry)
rec["surfaces"] = Counter(x["kind"] for x in faces)
(w / "faces.json").write_text(json.dumps(faces))
print(rec["surfaces"], flush=True)
rec["valid"] = s.isValid()
rec["invalid_faces"] = [x for x, f in enumerate(s.Faces) if not f.isValid()]
(o / "native.json").write_text(json.dumps(rec, indent=1))
print(rec["valid"], len(rec["invalid_faces"]), flush=True)
