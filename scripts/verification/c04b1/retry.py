"""Retry FreeCAD null results on the STEP itself. Never map failures to zero."""

import json, os
from pathlib import Path
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.TopTools import TopTools_ListOfShape
import cadquery as cq

I = Path(os.environ["I"])
O = Path(os.environ["O"])
shapes = cq.importers.importStep(str(next(I.glob("*.stp")))).solids().vals()
data = json.loads((O / "clearance.json").read_text())
g = json.loads((O / "xcaf.json").read_text())
results = []
for row in data["overlap_candidates"]:
    if row["volume_mm3"] is not None:
        continue
    pair = []
    for k in [row["i"], row["j"]]:
        s = g["solids"][k]
        # Identify the instance by position and volume, independent of import order.
        options = [v for v in shapes if abs(v.Volume() - s["volume"]) < 0.0001]
        (picked,) = [
            v
            for v in options
            if all(
                s["box"][i] - 1e-4 <= c <= s["box"][i + 3] + 1e-4
                for i, c in enumerate(v.Center().toTuple())
            )
        ]
        pair.append(picked)
    a, b = pair
    result = dict(i=row["i"], j=row["j"], distance=a.distance(b), attempts=[])
    for eps in (0.0, 0.000001):
        op = BRepAlgoAPI_Common()
        x, y = TopTools_ListOfShape(), TopTools_ListOfShape()
        x.Append(b.wrapped)
        y.Append(a.wrapped)
        op.SetArguments(x)
        op.SetTools(y)
        op.SetNonDestructive(True)
        if eps:
            op.SetFuzzyValue(eps)
        op.Build()
        record = dict(extra_fuzzy=eps, done=op.IsDone(), volume=None)
        if op.IsDone() and not op.Shape().IsNull():
            hit = cq.Shape.cast(op.Shape())
            if hit.isValid():
                record["volume"] = sum(s.Volume() for s in hit.Solids())
        result["attempts"].append(record)
    results.append(result)
    print(result, flush=True)
(O / "retry.json").write_text(json.dumps(results, indent=1))
