"""Private reader for the sealed Creo P3701 SKU0 export. Never writes to the STEP."""

import hashlib
import json
from pathlib import Path
import re
import sys

import FreeCAD as App
import Part
import numpy as np

SHA = "eda6573c8bf8d5ee32414e16eee6e923c0a20848174a1fa7307e52e2aaf756ba"


def require(test, message):
    if not test:
        raise ValueError(message)


def hierarchy(text):
    """Resolve the two axis systems of each AP203 occurrence into parent space."""
    entities = dict(
        re.findall(r"#(\d+)=(.*?);", text.replace("\n", "").replace("\r", ""))
    )
    refs = lambda key: re.findall(r"#(\d+)", entities[key])

    def xyz(k):
        return np.array(
            list(
                map(
                    float,
                    entities[k]
                    .split("((")[-1]
                    .split(",(")[-1]
                    .split(")")[0]
                    .split(","),
                )
            )
        )

    def place(k):
        p, n, u = map(xyz, refs(k))
        n /= np.linalg.norm(n)
        v = np.cross(n, u)
        v /= np.linalg.norm(v)
        t = np.eye(4)
        t[:3, :3] = np.column_stack([np.cross(v, n), v, n])
        t[:3, 3] = p
        return t

    def product(key):
        return entities[refs(refs(key)[0])[0]].split("'")[1]

    result = []
    for k, s in entities.items():
        if not s.startswith("CONTEXT_DEPENDENT_SHAPE_REPRESENTATION"):
            continue
        rel, shape = refs(k)
        child_axes, parent_axes = refs(refs(rel)[-1])
        usage = refs(shape)[-1]
        parent, child = map(product, refs(usage))
        t = place(parent_axes) @ np.linalg.inv(place(child_axes))
        require(
            np.allclose(t[:3, :3].T @ t[:3, :3], np.eye(3), rtol=0, atol=1e-12)
            and np.linalg.det(t[:3, :3]) > 0,
            "STEP rotation",
        )
        result.append(
            dict(
                occurrence=usage,
                parent=parent,
                child=child,
                child_to_parent=t.round(12).tolist(),
            )
        )
    require(
        len(result) == text.count("NEXT_ASSEMBLY_USAGE_OCCURRENCE"),
        "incomplete assembly",
    )
    return result


def bounds(shape):
    b = shape.optimalBoundingBox(False)
    return [round(v, 8) for v in (b.XMin, b.YMin, b.ZMin, b.XMax, b.YMax, b.ZMax)]


def inspect(path):
    payload = path.read_bytes()
    require(hashlib.sha256(payload).hexdigest() == SHA, "unrecognized STEP")
    text = payload.decode("latin1")
    units = set(re.findall(r"LENGTH_UNIT\(\)NAMED_UNIT\(\*\)SI_UNIT\((.*?)\)", text))
    require(units == {".MILLI.,.METRE."}, "length unit")
    header = text.split("ENDSEC;")[0]
    assembly = hierarchy(text)
    shape = Part.read(str(path))
    solids = shape.Solids
    require(shape.isValid() and all(s.isValid() for s in solids), "invalid B-rep")
    data = dict(
        sha256=SHA,
        units="mm",
        schema=re.findall("'([^']+)'", header.split("FILE_SCHEMA")[1]),
        source=re.findall("'([^']+)'", header.split("FILE_NAME")[1])[:2],
        freecad=".".join(App.Version()[:3]),
        occ=Part.OCC_VERSION,
        valid=True,
        counts={
            k: len(getattr(shape, k))
            for k in ("Solids", "Shells", "Faces", "Edges", "Vertexes")
        },
        bounds=bounds(shape),
        occurrences=assembly,
        solids=[
            dict(
                index=i,
                bounds=bounds(s),
                faces=len(s.Faces),
                volume_mm3=round(s.Volume, 7),
            )
            for i, s in enumerate(solids)
        ],
        open_shells=[
            dict(index=i, bounds=bounds(s), faces=len(s.Faces), valid=s.isValid())
            for i, s in enumerate(shape.Shells)
            if not s.isClosed()
        ],
    )
    planes, axes, walls = [], set(), []
    for i, s in enumerate(solids):
        for j, f in enumerate(s.Faces):
            g = f.Surface
            if isinstance(g, Part.Plane):
                n = f.normalAt(0, 0)
                if abs(n.z) > 1 - 1e-10 and f.Area > 500:
                    planes.append(
                        dict(
                            index=i,
                            face=j,
                            normal=round(n.z),
                            z=round(f.CenterOfMass.z, 8),
                            area=round(f.Area, 5),
                        )
                    )
                if i == 2 and abs(n.y) > 1 - 1e-10:
                    x, y, z, u, v, w = bounds(f)
                    if round(u - x, 6) == 0.6 and round(w - z, 6) == 1.75:
                        walls.append([x, u, y, round(n.y), j])
            if i == 1 and isinstance(g, Part.Cylinder) and abs(g.Axis.z) > 1 - 1e-10:
                if round(g.Radius, 7) == 1.75:
                    axes.add((round(g.Center.x, 8), round(g.Center.y, 8)))
    ends = []
    for x, u in sorted({tuple(w[:2]) for w in walls}):
        lo, hi = sorted(w[2:] for w in walls if w[:2] == [x, u])
        require(lo[1] == 1 and hi[1] == -1, "recess faces")
        ends.append([(x + u) / 2, (lo[0] + hi[0]) / 2])
    require(len(ends) == 2 and len(axes) == 4, "datum population")
    levels = lambda i: sorted(p["z"] for p in planes if p["index"] == i)
    pcb = levels(1)
    require(len(pcb) == 2, "PCB planes")
    data.update(
        planes=planes,
        axes=sorted(axes),
        notch_walls=walls,
        notch_centers=ends,
        notch_midpoint=np.mean(ends, axis=0).round(8).tolist(),
        pcb=pcb,
        thermal=max(levels(4)),
        cover=min(levels(10)),
    )
    return data


if __name__ == "__main__":
    record = inspect(Path(sys.argv[1]).resolve())
    Path(sys.argv[2]).write_text(json.dumps(record, indent=2) + "\n")
    print(record["counts"], len(record["occurrences"]), record["notch_midpoint"])
