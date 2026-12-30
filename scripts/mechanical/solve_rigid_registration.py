"""C04-A nominal XY reference. Matrices operate on column vectors in mm."""

import io, json, sys, tarfile, zipfile, hashlib
from pathlib import Path
import numpy as np
from itertools import combinations

EPS = 1e-10
ODB = "4074871442a1d050727244536f3adb11d22e615284a66c809f43fc5a17454015"
PREFIX = "ORION-X64-C04A-"


def require(p, msg):
    if not p:
        raise ValueError(msg)


def near(a, b):
    return np.allclose(a, b, atol=EPS, rtol=0)


def carrier(path):
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == ODB, "ODB hash")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        (name,) = [n for n in z.namelist() if n.endswith(".tgz")]
        with tarfile.open(fileobj=io.BytesIO(z.read(name)), mode="r:gz") as t:
            (item,) = [
                m
                for m in t
                if m.name.endswith("/steps/cad/layers/comp_+_top/components")
            ]
            records = t.extractfile(item).read().decode("latin1").splitlines()
    require("UNITS=MM" in records, "unit")
    found = {}
    for line in records:
        f = line.split()
        if f and f[0] == "CMP" and f[6] in ("J3", "MEC14", "MEC15", "MEC16", "MEC17"):
            require(
                f[6] not in found and f[5] == "N" and float(f[4]) == 0,
                "component orientation",
            )
            found[f[6]] = list(map(float, f[2:4]))
    return found


def rigid(t, r=np.eye(3)):
    a = np.eye(4)
    a[:3, :3] = r
    a[:3, 3] = t
    return a


def apply(a, p):
    return np.asarray(p) @ a[:3, :3].T + a[:3, 3]


def validate(a):
    r = a[:3, :3]
    require(
        near(a[3], [0, 0, 0, 1])
        and near(r.T @ r, np.eye(3))
        and near(np.linalg.det(r), 1),
        "not rigid",
    )
    inv = rigid(-r.T @ a[:3, 3], r.T)
    require(near(a @ inv, np.eye(4)) and near(inv @ a, np.eye(4)), "inverse")
    test = np.array([[0, 0, 0], [2, 7, 1], [41, 67.31, -3], [1.5, 87.75, 11.18]])
    moved = apply(a, test)
    require(near(apply(inv, moved), test), "round trip")
    for i, j in combinations(range(len(test)), 2):
        require(
            near(
                np.linalg.norm(moved[i] - moved[j]), np.linalg.norm(test[i] - test[j])
            ),
            "distance",
        )
    return a


def fit(x, y):
    require(len(x) == len(y) and len(x) >= 3, "too few axes")
    a = x - x.mean(0)
    b = y - y.mean(0)
    require(min(np.linalg.matrix_rank(t) for t in (a, b)) == 2, "collinear axes")
    u, _, vt = np.linalg.svd(a.T @ b)
    r = vt.T @ np.diag([1, np.sign(np.linalg.det(vt.T @ u.T))]) @ u.T
    return r, y.mean(0) - r @ x.mean(0)


def stats(errors):
    v = np.linalg.norm(errors, axis=1)
    return {"max_mm": float(v.max()), "rms_mm": float(np.mean(v**2) ** 0.5)}


def solve(g, c):
    require(g["units"] == "mm", "units")
    x = np.array(g["axes"])
    y = np.array([c[i] for i in ["MEC17", "MEC15", "MEC14", "MEC16"]])
    j = np.array(c["J3"])
    require(
        near(np.ptp(x, axis=0), [79, 92]) and near(np.ptp(y, axis=0), [79, 92]),
        "spacing",
    )
    require(near(j, [39.5, 71.565]) and near(y[0], [0, 0]), "carrier origin")
    # Hole centers have unknown axial position. Fit only their XY projection.
    r, t = fit(x, y)
    r3, t3 = fit(x[:3], y[:3])
    require(near(x @ r.T + t, y) and near(r, r3) and near(t, t3), "axis assignment")
    require(near(r, np.eye(2)) and near(t, [-1.5, 4.25]), "wrong reference axes")
    occurrence = lambda prefix: next(
        np.array(o["child_to_parent"])
        for o in g["occurrences"]
        if o["child"].startswith(prefix)
    )
    s = occurrence("600-63701-BASE-A06_ASM") @ occurrence("080-1502-000_4")
    require(near(s, rigid([41, 67.31, 0], np.diag([1, -1, -1]))), "component axes")
    notch = np.array(g["notch_midpoint"])
    require(
        np.linalg.norm(notch - s[:2, 3]) < 1e-6 and near(g["pcb"], [0, 1.57]),
        "projected recess",
    )
    alts = []
    for yaw in (0, 90, 180, 270):
        turn = np.linalg.matrix_power(np.array([[0, -1], [1, 0]]), yaw // 90)
        off = y.mean(0) - turn @ x.mean(0)
        pts = x @ turn.T + off
        matched = np.array([y[np.argmin(np.linalg.norm(y - p, axis=1))] for p in pts])
        alts.append(
            dict(
                yaw_deg=yaw,
                **stats(pts - matched),
                pivot_delta_mm=(turn @ s[:2, 3] + off - j).round(9).tolist()
            )
        )
    delta = s[:2, 3] + t - j
    require(near(delta, [0, -0.005]), "held out origin")
    transforms = {
        "B_from_M": rigid([*t, 0]),
        "B_from_F": rigid([*j, 0]),
        "F_from_C": np.eye(4),
        "M_from_S": s,
        "M_from_T": rigid([*x.mean(0), g["thermal"]]),
        "A_from_B": np.eye(4),
    }
    transforms["F_from_M"] = (
        np.linalg.inv(transforms["B_from_F"]) @ transforms["B_from_M"]
    )
    transforms["B_from_S"] = transforms["B_from_M"] @ s
    transforms["B_from_T"] = transforms["B_from_M"] @ transforms["M_from_T"]
    for name, m in transforms.items():
        validate(m)
        if name in ("B_from_M", "F_from_M", "B_from_S", "B_from_T"):
            validate(rigid([0, 0, 8]) @ m)
    return dict(
        reference="P3737 A05 / SKU0",
        units="mm",
        coordinates="column vectors; destination_from_source",
        M="Original STEP root, PCB bottom Z0. X across width, Y toward connector, Z toward TTP.",
        H="KiCad 2D, J3 pivot, right and down as seen from +Z. Lift using (x,-y,0).",
        F="J3 at carrier facing plane. Axes parallel to B. Array midpoint y=-0.200.",
        B="Carrier facing plane at MEC17. X toward MEC14, Y toward MEC15, Z toward module.",
        C="Proxy at J3 on B with F axes. Supplier frame unknown.",
        S="STEP connector occurrence, origin at projected notch, axes +X,-Y,-Z of M.",
        T="Mounting rectangle center projected onto model upper face. Axes parallel to M.",
        A="Proposed assembly frame coincident with B.",
        variable="Add d mm to [2,3] of the four listed matrices. d is unresolved.",
        d_matrices=["B_from_M", "F_from_M", "B_from_S", "B_from_T"],
        matrices_at_d_zero={k: m.round(12).tolist() for k, m in transforms.items()},
        constraints="Right-handed 3D frames only. No physical qualification.",
        status="PROVISIONAL_XY",
        physical_registration=False,
        fit=dict(
            axes=stats(x @ r.T + t - y),
            fourth=stats(x[3:] @ r3.T + t3 - y[3:]),
            off_axis_mm=delta.round(10).tolist(),
            notch_only=stats(delta[None, :]),
            five_landmarks=stats(np.vstack([x @ r.T + t - y, delta])),
            axis_fit_alternatives=alts,
            registration_numerical_tolerance=EPS,
            constrained=["X", "Y", "yaw"],
            assumed=["parallel planes", "opposed faces"],
            unresolved=[
                "separation",
                "actual tilt X",
                "actual tilt Y",
                "physical correspondence",
            ],
        ),
    )


if __name__ == "__main__":
    data = solve(json.loads(Path(sys.argv[1]).read_text()), carrier(Path(sys.argv[2])))
    Path(sys.argv[3]).write_text(json.dumps(data, indent=2) + "\n")
    print(data["fit"])
