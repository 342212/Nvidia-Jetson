"""Strict interior witnesses for screw/thread representations where Booleans are suspect."""

from pathlib import Path
import FreeCAD as App, Part
import os, json, itertools

O = Path(os.environ["O"])
g = json.loads((O / "xcaf.json").read_text())
d = App.openDocument(str(next(Path(os.environ["I"], "base").glob("*.FCStd"))))
s = d.Source.Shape.Solids
report = []
for j in range(11, 15):
    b = g["solids"][j]["box"]
    assert (
        g["solids"][j]["child"] == "155-0532-000"
        and g["solids"][4]["child"] == "320-1885-000"
    )
    x, y = (b[0] + b[3]) / 2, (b[1] + b[4]) / 2
    rec = dict(i=4, j=j, interior=None)
    for z, r in itertools.product([5.25, 6.26, 6.5, 5.78, 7.2, 4.8], [1.125, -1.125]):
        p = App.Vector(x + r - 1.5, y + 4.25, z + 8)
        if all(s[k].isInside(p, 1e-7, False) for k in [4, j]):
            distances = [s[k].Shells[0].distToShape(Part.Vertex(p))[0] for k in [4, j]]
            if min(distances) > 1e-4:
                rec.update(interior=tuple(p), boundary_mm=distances)
                break
    print(rec, flush=True)
    report.append(rec)
(O / "witness.json").write_text(json.dumps(report, indent=1))
App.closeDocument(d.Name)
