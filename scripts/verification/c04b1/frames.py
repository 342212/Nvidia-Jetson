"""Close every simple cycle in the supplied rigid graph and audit the planar chart."""

import os, json, csv
import numpy as np
from pathlib import Path

I = Path(os.environ["I"])
O = Path(os.environ["O"])


def read(p):
    return json.loads(p.read_text())


def xyz(*x):
    a = np.eye(4)
    a[:3, 3] = x
    return a


def residual(m):
    return np.max(abs(m - np.eye(4)))


fit = read(O / "fit.json")
g = read(O / "xcaf.json")
native = read(O / "native.json")
k = read(O / "kicad.json")
prior = read(next((I / "base").glob("*Frames.json")))
assert prior["units"] == "mm"
pads = read(I / "base/projection-B-mm.json")


def rows(p, id, x, y):
    with p.open() as f:
        r = list(csv.DictReader(f))
    assert len(r) == 699
    return {a[id]: [int(a[x]), int(a[y])] for a in r}


assert (
    k["nm"]
    == rows(I / "reference.csv", "id", "x_nm", "y_nm")
    == rows(
        next((I / "model").rglob("pad_geometry.csv")),
        "pad_number",
        "x_local_nm",
        "y_local_nm",
    )
)
J = np.array(fit["carrier"]["J3"])
flip = np.diag([1, -1])
roundtrip = {}
for label, (x, y) in k["nm"].items():
    local = np.array([x, y]) * 1e-6
    b = J + flip @ local
    roundtrip[label] = [
        np.linalg.norm(b - pads[label]),
        np.linalg.norm(flip @ (pads[label] - J) - local),
    ]
assert len(roundtrip) == len(pads) == 699 and np.max(list(roundtrip.values())) < 1e-9
points = np.array(list(pads.values()))
center = (points.min(0) + points.max(0)) / 2
assert np.linalg.norm(center - J - [0, -0.2]) < 1e-9
evidence = dict(
    BM="XCAF PCB/cover bores and Allegro PACKAGE",
    BF="J3 PACKAGE and CMP",
    FC="coincident proxy only",
    MS="XCAF occurrence",
    MT="axis mean and largest top plate face",
    AB="assembly convention",
    FM="derived BM and BF",
    BS="derived BM and MS",
    BT="derived BM and MT",
)


def describe(key, m, dev, source):
    R = m[:3, :3]
    return dict(
        source=key[1],
        destination=key[0],
        axes_columns=R,
        rotation=R,
        origin=m[:3, 3],
        translation=m[:3, 3],
        units="mm",
        det=np.linalg.det(R),
        handedness="right",
        evidence=evidence[source],
        residual_max=dev,
        status="PASS_WITH_RESTRICTIONS" if set(key) & set("CASTM") else "PASS",
    )


def graph(d):
    top = max(
        [p for p in g["planes"] if p["child"].startswith("320-")],
        key=lambda p: p["area"],
    )
    bm = xyz(*fit["selected"]["t"], d)
    bm[:2, :2] = fit["selected"]["R"]
    bf = xyz(*J, 0)
    poses = dict(
        B=np.eye(4),
        A=np.eye(4),
        M=bm,
        C=bf,
        F=bf,
        S=bm @ fit["S"],
        T=bm @ xyz(*np.mean(fit["M"], 0), top["box"][2]),
    )
    edges = {}
    table = {}
    for name, matrix in prior["matrices_at_d_zero"].items():
        dest, src = name.split("_from_")
        key = dest + src
        m = np.array(matrix, dtype=float)
        if name in prior["d_matrices"]:
            m[2, 3] += d
        assert abs(np.linalg.det(m[:3, :3]) - 1) < 1e-10
        assert np.max(abs(m[:3, :3].T @ m[:3, :3] - np.eye(3))) < 1e-12
        for label, h in [(key, m), (key[::-1], np.linalg.inv(m))]:
            a, b = label
            delta = np.max(abs(poses[a] @ h - poses[b]))
            assert delta < 1e-8
            edges[label] = h
            table[label] = describe(label, h, delta, key)
    assert set(evidence) == set(k[0] + k[-1] for k in prior["matrices_at_d_zero"])
    loops = {}

    def walk(path, m):
        for dst in poses:
            key = dst + path[-1]
            if key not in edges:
                continue
            t = edges[key] @ m
            if dst == path[0]:
                loops[path + dst] = residual(t)
            elif dst not in path:
                walk(path + dst, t)

    for start in poses:
        walk(start, np.eye(4))
    assert max(loops.values()) < 1e-9
    return dict(d=d, edges=table, closures=loops)


graphs = [graph(h) for h in sorted({0, *[c["d"] for c in native["cycles"]]})]
chart = [
    dict(
        source=a,
        destination=b,
        units="mm",
        origin=[0, 0],
        translation=[0, 0],
        axes_columns=flip,
        rotation=None,
        det=-1,
        handedness="opposite planar charts",
        residual_max=np.max(list(roundtrip.values())),
        evidence="C03B, native C03C, C03D and B projection at F.z=0",
        status="PASS",
    )
    for a, b in ["HF", "FH"]
]
report = dict(
    fit=fit,
    graphs=graphs,
    planar=chart,
    pad_residuals=roundtrip,
    center=center,
    J3=J,
    native_sha=native["source"],
    kicad_sha=k["sha256"],
    release=False,
)
(O / "ORION-X64-C04B1-Registration.json").write_text(
    json.dumps(report, default=lambda x: x.tolist(), indent=1)
)
print(
    center,
    max(map(max, roundtrip.values())),
    len(graphs[0]["closures"]),
    max(max(g["closures"].values()) for g in graphs),
)
print(
    len(native["tree"]),
    sum(bool(v["expr"]) for v in native["tree"].values()),
    native["cycles"][-1]["reopen"]["vertices"],
)
