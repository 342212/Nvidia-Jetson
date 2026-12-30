"""Package a copy of the recovered native study with separately toggleable references."""

import sys
from pathlib import Path

import FreeCAD as App
import FreeCADGui as Gui
import Part


def organize(doc):
    doc.Module.Label = "02   |   Original module geometry"
    doc.Carrier.Label = "03   |   Fixed carrier"
    doc.Datums.Label = "04   |   Coordinate frames"
    doc.Limits.Label = "05   |   Unresolved mechanical interfaces"

    def subgroup(parent, name, label, members):
        group = doc.addObject("App::DocumentObjectGroup", name)
        group.Label = label
        parent.addObject(group)
        for item in members:
            for owner in item.InList:
                if owner.TypeId == "App::DocumentObjectGroup":
                    owner.removeObject(item)
            group.addObject(item)
        return group

    subgroup(
        doc.Carrier, "ProjectionGroup", "699-pad footprint projection", [doc.Projection]
    )
    subgroup(doc.Carrier, "CarrierPlane", "Carrier reference plane", [doc.DatumPlane])
    subgroup(doc.Carrier, "Mounting", "Mounting axes", [doc.Holes])
    subgroup(doc.Module, "ConnectorDatum", "Connector datum   /   S", [doc.Recesses])
    for key, name, label in [
        ("M", "ModuleFrame", "Module reference frame"),
        ("B / A", "BoardFrame", "Carrier and assembly reference"),
        ("S", "MateFrame", "Module connector occurrence"),
        ("H / F / C proxy", "ConnectorFrame", "Carrier connector reference"),
        ("T", "Thermal", "Thermal reference surface"),
    ]:
        group = subgroup(
            doc.Datums,
            name,
            label,
            [
                i
                for i in doc.Datums.Group
                if i.Name.startswith("Axis") and i.Label.split("   /")[0] == key
            ],
        )
        if len(group.Group) != 3:
            raise ValueError(name)
    top = doc.addObject("Part::Feature", "TTPFace")
    top.Label = "TTP side   /   extracted face, toggle for inspection"
    top.Shape = doc.Source.Shape.Solids[4].Faces[16].copy()
    top.ViewObject.ShapeColor = (0.09, 0.67, 0.67)
    top.ViewObject.Transparency = 50
    top.ViewObject.DisplayMode = "Shaded"
    doc.Thermal.addObject(top)
    top.setExpression(
        "Placement.Base.z", f"Study.Separation + ({top.Placement.Base.z-8:.12f} mm)"
    )
    top.Visibility = False
    group = subgroup(
        doc.Datums,
        "Readouts",
        "Measurement annotations",
        [i for i in doc.Datums.Group if i.Name.startswith("FrameLabel")],
    )
    note = doc.addObject("App::Annotation", "Spacing")
    note.Position = App.Vector(91, 32, 0)
    note.Label = "Separation indicator"
    note.setExpression("Position.z", "Study.Separation")
    note.LabelText = ["d   /   see Study.Separation"]
    note.ViewObject.FontSize = 11
    note.ViewObject.TextColor = (0.55, 0.13, 0.2)
    group.addObject(note)
    doc.Study.addProperty("App::PropertyString", "AxisSpan", "Readings")
    doc.Study.AxisSpan = "79 x 92 mm   /   S minus J3 = -0.005 mm Y"
    doc.Study.setEditorMode("AxisSpan", 1)
    doc.recompute()


def finish(source, out):
    if out.exists():
        raise ValueError("use new output")
    Gui.showMainWindow()
    Gui.getMainWindow().hide()
    doc = App.openDocument(str(source))
    organize(doc)
    Gui.activeDocument().activeView().viewAxonometric()
    Gui.activeDocument().activeView().fitAll()
    doc.saveAs(str(out))
    App.closeDocument(doc.Name)


if __name__ == "__main__":
    finish(*(Path(v).resolve() for v in sys.argv[1:]))
