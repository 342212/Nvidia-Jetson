"""Solve unlabelled package orientation and link measured features to controlled pads."""

from pathlib import Path
from collections import Counter
import csv, json, os, itertools
import numpy as np
from scipy.spatial import cKDTree

J = np.array([39.5, 71.565])
MID = np.array([39.5, 71.365])
EPS = 1e-5  # mm numerical audit threshold only


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def validate_pose(r, pivot, mid, z, match_count):
    require(
        np.isclose(np.linalg.det(r), 1) and np.allclose(np.array(r).T @ r, np.eye(2)),
        "reflection or scale",
    )
    require(
        np.linalg.norm(pivot - J) < EPS and np.linalg.norm(mid - MID) < EPS,
        "datum mismatch",
    )
    require(abs(z) < EPS and match_count == 314, "tangency or missing modeled balls")


def center(a):
    return (a.max(0) + a.min(0)) / 2


def orientations(raw, target):
    tree = cKDTree(target)
    for seq in ([0, 1], [1, 0]):
        for signs in itertools.product([-1, 1], repeat=2):
            r = np.diag(signs) @ np.eye(2)[seq]
            t = center(target) - r @ center(raw)
            d, idx = tree.query(raw @ r.T + t)
            yield dict(
                R=r.tolist(),
                translation=t.tolist(),
                det=int(np.linalg.det(r)),
                within=int((d < EPS).sum()),
                distinct=len(set(idx)),
                max_mm=float(d.max()),
                rms_mm=float(np.sqrt((d * d).mean())),
            )


def run():
    b, o, w = [Path(os.environ[k]) for k in ("B", "O", "W")]
    c = b / "Controlled inputs"
    g = c / "model/mechanical/connector/geometry"

    def rows(path):
        with path.open() as f:
            return list(csv.DictReader(f))

    ref = rows(c / "reference.csv")
    mapping = {
        p["pad_number"]: p["molex_id"] for p in rows(g / "pad_number_mapping.csv")
    }
    geom = {p["pad_number"]: p for p in rows(g / "pad_geometry.csv")}
    k = json.loads((b / "evidence/kicad.json").read_text())
    ids = [p["id"] for p in ref]
    assert len(ref) == len(set(ids)) == len(set(mapping.values())) == 699 and set(
        ids
    ) == set(k["nm"]) == set(mapping) == set(geom)
    for p in ref:
        i = p["id"]
        assert (
            k["nm"][i]
            == [int(p["x_nm"]), int(p["y_nm"])]
            == [int(geom[i][a + "_local_nm"]) for a in "xy"]
        )
        assert mapping[i] == geom[i]["manufacturer_contact_id"]
        assert [p[x + "_nm"] for x in ("copper", "mask", "paste")] == [
            geom[i][x + "_nm"]
            for x in ("copper_diameter", "mask_opening", "paste_opening")
        ]
    assert mapping["L3"] == "A3" and mapping["A3"] == "L3"
    assert Counter(p["mask_nm"] for p in ref) == {"600000": 456, "550000": 243}
    assert (
        all(p["copper_nm"] == p["paste_nm"] == "500000" for p in ref)
        and sum(int(p["reserved"]) for p in ref) == 38
    )
    target = J + np.array([k["nm"][i] for i in ids]) * [1e-6, -1e-6]
    assert np.linalg.norm(center(target) - MID) < EPS
    faces = json.loads((w / "faces.json").read_text())
    inv = json.loads((o / "inventory.json").read_text())
    balls = {}
    for f in faces:
        if f["kind"] == "Sphere":
            balls.setdefault(tuple(round(x, 5) for x in f["c"]), []).append(f)
    q = np.array([np.mean([f["c"] for f in pair], axis=0) for pair in balls.values()])
    raw = q[:, :2]
    trials = list(orientations(raw, target))
    (best,) = [
        p for p in trials if p["det"] == 1 and p["within"] == p["distinct"] == len(raw)
    ]
    r = np.array(best["R"])
    tree = cKDTree(target)
    _, idx = tree.query(raw @ r.T + best["translation"])
    t = (target[idx] - raw @ r.T).mean(0)
    xy = raw @ r.T + t
    notch = r @ inv["notch_midpoint_xy"] + t
    floor = json.loads((o / "native.json").read_text())["bounds"][2]
    dz = q[:, 2] - 0.30 - floor
    validate_pose(r, notch, center(xy), abs(dz).max(), len(raw))
    err = np.linalg.norm(xy - target[idx], axis=1)
    assert err.max() < EPS
    records = {
        i: dict(
            molex=mapping[i],
            B=pt.tolist(),
            reserved=bool(int(p["reserved"])),
            mask_nm=int(p["mask_nm"]),
            ball=None,
        )
        for i, pt, p in zip(ids, target, ref)
    }
    for m, j in enumerate(idx):
        records[ids[j]]["ball"] = dict(
            faces=[f["index"] for f in list(balls.values())[m]],
            step=q[m].tolist(),
            B=[*xy[m], q[m, 2] - floor],
            error_mm=err[m],
        )

    # Mid-width point at the axial section extremum of each trimmed R1 arc.
    def arc_key(f):
        return (round(f["c"][0], 4), round(sum(f["b"][1::3]) / 2, 4))

    mates = {
        arc_key(f): f
        for f in faces
        if f["kind"] == "Cylinder"
        and abs(f["r"] - 1.1) < 1e-6
        and abs(f["axis"][1]) > 0.99999
    }
    offsets = []
    for f in faces:
        if (
            f["kind"] != "Cylinder"
            or abs(f["r"] - 1) > 1e-6
            or abs(f["axis"][1]) < 0.99999
        ):
            continue
        x, y, z = f["c"]
        a = f["b"]
        x += np.sign((a[0] + a[3]) / 2 - x) * f["r"]
        assert min(abs(x - a[0]), abs(x - a[3])) < EPS
        pt = r @ [x, (a[1] + a[4]) / 2] + t
        d, j = tree.query(pt, k=2)
        row = records[ids[j[0]]]
        assert "bend" not in row and d[0] < 0.31 and d[1] > 0.70
        delta = pt - target[j[0]]
        offsets.append(delta)
        row["bend"] = dict(
            faces=[f["index"], mates[arc_key(f)]["index"]],
            B=[*pt, z - floor],
            offset_xy_mm=delta.tolist(),
            second_distance_mm=d[1],
        )
    assert len(offsets) == 699
    voids = rows(g / "void_positions.csv")
    empty = J + np.array(
        [[int(row["probe_" + a + "_nm"]) for a in "xy"] for row in voids]
    ) * [1e-6, -1e-6]
    assert len(set(map(tuple, empty))) == 16 and tree.query(empty)[0].min() > 0.89
    for features in (xy, [row["bend"]["B"][:2] for row in records.values()]):
        assert cKDTree(features).query(empty)[0].min() > 0.69
    stats = dict(
        count=len(err),
        max_mm=float(err.max()),
        rms_mm=float(np.sqrt(np.mean(err**2))),
        max_tangent_error_mm=float(abs(dz).max()),
        missing_by_row=Counter(i[0] for i, v in records.items() if not v["ball"]),
        bend_offsets=[
            sorted(set(np.array(offsets)[:, l].round(5).tolist())) for l in range(2)
        ],
        bend_count=len(offsets),
        step_to_pad_span_ratio=(np.ptp(xy, axis=0) / np.ptp(target, axis=0)).tolist(),
    )
    report = dict(
        units="mm",
        source=inv["files"]["2034560003.stp"]["sha256"],
        native_footprint=k["sha256"],
        convention="Column vectors. B from STEP. Free tangent only. Zero-based FreeCAD face indices. IDs are positional, bend is not a ball.",
        R=r.tolist(),
        t=[*t, -floor],
        notch_B=notch.tolist(),
        array_center_B=center(xy).tolist(),
        alternatives=trials,
        metrics=stats,
        empty_B=empty.tolist(),
        copper_and_paste_nm=500000,
        records=records,
    )
    (o / (os.environ["P"] + "-Registration.json")).write_text(
        json.dumps(report, indent=1)
    )
    print(stats, report["t"], notch)
    for d in trials:
        print(d["R"], d["within"], d["rms_mm"], d["max_mm"])


if __name__ == "__main__":
    run()
