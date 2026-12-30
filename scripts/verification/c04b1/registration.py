"""Independent planar constrained fit. All coordinates in mm."""

import itertools, math, os, json, zipfile, io, tarfile
from pathlib import Path
import numpy as np

I = Path(os.environ["I"])
O = Path(os.environ["O"])
names = ["MEC17", "MEC14", "MEC15", "MEC16", "J3"]


def carrier():
    records = {}
    with zipfile.ZipFile(I / "P3737_A05_Allegro_layout_ascii_extract.zip") as z:
        with z.open(z.namelist()[0]) as f:
            for line in f:
                if line.startswith(b"S!PACKAGE!"):
                    r = line.decode("latin1").split("!")
                    if r[3] in names:
                        assert (
                            r[3] not in records
                            and r[4] == "NO"
                            and (r[3] != "J3" or float(r[5]) == 0)
                        )
                        records[r[3]] = list(map(float, r[6:8]))
    with zipfile.ZipFile(I / "P3737_A05_ValorODB_database.zip") as z:
        (tgz,) = [n for n in z.namelist() if n.endswith(".tgz")]
        with tarfile.open(fileobj=io.BytesIO(z.read(tgz))) as arc:
            (m,) = [
                m
                for m in arc
                if m.name.endswith("/steps/cad/layers/comp_+_top/components")
            ]
            text = arc.extractfile(m).read().decode("latin1")
            assert "UNITS=MM" in text
            found = []
            for l in text.splitlines():
                if l.startswith("CMP "):
                    r = l.split()
                    if r[6] in names:
                        assert r[5] == "N" and list(map(float, r[2:4])) == records[r[6]]
                        if r[6] == "J3":
                            assert float(r[4]) == 0
                        found.append(r[6])
            assert sorted(found) == sorted(names), found
    return np.array([records[n] for n in names])


def fit(a, b, mirror=False):
    x = a - a.mean(0)
    y = b - b.mean(0)
    f = np.diag([-1 if mirror else 1, 1])
    u, v = (x @ f).T
    p, q = y.T
    cross = u @ q - v @ p
    dot = u @ p + v @ q
    theta = math.atan2(cross, dot)
    c, s = math.cos(theta), math.sin(theta)
    R = np.array([[c, -s], [s, c]]) @ f
    t = b.mean(0) - R @ a.mean(0)
    err = a @ R.T + t - b
    norms = np.linalg.norm(err, axis=1)
    return dict(
        R=R,
        t=t,
        yaw_deg=math.degrees(theta),
        det=np.linalg.det(R),
        flat_objective=math.hypot(cross, dot) < 1e-10,
        errors=err,
        rms=np.sqrt(np.mean(norms**2)),
        maximum=max(norms),
    )


def features(g):
    # Intersect vertical bore inventories on PCB and cover, retaining outer rectangle.
    def holes(owner):
        return {
            tuple(round(x, 7) for x in r["origin"][:2])
            for r in g["rounds"]
            if r["child"].startswith(owner)
            and r["kind"] == "CYLINDER"
            and abs(r["axis"][2]) > 0.999999
            and r["area"] >= 3.14 * r["radius"] * (r["box"][5] - r["box"][2])
        }

    common = holes("600-") & holes("367-")
    rects = [
        [(x, y), (u, y), (x, v), (u, v)]
        for x, y in common
        for u, v in common
        if x < u and y < v and (u, y) in common and (x, v) in common
    ]
    axes = np.array(max(rects, key=lambda a: np.prod(np.ptp(a, axis=0))))
    (conn,) = [s for s in g["solids"] if s["child"].startswith("080")]
    ends = []
    for i in (0, 3):
        faces = [
            p
            for p in g["planes"]
            if p["child"] == conn["child"]
            and abs(p["normal"][1]) > 0.999999
            and abs(p["box"][i] - conn["box"][i]) < 1e-6
        ]
        left, right = max(
            (
                (p["box"], q["box"])
                for p in faces
                for q in faces
                if p["normal"][1] > 0
                and q["normal"][1] < 0
                and p["box"][1] < q["box"][1]
                and np.allclose(
                    np.array(p["box"])[[0, 2, 3, 5]],
                    np.array(q["box"])[[0, 2, 3, 5]],
                    atol=1e-6,
                    rtol=0,
                )
            ),
            key=lambda pair: pair[0][5] - pair[0][2],
        )
        ends.append([(left[0] + left[3]) / 2, (left[1] + right[1]) / 2])
    (occ,) = [
        np.array(o["world"]) for o in g["occurrences"] if o["child"] == conn["child"]
    ]
    return axes, np.array(ends), occ, np.array(conn["box"]).reshape(2, 3).mean(0)[:2]


def run():
    g = json.loads((O / "xcaf.json").read_text())
    a, ends, S, body = features(g)
    b = carrier()
    candidates = []
    for mirror, perm in itertools.product(
        [False, True], itertools.permutations(range(4))
    ):
        f = fit(a, b[list(perm)], mirror)
        f.update(
            assignment=perm,
            notch=f["R"] @ ends.mean(0) + f["t"] - b[4],
            origin=f["R"] @ S[:2, 3] + f["t"] - b[4],
            body=f["R"] @ body + f["t"] - b[4],
        )
        candidates.append(f)
    exact = [f for f in candidates if f["rms"] < 1e-6]
    assert len(exact) == 4
    one, two = sorted(
        [f for f in exact if f["det"] > 0], key=lambda f: np.linalg.norm(f["notch"])
    )
    t = one["t"]
    probes = []
    for j, k in itertools.product(range(4), range(2)):
        for delta in [-0.001, 0.001]:
            h = b.copy()
            h[j, k] += delta
            m = fit(a, h[:4])
            probes.append(
                dict(
                    index=j,
                    axis=k,
                    delta=delta,
                    dt=m["t"] - t,
                    yaw=m["yaw_deg"],
                    notch_shift=(m["R"] - one["R"]) @ ends.mean(0) + m["t"] - t,
                )
            )
    held = []
    for j in range(4):
        m = fit(np.delete(a, j, 0), np.delete(b[:4], j, 0))
        held.append(m["R"] @ a[j] + m["t"] - b[j])
    # Only now compare the archival results
    prior = json.loads((I / "base/inspection.json").read_text())
    remaining = prior["occurrences"].copy()
    errors = []
    for o in g["occurrences"]:

        def cost(p):
            return np.max(np.abs(np.array(o["local"]) - p["child_to_parent"]))

        p = min(
            [
                p
                for p in remaining
                if (p["child"], p["parent"]) == (o["child"], o["parent"])
            ],
            key=cost,
        )
        errors.append(cost(p))
        remaining.remove(p)
    assert not remaining and max(errors) < 1e-6 and g["step"] == prior["sha256"]
    delta = t - [-1.5, 4.25]
    assert (
        np.linalg.norm(delta) < 1e-6
        and abs(one["yaw_deg"]) < 1e-6
        and abs(one["origin"][1] + 0.005) < 1e-7
    )
    assert (
        g["valid"]
        and len(g["solids"]) == 19
        and sum(not s["closed"] for s in g["shells"]) == 10
    )
    result = dict(
        units="mm",
        step=g["step"],
        M=a,
        carrier=dict(zip(names, b)),
        recesses=ends,
        S=S,
        selected=one,
        half_turn=two,
        alternatives=candidates,
        delta_t=delta,
        leave_one_out=held,
        sensitivity=probes,
        occurrence_errors=errors,
    )
    (O / "fit.json").write_text(
        json.dumps(result, default=lambda x: x.tolist(), indent=2)
    )
    print(
        one,
        two["origin"],
        ends,
        max(errors),
        max(abs(p["yaw"]) for p in probes),
        max(np.linalg.norm(p["dt"]) for p in probes),
        max(np.linalg.norm(p["notch_shift"]) for p in probes),
    )


if __name__ == "__main__":
    run()
