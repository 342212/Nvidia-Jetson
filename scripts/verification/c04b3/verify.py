"""Delivery checks against pinned inputs and independent invariants."""

import os, hashlib, json, csv
from pathlib import Path
import numpy as np
from .register import validate_pose, require, EPS
from .support import solve

STEPS = [7.85, 7.87, 8.0, 8.15, 8.20, 8.53, 8.0]
PINNED = {
    "reference.csv": "c745f35a1a1be727ef6ab00b07afbb9bb74252be11738b3d6027407df0d4be58",
    "2034560003.stp": "af99d9fe2f479d0eedb352983c0de541384bd5212342aad2131bfb2dcc82b2bd",
    "p3701-sku0-simplified.stp": "eda6573c8bf8d5ee32414e16eee6e923c0a20848174a1fa7307e52e2aaf756ba",
    "2034560003_sd.pdf": "2da852942a97f02ec85e0bb6d777dfbd111c9ee9b61867428984825af0d4678b",
    "2048430001_sd.pdf": "1501f64d5f783f816c2d0374ca28ed767360a6596599401e2aa7ce566afd640a",
    "2028280001-000.pdf": "9ca9361b59aa853a5299cf73b6eb591b09bded2aff666e01c14f35605d8c6a20",
    "2028280001-AS-000.pdf": "a95058740c12cb7ddc72814c243ddbf8fc12feb19afce41c96ecbe7839c3ea71",
    "2043581506EE-000.pdf": "143729f56ee81e4ac463c31d1501c72d7c5a7cbd57bac19823bfee4704e51ffe",
    "198369027-659-2034560003.zip": "41d7cc7ffe8484f6119a74dd78e5dbe5363ec151bd713163ff6da0c5123efdd7",
}


def pose(r):
    require(np.array_equal(r, [[0, 1], [-1, 0]]), "wrong oriented axes for pinned STEP")


def motion(row):
    d = row["d"]
    gap = d - 7.9087416587
    require(
        abs(row["guide_to_pcb_mm"] - gap) < 1e-6
        and abs(row["proxy_to_plane_mm"] - (d - 4.776992)) < 1e-6
        and abs(row["cover_to_plane_mm"] - (d - 4.11)) < 1e-6,
        "propagation",
    )
    require(
        len(row["board_interior_points"]) == (2 if gap < 0 else 0)
        and row["proxy_shared_interior"] == [True] * 3,
        "overlap evidence",
    )
    require(max(map(abs, row["errors_mm"].values())) < 1e-6, "motion error")


def limits(physical_result, elastic_limits, gate):
    require(physical_result == "UNRESOLVED", "unverified engagement or interference")
    require(elastic_limits is None, "unsupported elastic credit")
    require(gate == "HOLD", "unsupported release")


def verify(o):
    def read(pattern):
        return json.loads(next(o.glob(pattern)).read_text())

    inv = read("inventory.json")["files"]
    for n, v in PINNED.items():
        require(inv[n]["sha256"] == v, "changed source " + n)
    r = read("*-Registration.json")
    require(r["source"] == PINNED["2034560003.stp"], "registration provenance")
    require(
        r["native_footprint"]
        == "bc99f4d698c6ffd1ddada1dcb25d4d327f6f46a2a07b3f7eb8527eabe619d79d",
        "footprint provenance",
    )
    pose(r["R"])
    rows = list(r["records"].values())
    balls = [p for p in rows if p["ball"] is not None]
    require(
        len(rows) == len({tuple(p["B"]) for p in rows}) == 699
        and len(set(tuple(p) for p in r["empty_B"])) == 16,
        "population",
    )
    require(
        len(set(p["molex"] for p in rows)) == 699
        and sum(p["reserved"] for p in rows) == 38,
        "policy",
    )
    require(
        len({face for p in rows for face in p["bend"]["faces"]}) == 1398,
        "distinct bend surfaces",
    )
    require(
        len({face for p in balls for face in p["ball"]["faces"]}) == 628,
        "distinct spherical surfaces",
    )
    xyz = np.array([p["ball"]["step"] for p in balls])
    fitted = np.column_stack((xyz[:, 1], -xyz[:, 0], xyz[:, 2])) + r["t"]
    delta = np.linalg.norm(fitted[:, :2] - [p["B"] for p in balls], axis=1)
    require(
        delta.max() < EPS
        and abs(np.sqrt(np.mean(delta**2)) - r["metrics"]["rms_mm"]) < 1e-12,
        "pad correspondence",
    )
    validate_pose(
        r["R"],
        r["notch_B"],
        r["array_center_B"],
        max(abs(fitted[:, 2] - 0.3)),
        len(balls),
    )
    a = read("motion.json")
    require(
        a["assembly"]
        == hashlib.sha256(next(o.glob("*.FCStd")).read_bytes()).hexdigest(),
        "stale native document",
    )
    require([p["d"] for p in a["sweep"]] == STEPS, "sweep incomplete")
    for p in a["sweep"]:
        motion(p)
    budget = read("budget.json")
    require(budget["base"] == solve(), "support inputs")
    claim = read("scope.json")
    limits(claim["physical_result"], budget["elastic_limits"], claim["gate9"])
    with next(o.glob("*-Support-Feasibility.csv")).open() as f:
        require(
            [v["id"] for v in csv.DictReader(f)] == list("ABCDEF"),
            "support alternatives",
        )
    return "Validated carrier fit, reopened motion, axial budget and release boundary."


if __name__ == "__main__":
    print(verify(Path(os.environ["O"])))
