"""Build a separate FCStd from the C04-A sealed master, preserving view properties."""

import os, json, shutil, hashlib, tempfile
from pathlib import Path
import FreeCAD as App, FreeCADGui as Gui, Part

w, o, b = [Path(os.environ[k]) for k in ("W", "O", "B")]
src = next((b / "Controlled inputs/base").glob("*.FCStd"))
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "36ee386b564630872e887db32c432830e608106213330403bade51555a5900d5"
)
r = json.loads(next(o.glob("*-Registration.json")).read_text())
out = o / (os.environ["P"] + "-Mating-Inspection.FCStd")
assert not out.exists()
Gui.showMainWindow()
Gui.getMainWindow().hide()
with tempfile.TemporaryDirectory(dir=w) as tmp:
    copy = Path(tmp) / "derived.FCStd"
    shutil.copyfile(src, copy)
    d = App.openDocument(str(copy))
    d.Study.Separation = 8
    d.Warning.Label = "C04-B3   /   FREE BALL TANGENCY ONLY   /   GATE 9 HOLD"
    d.Warning.LabelText = ["C04-B3   /   HOLD    •    Free tangent study"]
    d.Source.Label = "NVIDIA SKU0   /   simplified, includes 080-1502-000_4"
    d.Source.ViewObject.Transparency = 68
    d.Source.ViewObject.DisplayMode = "Shaded"
    d.ConnectorFrame.Label = "J3   /   measured carrier notch frame"
    d.Holes.Label = "Construction axes only   /   A05 drill conflict"
    d.Limits.addProperty("App::PropertyString", "Candidate", "Qualification")
    d.Limits.Candidate = (
        "204843-0001 candidate only. Mate STEP absent. No geometry added."
    )
    d.Limits.addProperty("App::PropertyString", "Installed", "Qualification")
    d.Limits.Installed = (
        "Unknown. Resolve BOM annotation 203456-0002 and installed suffix."
    )
    d.Limits.addProperty("App::PropertyString", "Support", "Qualification")
    d.Limits.Support = "MEC25 and M2/M3 unresolved. No hardware release."
    group = d.addObject("App::DocumentObjectGroup", "MatingStudy")
    group.Label = "06   |   Fixed 203456-0003 and free seating references"
    part = d.addObject("Part::Feature", "CarrierSolid")
    group.addObject(part)
    part.Shape = Part.read(str(w / "native.brp"))
    part.Label = "203456-0003   /   TraceParts   /   pickup pad included"
    part.addProperty("App::PropertyString", "StepDigest", "Evidence")
    part.StepDigest = r["source"]
    mat = App.Matrix()
    (mat.A11, mat.A12), (mat.A21, mat.A22) = r["R"]
    mat.A14, mat.A24, mat.A34 = r["t"]
    part.Placement = App.Placement(mat)
    part.ViewObject.ShapeColor = (0.96, 0.55, 0.12)
    part.ViewObject.DisplayMode = "Shaded"
    part.ViewObject.Deviation = 0.15
    ztop = part.Shape.optimalBoundingBox(False, False).ZMax
    for name, label, z in [
        ("Tangent", "Ball tangent   /   free, no solder model", 0),
        ("GuideLimit", "Upper extent   /   guide limit", ztop),
    ]:
        ref = d.addObject("Part::Feature", name)
        ref.Label = label
        ref.Shape = Part.makePolygon(
            [
                App.Vector(x, y, z)
                for x, y in [
                    (7.15, 60.565),
                    (71.85, 60.565),
                    (71.85, 82.565),
                    (7.15, 82.565),
                    (7.15, 60.565),
                ]
            ]
        )
        group.addObject(ref)
        ref.ViewObject.LineColor = (0.94, 0.28, 0.13)
        ref.Visibility = False
    for name, expression in [
        ("GuideToBoard", "Study.Separation - %.12f mm" % ztop),
        ("TtpElevation", "Study.Separation + 11.18 mm"),
    ]:
        d.Study.addProperty("App::PropertyDistance", name, "B3 signed plane readings")
        d.Study.setExpression(name, expression)
    d.Study.addProperty(
        "App::PropertyString", "BallEvidence", "B3 signed plane readings"
    )
    d.Study.BallEvidence = "314 / 699. Signed guide gap describes free geometry only."
    d.recompute()
    assert all(obj.isValid() for obj in d.Objects)
    Gui.activeDocument().activeView().viewAxonometric()
    Gui.activeDocument().activeView().fitAll()
    d.saveAs(str(out))
    App.closeDocument(d.Name)
print(out)
