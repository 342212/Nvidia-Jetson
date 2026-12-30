"""Independent checks on measured datums, published transforms and binary geometry."""

import csv, hashlib, json, struct, sys
from pathlib import Path
import numpy as np

STEP = "eda6573c8bf8d5ee32414e16eee6e923c0a20848174a1fa7307e52e2aaf756ba"
LEVELS = [7.85, 7.87, 8.0, 8.15, 8.53]
P = "ORION-X64-C04A-"


def check(ok, why):
    if not ok:
        raise ValueError(why)


def same(a, b):
    return np.allclose(a, b, rtol=0, atol=1e-10)


def verify(f, g, s):
    check(g["sha256"] == STEP, "stale source")
    check(
        g["valid"]
        and g["counts"]
        == dict(Solids=19, Shells=33, Faces=2021, Edges=5531, Vertexes=3540),
        "topology",
    )
    check(g["units"] == f["units"] == "mm" and s["units"] == "um", "units")
    check(
        f["status"] == "PROVISIONAL_XY"
        and f["physical_registration"] is False
        and s["release"] is False,
        "promotion",
    )
    check(
        s["installed_mate"] is None and s["commercial_applicability"] is False,
        "mate assumption",
    )
    check(s["supplier_geometry"] is False, "supplier model")
    check(s["seating_plane"] is None and s["engagement"] is None, "seating assumption")
    cases = s["cases"]
    check(
        [
            cases[n]["d"]
            for n in (
                "MINIMUM_REFERENCE",
                "SUPPORT_MINIMUM",
                "NOMINAL_REFERENCE",
                "MAXIMUM_REFERENCE",
                "SUPPORT_MAXIMUM",
            )
        ]
        == [7850, 7870, 8000, 8150, 8530],
        "separation",
    )
    for row in cases.values():
        z = row["d"]
        check(
            [
                row[n]
                for n in [
                    "offset",
                    "lower_margin",
                    "upper_margin",
                    "cover_reference",
                    "solid_reference",
                    "shell_reference",
                    "ttp_reference",
                ]
            ]
            == [z - 8000, z - 7850, 8150 - z, z - 4110, z - 4777, z - 5110, z + 11180],
            "stack",
        )
    x = np.array(g["axes"], float)
    check(x.shape == (4, 2), "axis count")
    check(len(np.unique(x, axis=0)) == 4, "duplicate")
    check(np.linalg.matrix_rank(x - x[0]) == 2, "degenerate")
    check(
        same(x[2] - x[0], [79, 0]) and same(x[1] - x[0], [0, 92]),
        "axis direction or spacing",
    )
    # Construct a triad directly, without using the solver's SVD.
    u, v = (x[2] - x[0]) / 79, (x[1] - x[0]) / 92
    basis = np.array([u, v])
    target = np.array([[0.0, 0.0], [0.0, 92.0], [79.0, 0.0], [79.0, 92.0]])
    check(same((x - x[0]) @ basis.T, target), "axis identity")
    check(
        set(f["d_matrices"]) == {"B_from_M", "F_from_M", "B_from_S", "B_from_T"},
        "moving datum",
    )
    original = f["matrices_at_d_zero"]
    check(len(original) == 9, "matrix population")
    check(
        same(g["notch_midpoint"], [41.0, 67.31])
        or np.linalg.norm(np.array(g["notch_midpoint"]) - [41, 67.31]) < 1e-6,
        "notch",
    )
    max_round = max_inverse = max_distance = 0.0
    test = np.column_stack((x, [-4.11, 11.18, 0, 1.57], np.ones(4))).T
    for d in [0] + LEVELS:
        t = {}
        for key, arr in original.items():
            a = np.array(arr, dtype=float)
            if key in f["d_matrices"]:
                a[2, 3] += d
            rotation = a[:3, :3]
            check(
                same(a[3], [0, 0, 0, 1]) and same(rotation.T @ rotation, np.eye(3)),
                "orthogonality",
            )
            check(same(np.linalg.det(rotation), 1), "handedness")
            inv = np.linalg.inv(a)
            forward = a @ test
            max_round = max(max_round, float(abs(inv @ forward - test).max()))
            max_inverse = max(max_inverse, float(abs(a @ inv - np.eye(4)).max()))
            for i in range(4):
                max_distance = max(
                    max_distance,
                    float(
                        abs(
                            np.linalg.norm(forward - forward[:, [i]], axis=0)
                            - np.linalg.norm(test - test[:, [i]], axis=0)
                        ).max()
                    ),
                )
            t[key] = a
        m = t["B_from_M"]
        check(same(m[:3, :3], np.eye(3)), "orientation")
        check(same(m[:3, 3], [*(-x[0]), d]), "translation")
        check(same(t["B_from_F"][:3, 3], [39.5, 71.565, 0]), "pivot")
        check(
            all(same(t[key][:3, :3], np.eye(3)) for key in ("B_from_F", "M_from_T")),
            "frame direction",
        )
        check(
            same(t["F_from_C"], np.eye(4)) and same(t["A_from_B"], np.eye(4)),
            "reference frames",
        )
        check(same(t["M_from_S"][:3, :3], np.diag([1, -1, -1])), "connector direction")
        check(same(t["M_from_S"][:3, 3], [41, 67.31, 0]), "connector translation")
        check(same(t["M_from_T"][:3, 3], [*x.mean(0), g["thermal"]]), "thermal")
        check(
            same(t["B_from_F"] @ t["F_from_M"], m)
            and all(same(m @ t["M_from_" + k], t["B_from_" + k]) for k in "ST"),
            "composition",
        )
        check(
            same(t["B_from_S"][:3, 3] - t["B_from_F"][:3, 3], [0, -0.005, d]),
            "residual",
        )
    check(max(max_round, max_distance, max_inverse) < 1e-10, "numerics")
    check(
        same(f["fit"]["off_axis_mm"], [0, -0.005])
        and same(f["fit"]["five_landmarks"]["rms_mm"], 0.005 / np.sqrt(5)),
        "reported residual",
    )
    return dict(
        max_round_trip_mm=max_round,
        max_distance_delta_mm=max_distance,
        max_inverse_error=max_inverse,
        axes_max_mm=float(abs(x - x[0] - target).max()),
        matrix_cases=len(original) * 6,
    )


def binary(path, raw, pads):
    b = path.read_bytes()
    magic, ver, total, n, tag = struct.unpack_from("<4sIII4s", b)
    check((magic, ver, total, tag) == (b"glTF", 2, len(b), b"JSON"), "GLB header")
    doc = json.loads(b[20 : 20 + n])
    check(
        struct.unpack_from("<I4s", b, 20 + n) == (len(b) - 28 - n, b"BIN\0"),
        "GLB binary",
    )

    def read(index):
        a = doc["accessors"][index]
        v = doc["bufferViews"][a["bufferView"]]
        arr = np.frombuffer(
            b,
            dtype="<f4" if a["type"] == "VEC3" else "<u4",
            offset=28 + n + v["byteOffset"],
            count=v["byteLength"] // 4,
        )
        return arr.reshape(a["count"], -1)

    nodes = doc["nodes"]
    check(len(nodes) == len(raw) + 2 == 31, "GLB population")
    err = 0.0
    tris = 0
    for j, node in enumerate(nodes):
        prim = doc["meshes"][node["mesh"]]["primitives"][0]
        xyz = read(prim["attributes"]["POSITION"]).astype(float)[:, [0, 2, 1]] * [
            1000,
            -1000,
            1000,
        ]
        idx = read(prim["indices"]).reshape(-1, 3)
        check(idx.max() < len(xyz) and np.isfinite(xyz).all(), "GLB indices")
        if j < len(raw):
            check(np.array_equal(idx, raw[j]["faces"]), "mesh topology")
            err = max(
                err,
                float(
                    abs(xyz - (np.asarray(raw[j]["vertices"]) + [-1.5, 4.25, 8])).max()
                ),
            )
            tris += len(idx)
        elif j == len(raw):
            check(same(xyz[:, 2], np.zeros(4)), "plane")
        else:
            expected = np.column_stack([list(pads.values()), np.zeros(699)])
            err = max(err, float(abs(xyz.reshape(699, 32, 3).mean(1) - expected).max()))
    # Float32 at 0.1 m is spaced about 7.45 nm, bound by one ulp.
    check(err < 8e-6, "mesh conversion")
    return dict(
        max_absolute_mm=err,
        body_triangles=tris,
        nodes=len(nodes),
        pad_centers=len(pads),
    )


def load(p):
    return json.loads(p.read_text())


def run(raw, out, ledger):
    g = load(out / "inspection.json")
    m = load(out / (P + "Coordinate-Frames.json"))
    res = verify(m, g, load(out / "stack.json"))
    walls = np.array(g["notch_walls"])
    check(len(walls) == 4 and len(set(walls[:, 4])) == 4, "notch faces")
    midpoint = [np.mean(walls[:, :2]), np.mean(walls[:, 2])]
    check(same(midpoint, g["notch_midpoint"]), "wall correspondence")
    res["measured_wall_delta_B_mm"] = (
        np.array(midpoint) + [-1.5, 4.25] - [39.5, 71.565]
    ).tolist()
    pads = load(raw / "pads.json")
    with ledger.open() as stream:
        sites = {
            r["id"]: [39.5 + int(r["x_nm"]) / 1e6, 71.565 - int(r["y_nm"]) / 1e6]
            for r in csv.DictReader(stream)
        }
    check(
        len(sites) == 699
        and sites.keys() == pads.keys()
        and all(same(v, pads[k]) for k, v in sites.items()),
        "projection",
    )
    xy = np.array(list(pads.values()))
    check(same((xy.min(0) + xy.max(0)) / 2, [39.5, 71.365]), "midpoint")
    res["mesh"] = binary(out / (P + "Inspection.glb"), load(raw / "mesh.json"), pads)
    res["nominal_signed_residual_mm"] = -0.005
    res["physical_mating"] = "INSUFFICIENT_EVIDENCE"
    print(res)
    (out / "numerical-validation.json").write_text(json.dumps(res, indent=2) + "\n")


if __name__ == "__main__":
    run(*(Path(p) for p in sys.argv[1:]))
