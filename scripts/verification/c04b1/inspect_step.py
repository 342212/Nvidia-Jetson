from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDF import TDF_Label, TDF_LabelSequence
from OCP.TDataStd import TDataStd_Name
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from pathlib import Path
from OCP.TopLoc import TopLoc_Location
import os

path = str(next(Path(os.environ["I"]).glob("*.stp")))
rd = STEPCAFControl_Reader()
assert rd.ReadFile(path).name.endswith("RetDone")
doc = TDocStd_Document(TCollection_ExtendedString("BinXCAF"))
assert rd.Transfer(doc)
st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
roots = TDF_LabelSequence()
st.GetFreeShapes(roots)
assert roots.Length() == 1


def name(l):
    a = TDataStd_Name()
    if l.FindAttribute(TDataStd_Name.GetID_s(), a):
        return a.Get().ToExtString()
    return "-"


from OCP.TColStd import TColStd_SequenceOfAsciiString
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRep import BRep_Tool
import json, hashlib, collections
import cadquery as cq


def box(sh):
    b = Bnd_Box()
    BRepBndLib.AddOptimal_s(sh.wrapped, b, False, False)
    return b.Get()


def matrix(loc):
    a = loc.Transformation()
    return [[a.Value(j, k) for k in range(1, 5)] for j in range(1, 4)] + [[0, 0, 0, 1]]


def detail(shape):
    return dict(
        box=box(shape),
        area=shape.Area(),
        valid=shape.isValid(),
        faces=len(shape.Faces()),
    )


ln, ang, sa = [TColStd_SequenceOfAsciiString() for _ in range(3)]
rd.Reader().FileUnits(ln, ang, sa)
assert ln.Length() == 1 and ln.Value(1).ToCString() == "millimetre"
root = roots.First()
whole = cq.Shape.cast(st.GetShape_s(root))
from OCP.TopTools import TopTools_IndexedMapOfShape
from OCP.TopExp import TopExp
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopoDS import TopoDS

raw = TopTools_IndexedMapOfShape()
TopExp.MapShapes_s(whole.wrapped, TopAbs_EDGE, raw)
collapsed = sum(
    BRep_Tool.Degenerated_s(TopoDS.Edge_s(raw.FindKey(i)))
    for i in range(1, raw.Extent() + 1)
)
assert raw.Extent() == len(whole.Edges()) + collapsed
data = dict(
    raw_edges=raw.Extent(),
    degenerate_edges=collapsed,
    step=hashlib.sha256(Path(path).read_bytes()).hexdigest(),
    units="mm",
    root=name(root),
    bounds=box(whole),
    valid=whole.isValid(),
    topology={
        s: len(getattr(whole, s)())
        for s in ("Solids", "Shells", "Faces", "Edges", "Vertices")
    },
    surfaces=collections.Counter(f.geomType() for f in whole.Faces()),
    shells=[
        dict(
            **detail(h),
            closed=BRep_Tool.IsClosed_s(h.wrapped),
            owned=any(any(h.isSame(x) for x in s.Shells()) for s in whole.Solids())
        )
        for h in whole.Shells()
    ],
    occurrences=[],
    solids=[],
    planes=[],
    rounds=[],
)


def walk(l, acc):
    ls = TDF_LabelSequence()
    st.GetComponents_s(l, ls)
    for i in range(1, ls.Length() + 1):
        occ = ls.Value(i)
        part = TDF_Label()
        assert st.GetReferredShape_s(occ, part)
        child = name(part)
        if child in ("SOLID", "SHELL", "COMPOUND"):
            continue
        loc = st.GetLocation_s(occ)
        world = acc.Multiplied(loc)
        obj = cq.Shape.cast(st.GetShape_s(part).Moved(world))
        data["occurrences"].append(
            dict(
                parent=name(l),
                child=child,
                local=matrix(loc),
                world=matrix(world),
                bounds=box(obj),
            )
        )
        if child.endswith("_ASM"):
            walk(part, world)
            continue
        for s in obj.Solids():
            k = len(data["solids"])
            data["solids"].append(
                dict(
                    **detail(s), child=child, volume=s.Volume(), shells=len(s.Shells())
                )
            )
            for f in s.Faces():
                kind = f.geomType()
                rec = dict(child=child, index=k, box=box(f), area=f.Area())
                if kind == "PLANE":
                    data["planes"].append(dict(**rec, normal=f.normalAt().toTuple()))
                elif kind in ("CYLINDER", "CONE"):
                    surf = BRepAdaptor_Surface(f.wrapped)
                    axis = surf.Cylinder() if kind == "CYLINDER" else surf.Cone()
                    data["rounds"].append(
                        dict(
                            **rec,
                            kind=kind,
                            axis=axis.Axis().Direction().Coord(),
                            origin=axis.Axis().Location().Coord(),
                            radius=(
                                axis.Radius()
                                if kind == "CYLINDER"
                                else axis.RefRadius()
                            )
                        )
                    )


walk(root, TopLoc_Location())
Path(os.environ["O"], "xcaf.json").write_text(json.dumps(data, indent=1))
