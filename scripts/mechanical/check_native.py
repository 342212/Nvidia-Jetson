"""Round trip all five native cases without saving into the source directory."""

import csv, hashlib, json, sys
from pathlib import Path

import FreeCAD as App
import Part
import numpy as np

from inspect_module_step import require, SHA


def vertices(s, offset):
    return np.array([tuple(v.Point) for v in s.Vertexes]) - offset


def read(d, expected_d, source_vertices, pads):
    d.recompute()
    require(
        all("Invalid" not in v.State and "Error" not in v.State for v in d.Objects),
        "recompute",
    )
    require(abs(d.Study.Separation.Value - expected_d) < 1e-9, "parameter")
    require(d.Study.StepSHA256 == SHA and "HOLD" in d.Study.Status, "source metadata")
    shape = d.Source.Shape
    require(
        shape.isValid()
        and [len(v) for v in (shape.Solids, shape.Shells, shape.Faces, shape.Edges)]
        == [19, 33, 2021, 5531],
        "original topology",
    )
    require(abs(d.Source.Placement.Rotation.Angle) < 1e-9, "module rotation")
    require(
        np.allclose(
            tuple(d.Source.Placement.Base), [-1.5, 4.25, expected_d], atol=1e-9, rtol=0
        ),
        "module offset",
    )
    # B-rep persistence may reorder vertices. Compare sorted coordinates at one nm.
    v = vertices(shape, [-1.5, 4.25, expected_d])
    require(sorted(map(tuple, v.round(6))) == source_vertices, "source vertices")
    c = shape.Solids[1]
    holes = set()
    for f in c.Faces:
        g = f.Surface
        if isinstance(g, Part.Cylinder) and abs(g.Radius - 1.75) < 1e-7:
            holes.add((round(g.Center.x, 6), round(g.Center.y, 6)))
    target = {(x, y) for x in (0, 79) for y in (0, 92)}
    require(holes == target, "mounting alignment")
    require(
        {(v.X, v.Y, v.Z) for v in d.Holes.Shape.Vertexes}
        == {(x, y, z) for x, y in target for z in (-2, 25)},
        "axis movement",
    )
    require(
        {tuple(v.Point) for v in d.DatumPlane.Shape.Vertexes}
        == {(x, y, 0) for x in (-9, 88) for y in (-9, 101)},
        "carrier movement",
    )
    land = []
    for face in d.Projection.Shape.Faces:
        curve = face.Edges[0].Curve
        require(
            abs(curve.Radius - 0.25) < 1e-9 and abs(curve.Axis.z - 1) < 1e-9,
            "projection radius or normal",
        )
        land.append(tuple(round(k, 6) for k in curve.Center))
    require(len(land) == 699 and set(land) == pads, "projection movement")
    require(
        abs(d.Recesses.Placement.Base.z - expected_d) < 1e-9
        and abs(d.Spacing.Position.z - expected_d) < 1e-9,
        "expression propagation",
    )
    require(
        abs(d.TTPFace.Shape.CenterOfMass.z - expected_d - 11.18) < 1e-6,
        "thermal reference",
    )
    return dict(
        d_mm=expected_d,
        pads=len(land),
        axis_coincidences=len(holes),
        ttp_z_mm=round(d.TTPFace.Shape.CenterOfMass.z, 6),
        vertices=len(v),
        faces=len(shape.Faces),
        valid=True,
        errors=0,
    )


def test(fc, step, table, tmp):
    require(hashlib.sha256(step.read_bytes()).hexdigest() == SHA, "source hash")
    source = Part.read(str(step))
    vs = sorted(map(tuple, vertices(source, [0, 0, 0]).round(6)))
    with table.open() as f:
        pads = {
            (
                round(39.5 + int(r["x_nm"]) / 1e6, 6),
                round(71.565 - int(r["y_nm"]) / 1e6, 6),
                0,
            )
            for r in csv.DictReader(f)
        }
    tmp.mkdir()
    report = []
    for d in (7.85, 7.87, 8.0, 8.15, 8.53):
        doc = App.openDocument(str(fc))
        require(doc.Study.Separation.Value == 8.0, "nominal file")
        doc.Study.Separation = d
        before = read(doc, d, vs, pads)
        other = tmp / f"Case {d:.2f}.FCStd"
        doc.saveAs(str(other))
        App.closeDocument(doc.Name)
        doc = App.openDocument(str(other))
        after = read(doc, d, vs, pads)
        require(before == after, "save/reopen mismatch")
        doc.Study.Separation = 8.53 if d != 8.53 else 7.85
        doc.recompute()
        require(
            abs(doc.Source.Placement.Base.z - doc.Study.Separation.Value) < 1e-9,
            "edit after reopen",
        )
        App.closeDocument(doc.Name)
        report.append(dict(**before, reopened=True, editable=True))
        print(d, "passed", flush=True)
    (tmp / "native.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    test(*(Path(p).resolve() for p in sys.argv[1:]))
