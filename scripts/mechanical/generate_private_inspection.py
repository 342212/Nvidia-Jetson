"""Create the private, editable FreeCAD study and tessellate the imported B-rep."""

import csv, hashlib, json, sys
from pathlib import Path

import FreeCAD as App
import FreeCADGui as Gui
import Part, MeshPart
from inspect_module_step import require, SHA
from solve_rigid_registration import PREFIX

LEDGER = "c745f35a1a1be727ef6ab00b07afbb9bb74252be11738b3d6027407df0d4be58"
V = App.Vector
palette = [
    "294f5a",
    "12665f",
    "303844",
    "5c7482",
    "b6cad2",
    "d29258",
    "7e93a9",
    "a5b8c5",
    "da915b",
    "da915b",
    "708699",
] + ["495666"] * 8


def color(c):
    return tuple(int(c[j : j + 2], 16) / 255 for j in (0, 2, 4))


def sections(s, out):
    data = []
    for normal, pos in [("Y", 35.25), ("X", 41.0)]:
        # Finite cutting planes in native M. Preserve holes as inner wires.
        u = 0 if normal == "Y" else 1
        point = lambda a, z: V(a, pos, z) if u == 0 else V(pos, a, z)
        points = [
            point(a, z)
            for a, z in ((-20, -10), (110, -10), (110, 20), (-20, 20), (-20, -10))
        ]
        plane = Part.Face(Part.makePolygon(points))
        profiles = []

        def project(p):
            return [round(p[u], 6), round(p.z, 6)]

        for i, solid in enumerate(s.Solids):
            cut = solid.common(plane)
            for face in cut.Faces:
                profiles.append(
                    dict(
                        index=i,
                        fill=palette[i],
                        rings=[
                            [project(p) for p in wire.discretize(Deflection=0.004)]
                            for wire in face.Wires
                        ],
                    )
                )
        trace = [
            [project(p) for p in edge.discretize(Deflection=0.004)]
            for edge in s.Shells[3].section(plane).Edges
        ]
        require(len(profiles) > 3, "missing section")
        data.append(dict(normal=normal, position=pos, faces=profiles, open_edges=trace))
    (out / "sections.json").write_text(json.dumps(data))


def mesh(shape, out):
    data = []
    solids = shape.Solids
    owned = [s for t in solids for s in t.Shells]
    objects = solids + [s for s in shape.Shells if not any(s.isSame(t) for t in owned)]
    for index, obj in enumerate(objects):
        verts, tri = MeshPart.meshFromShape(
            Shape=obj.copy(),
            LinearDeflection=0.045,
            AngularDeflection=0.32,
            Relative=False,
        ).Topology
        if not tri:
            continue
        data.append(
            dict(
                index=index,
                vertices=[[round(x, 6) for x in v] for v in verts],
                faces=tri,
            )
        )
    (out / "mesh.json").write_text(json.dumps(data, separators=(",", ":")))
    print(
        "Mesh bodies",
        len(data),
        "triangles",
        sum(len(g["faces"]) for g in data),
        flush=True,
    )


def generate(step, ledger, out, raw):
    require(hashlib.sha256(step.read_bytes()).hexdigest() == SHA, "unverified STEP")
    require(
        hashlib.sha256(ledger.read_bytes()).hexdigest() == LEDGER,
        "unverified C03-D reference",
    )
    frames = json.loads((out / (PREFIX + "Coordinate-Frames.json")).read_text())
    require(
        frames["status"] == "PROVISIONAL_XY" and not frames["physical_registration"],
        "status",
    )
    measured = json.loads((out / "inspection.json").read_text())
    shift = frames["matrices_at_d_zero"]["B_from_M"]
    x, y = shift[0][3], shift[1][3]
    pts = {}
    with ledger.open() as f:
        for row in csv.DictReader(f):
            pts[row["id"]] = [
                round(39.5 + int(row["x_nm"]) / 1e6, 6),
                round(71.565 - int(row["y_nm"]) / 1e6, 6),
            ]
    require(len(pts) == 699, "C03-D input")
    (raw / "pads.json").write_text(json.dumps(pts))
    shape = Part.read(str(step))
    require(shape.isValid() and len(shape.Faces) == 2021, "STEP")
    sections(shape, raw)
    mesh(shape, raw)
    Gui.showMainWindow()
    Gui.getMainWindow().hide()
    doc = App.newDocument("ORION_C04A")
    doc.Label = "ORION-X64   /   C04-A   /   PROVISIONAL ONLY"
    study = doc.addObject("App::VarSet", "Study")
    study.Label = "01   |   Adjust separation (mm)"
    study.addProperty(
        "App::PropertyLength",
        "Separation",
        "Reference",
        "PCB face distance, not a verified seating height",
    )
    study.Separation = 8
    for name, value in dict(
        Status="REFERENCE ONLY  /  GATE 9 HOLD",
        StepSHA256=SHA,
        Datum="B = A at MEC17, +Z toward module",
        SupplierModels="UNAVAILABLE",
        InstalledMate="UNVERIFIED",
    ).items():
        study.addProperty("App::PropertyString", name, "Evidence")
        setattr(study, name, value)
        study.setEditorMode(name, 1)

    def group(name, label):
        g = doc.addObject("App::DocumentObjectGroup", name)
        g.Label = label
        return g

    module = group("Module", "02   |   SKU0 STEP   ·   moves with d")
    base = group("Carrier", "03   |   B / F   ·   fixed reference")
    marks = group("Datums", "04   |   Datum axes and frames")
    uncertainty = group("Limits", "05   |   Open support limits")

    def feature(g, name, label, geo, c, alpha=0, move=False):
        f = doc.addObject("Part::Feature", name)
        f.Label = label
        f.Shape = geo
        v = f.ViewObject
        v.ShapeColor = color(c)
        v.LineColor = color(c)
        v.PointColor = color(c)
        v.LineWidth = 2
        v.DisplayMode = "Shaded" if geo.Faces else "Wireframe"
        v.Transparency = alpha
        if move:
            f.setExpression("Placement.Base.z", "Study.Separation")
        g.addObject(f)
        return f

    obj = feature(
        module,
        "Source",
        "NVIDIA   /   SKU0 simplified   /   19 solids + surface geometry",
        shape,
        "adbfcb",
    )
    obj.Placement = App.Placement(V(x, y, 0), App.Rotation())
    obj.setExpression("Placement.Base.z", "Study.Separation")
    colors = {
        face.hashCode(): color(palette[i])
        for i, body in enumerate(shape.Solids)
        for face in body.Faces
    }
    obj.ViewObject.DiffuseColor = [
        colors.get(f.hashCode(), color("95afbf")) for f in shape.Faces
    ]
    feature(
        base,
        "DatumPlane",
        "Z = 0   /   reference plane only, no board outline",
        Part.makePlane(97, 110, V(-9, -9, 0)),
        "4aa59c",
        80,
    )
    lands = [
        Part.Face(Part.Wire(Part.makeCircle(0.25, V(a, b, 0)))) for a, b in pts.values()
    ]
    feature(
        base,
        "Projection",
        "H to F   /   699 nominal copper projections",
        Part.makeCompound(lands),
        "f7ad28",
    )
    axes = [
        Part.makeLine(V(a + x, b + y, -2), V(a + x, b + y, 25))
        for a, b in measured["axes"]
    ]
    feature(
        marks,
        "Holes",
        "MEC17 / 15 / 14 / 16   ·   axis lines only",
        Part.makeCompound(axes),
        "008b9a",
    )
    north = measured["notch_centers"]
    targets = [V(a + x, b + y, 0) for a, b in north] + [V(39.5, 71.56, 0)]
    feature(
        module,
        "Recesses",
        "S   /   projected notch centers and midpoint",
        Part.makeCompound(
            [Part.makeSphere(0.65, p) for p in targets]
            + [Part.makeLine(targets[0], targets[1])]
        ),
        "e84040",
        0,
        True,
    )

    def note(g, name, pt, txt, move=False):
        f = doc.addObject("App::Annotation", name)
        f.Position = V(*pt)
        f.LabelText = [txt]
        f.Label = txt
        f.ViewObject.FontSize = 11
        f.ViewObject.TextColor = color("125678")
        if move:
            f.setExpression("Position.z", "Study.Separation + %s mm" % pt[2])
        g.addObject(f)

    for n, p, zsign, moving in [
        ("B / A", (0, 0, 0), 1, False),
        ("H / F / C proxy", (39.5, 71.565, 0), 1, False),
        ("M", (x, y, 0), 1, True),
        ("S", (39.5, 71.56, 0), -1, True),
        ("T", (39.5, 46, 11.18), 1, True),
    ]:
        o = V(*p)
        for v, c, axis in [
            (V(8, 0, 0), "db4448", "X"),
            (V(0, 8 * zsign, 0), "1ba975", "Y"),
            (V(0, 0, 8 * zsign), "4285f4", "Z"),
        ]:
            feature(
                marks,
                "Axis",
                n + "   /   +" + axis,
                Part.makeLine(o, o + v),
                c,
                0,
                moving,
            )
        note(marks, "FrameLabel", (p[0] - 4, p[1] - 3, p[2] + 1), n, moving)
    for z, c, txt in [
        (7.85, "1a9273", "7.85 ref"),
        (8.15, "1a9273", "8.15 ref"),
        (7.87, "cc4262", "7.87 support"),
        (8.53, "cc4262", "8.53 support"),
    ]:
        feature(uncertainty, "Level", txt, Part.makeLine(V(90, 10, z), V(90, 82, z)), c)
    note(
        uncertainty,
        "Warning",
        (0, -13, 1),
        "C04-A    /    PROVISIONAL XY    /    Z UNVERIFIED    /    GATE 9 HOLD",
    )
    doc.recompute()
    for o in doc.Objects:
        require("Invalid" not in o.State, o.Name + str(o.State))
    Gui.activeDocument().activeView().viewAxonometric()
    Gui.activeDocument().activeView().fitAll()
    target = out / (PREFIX + "Mechanical-Inspection.FCStd")
    require(not target.exists(), "use a fresh destination")
    doc.saveAs(str(target))
    App.closeDocument(doc.Name)
    print("Saved", target, flush=True)


if __name__ == "__main__":
    generate(*[Path(v).resolve() for v in sys.argv[1:]])
