"""Independent STEPControl transfer and inspection, then a disposable render mesh."""

import os, json
from pathlib import Path
import numpy as np
from OCP.STEPControl import STEPControl_Reader
from OCP.TColStd import TColStd_SequenceOfAsciiString
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRep import BRep_Tool
import cadquery as cq

w = Path(os.environ["W"])
o = Path(os.environ["O"])
r = STEPControl_Reader()
assert r.ReadFile(str(w / "input/2034560003.stp")).name.endswith("RetDone")
u, a, b = [TColStd_SequenceOfAsciiString() for _ in range(3)]
r.FileUnits(u, a, b)
units = [u.Value(i + 1).ToCString() for i in range(u.Length())]
print(units, flush=True)
assert r.TransferRoots() == 1
s = cq.Shape.cast(r.OneShape())
box = Bnd_Box()
BRepBndLib.AddOptimal_s(s.wrapped, box, False, False)
data = dict(
    units=units,
    roots=r.NbRootsForTransfer(),
    bounds=list(box.Get()),
    solids=len(s.Solids()),
    shells=len(s.Shells()),
    faces=len(s.Faces()),
    vertices=len(s.Vertices()),
    volume=s.Volume(),
    closed=[BRep_Tool.IsClosed_s(h.wrapped) for h in s.Shells()],
)
print(data, flush=True)
spheres = []
for f in s.Faces():
    if f.geomType() == "SPHERE":
        geom = BRepAdaptor_Surface(f.wrapped).Sphere()
        spheres.append([*geom.Location().Coord(), geom.Radius()])
data["sphere_faces"] = len(spheres)
(w / "kernelspheres.json").write_text(json.dumps(spheres))
data["valid"] = s.isValid()
(o / "kernel.json").write_text(json.dumps(data, indent=1))
print(data, flush=True)
vertices, triangles = s.tessellate(0.012, 0.15)
np.savez_compressed(
    w / "connector.npz",
    v=np.array([p.toTuple() for p in vertices]),
    f=np.asarray(triangles),
)
print(len(vertices), len(triangles), flush=True)
