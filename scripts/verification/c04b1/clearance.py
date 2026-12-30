"""Independent BRep checks. Treat the carrier as a plane only."""

import FreeCAD as App, Part
import itertools, json, os
from pathlib import Path

O = Path(os.environ["O"])
I = Path(os.environ["I"])
g = json.loads((O / "xcaf.json").read_text())
fit = json.loads((O / "fit.json").read_text())
V = App.Vector
d = App.openDocument(str(next((I / "base").glob("*.FCStd"))))
d.Study.Separation = 7.85
d.recompute()
solids = d.Source.Shape.Solids
assert len(solids) == 19
plane = d.DatumPlane.Shape
assert plane.BoundBox.ZMax == plane.BoundBox.ZMin == 0
records = []
for k, (s, b) in enumerate(zip(solids, g["solids"])):
    assert abs(s.Volume - b["volume"]) < 0.001, (k, s.Volume, b["volume"])
    assert b["box"][2] + 7.85 > 0
    gap, pairs, _ = s.distToShape(plane)
    assert abs(gap - (b["box"][2] + 7.85)) < 1e-5, (k, gap)
    records.append(
        dict(index=k, part=b["child"], mm=gap, witness=[tuple(p) for p in pairs[0]])
    )
surfaces = [s.distToShape(plane)[0] for s in d.Source.Shape.Shells if not s.isClosed()]
print(surfaces, flush=True)
assert len(surfaces) == 10


def coupled(axis):
    x, y = axis

    def axial(f):
        return (
            abs(f["origin"][0] - x) < 1e-5
            and abs(f["origin"][1] - y) < 1e-5
            and abs(f["axis"][2]) > 0.999999
        )

    # Exact minimum distance from vertical line through full model (no screw assumed).
    u, v = [z + h for z, h in zip(axis, fit["selected"]["t"])]
    line = Part.makeLine(V(u, v, -1), V(u, v, 25))
    gap = min(s.distToShape(line)[0] for s in solids)
    print(axis, gap, flush=True)
    assert abs(gap - 1.75) < 1e-6, gap
    return dict(
        axis_M=axis, min_radius=gap, surfaces=[r for r in g["rounds"] if axial(r)]
    )


bores = [coupled(a) for a in fit["M"]]
# Test internal overlap only between closed bodies whose optimal boxes
# overlap by more than the modeling comparison threshold on all axes.
collisions = []
for i, j in itertools.combinations(range(len(solids)), 2):
    a, b = [g["solids"][k]["box"] for k in (i, j)]
    if min(min(a[k + 3], b[k + 3]) - max(a[k], b[k]) for k in range(3)) <= 1e-6:
        continue
    try:
        common = solids[i].common(solids[j])
    except ValueError as exc:
        collisions.append(dict(i=i, j=j, volume_mm3=None, issue=str(exc)))
        continue
    assert common.isValid()
    collisions.append(dict(i=i, j=j, volume_mm3=sum(s.Volume for s in common.Solids)))
    print(collisions[-1], flush=True)
report = dict(
    d=7.85,
    gaps=records,
    open_distances=surfaces,
    bores=bores,
    overlap_candidates=collisions,
)
(O / "clearance.json").write_text(json.dumps(report, indent=1))
App.closeDocument(d.Name)
