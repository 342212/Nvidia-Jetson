"""Reopen the delivered document and test motion and strict BRep interior witnesses."""

import FreeCAD as App, Part, os, json, math, hashlib, zipfile
from pathlib import Path

b, o, w = [Path(os.environ[k]) for k in ("B", "O", "W")]
src = next(o.glob("*.FCStd"))
with zipfile.ZipFile(src) as z:
    assert not z.testzip() and "GuiDocument.xml" in z.namelist()
d = App.openDocument(str(src))
r = json.loads(next(o.glob("*-Registration.json")).read_text())
assert d.Study.Separation.Value == 8 and d.CarrierSolid.StepDigest == r["source"]
assert d.Study.StepSHA256 == json.loads((b / "evidence/fit.json").read_text())["step"]


def pts(s):
    return [tuple(v.Point) for v in s.Vertexes]


def err(a, b):
    assert len(a) == len(b)
    return max(map(math.dist, a, b))


start = pts(d.Source.Shape)
fixed = pts(d.CarrierSolid.Shape)
assert len(fixed) == 31904 and len(start) == 3540


def inside(s, p):
    return s.isInside(App.Vector(*p), 1e-7, False)


def box(s):
    a = s.optimalBoundingBox(False, False)
    return [a.XMin, a.YMin, a.ZMin, a.XMax, a.YMax, a.ZMax]


shape = d.CarrierSolid.Shape
bounds = box(shape)
assert math.dist(bounds, [7.15, 60.565, 0, 71.85, 82.565, 7.9087416587]) < 1e-6
witness = [[10.97, 78.992, 6.41], [39.51, 78.31, 7.01], [39.51, 72.165, 7.01]]
assert all(inside(shape, p) for p in witness)
sweep = []
for h in (7.85, 7.87, 8.0, 8.15, 8.20, 8.53, 8.0):
    d.Study.Separation = h
    d.recompute()
    assert all(obj.isValid() for obj in d.Objects)
    sol = d.Source.Shape.Solids
    assert len(sol) == 19
    board, conn, cover = sol[1], sol[2], sol[10]
    circles = {
        tuple(round(v, 6) for v in e.Curve.Center): e.Curve.Radius
        for e in d.Projection.Shape.Edges
    }
    assert len(circles) == len(d.Projection.Shape.Faces) == 699
    gap = box(board)[2] - bounds[5]
    end = box(conn)
    errors = dict(
        module=err(pts(d.Source.Shape), [(x, y, z + h - 8) for x, y, z in start]),
        carrier=err(pts(d.CarrierSolid.Shape), fixed),
        pads=max(
            abs(circles[(*[round(x, 6) for x in p["B"]], 0)] - 0.25)
            for p in r["records"].values()
        ),
        axis=math.dist(pts(d.Axis009.Shape)[0], (39.5, 71.56, h)),
        pivot=math.dist(pts(d.Axis003.Shape)[0], (39.5, 71.565, 0)),
        plane=max(abs(v[2]) for v in pts(d.DatumPlane.Shape)),
        guide=abs(d.Study.GuideToBoard.Value - gap),
        thermal=abs(d.Study.TtpElevation.Value - h - 11.18),
        ttp=abs(box(d.TTPFace.Shape)[5] - h - 11.18),
    )
    assert max(errors.values()) < 1e-6, errors
    # A signed gap is exact on the PCB underside only where the high points face board material.
    board_points = []
    for x in (7.95, 71.05):
        assert inside(board, [x, 61.365, h + 0.001])
        if gap < 0:
            p = [x, 61.365, h - gap / 2]
            assert inside(board, p) and inside(shape, p)
            board_points.append(p)
    common = [inside(conn, p) for p in witness]
    print(h, gap, common, board_points, flush=True)
    sweep.append(
        dict(
            d=h,
            errors_mm=errors,
            guide_to_pcb_mm=gap,
            board_interior_points=board_points,
            proxy_box=end,
            proxy_to_plane_mm=end[2],
            cover_to_plane_mm=box(cover)[2],
            proxy_axial_box_overlap_mm=min(bounds[5], end[5]) - end[2],
            proxy_shared_interior=common,
        )
    )
assert all(p["proxy_shared_interior"][0] for p in sweep)
App.closeDocument(d.Name)
(o / "motion.json").write_text(
    json.dumps(
        dict(
            assembly=hashlib.sha256(src.read_bytes()).hexdigest(),
            carrier_box=bounds,
            probe_B_mm=witness,
            sweep=sweep,
            scope="Rigid solids only. First probe outside the pickup pad. No functional interference or engagement determination.",
        ),
        indent=1,
    )
)
