"""Drawing-only tessellations. Section edges and interior probes never set datums."""

import os, json
from pathlib import Path
import numpy as np


def meshes(d=8):
    w, o = [Path(os.environ[i]) for i in ("W", "O")]
    r = json.loads(next(o.glob("*-Registration.json")).read_text())
    a = np.load(w / "connector.npz")
    v = a["v"]
    v[:, :2] = v[:, :2] @ np.array(r["R"]).T
    yield v + r["t"], a["f"]
    for item in json.loads((w / "module.json").read_text())[:19]:
        yield np.array(item["vertices"]) + [-1.5, 4.25, d], np.array(item["faces"])


def cut(mesh, axis, value):
    v, f = mesh
    depth = v[:, axis] - value
    mask = (depth > 0)[f]
    idx = np.where(mask.any(1) & ~mask.all(1))[0]
    left, right = np.where(mask[idx] != np.roll(mask[idx], -1, axis=1))
    a, b = f[idx[left], right], f[idx[left], (right + 1) % 3]
    t = (depth[a] / (depth[a] - depth[b]))[:, None]
    cross = v[a] + (v[b] - v[a]) * t
    return np.delete(cross, axis, axis=1).reshape(-1, 2, 2)
