"""Check the delivered reference evidence and exercise independent failure cases."""

from pathlib import Path
import copy, math, json, os
from .tolerances import calculate

STEP = "eda6573c8bf8d5ee32414e16eee6e923c0a20848174a1fa7307e52e2aaf756ba"
DOC = "36ee386b564630872e887db32c432830e608106213330403bade51555a5900d5"
FROZEN = json.loads(Path(__file__).with_name("expectations.json").read_text())


def baseline():
    return dict(
        step=STEP,
        doc=DOC,
        unit="mm",
        R=[[1, 0], [0, 1]],
        t=[-1.5, 4.25],
        assignment=[0, 1, 2, 3],
        S="080-1502-000_4",
        origin=[41, 67.31],
        j=[39.5, 71.565],
        center=[39.5, 71.365],
        residual=[0, -0.005],
        d=8,
        plane=0,
        pad=0,
        solid=19,
        free=10,
        count=699,
        stack=calculate(),
        moving=0,
    )


def validate(r):
    if (r["step"], r["doc"]) != (STEP, DOC):
        return "stale"
    if r["unit"] != "mm":
        return "unit"
    if not math.isfinite(r["d"]) or r["d"] <= 0:
        return "separation"
    if (r["solid"], r["free"], r["count"]) != (19, 10, 699):
        return "inventory"
    if r["S"] != "080-1502-000_4":
        return "instance"
    (a, b), (c, d) = r["R"]
    if abs(a * d - b * c - 1) > 1e-9:
        return "reflection"
    if math.dist([a, b, c, d], [1, 0, 0, 1]) > 1e-9:
        return "rotation"
    if r["assignment"] != list(range(4)):
        return "axes"
    tx, ty = r["t"]
    if math.dist(r["t"], [-1.5, 4.25]) > 1e-7:
        return "translation"
    x, y = r["origin"]
    u, v = r["j"]
    if (
        math.dist([u, v], [39.5, 71.565]) > 1e-7
        or math.dist(r["center"], [u, v - 0.2]) > 1e-7
    ):
        return "array"
    delta = [a * x + b * y + tx - u, c * x + d * y + ty - v]
    if math.dist(delta, [0, -0.005]) > 1e-7:
        return "landmark"
    if math.dist(delta, r["residual"]) > 1e-7:
        return "residual"
    if abs(r["plane"]) > 1e-7:
        return "carrier"
    if abs(r["pad"]) > 1e-7:
        return "projection"
    if abs(r["moving"]) > 1e-6:
        return "motion"
    s = r["stack"]
    if [s[k] for k in ["low", "nominal", "high"]] != [7870, 8200, 8530]:
        return "stack"
    if s["margins"] != [s["low"] - 7850, 8150 - s["high"]]:
        return "sign"
    if s["required_nominal"] != [4180, 3820] or s["exact_spacer"] != [4050, 3950]:
        return "support"
    return "valid"


def challenges(base):
    for label, h in zip(FROZEN["valid"], [8, 7.923, 7.85, 8.53], strict=True):
        yield label, dict(base, d=h), "valid"
    for label, (key, value, reason) in zip(
        FROZEN["reject"],
        [
            ("R", [[-1, 0], [0, -1]], "rotation"),
            ("R", [[-1, 0], [0, 1]], "reflection"),
            ("assignment", [0, 2, 1, 3], "axes"),
            ("unit", "in", "unit"),
            ("t", [1.5, -4.25], "translation"),
            ("center", base["j"], "array"),
            ("origin", [41, 68.26], "landmark"),
            ("residual", [0, 0], "residual"),
            ("stack.margins", [20, 380], "sign"),
            ("stack.high", 8730, "stack"),
            ("plane", 0.15, "carrier"),
            ("pad", 0.15, "projection"),
            ("step", "0" * 64, "stale"),
            ("S", "TA990SA-A1_1", "instance"),
            ("d", float("nan"), "separation"),
            ("solid", 18, "inventory"),
            ("solid", 29, "inventory"),
        ],
        strict=True,
    ):
        r = copy.deepcopy(base)
        if "." in key:
            r["stack"][key.split(".")[1]] = value
        else:
            r[key] = value
        yield label, r, reason


def evidence(path):
    def read(name):
        return json.loads((path / (name + ".json")).read_text())

    reg = read("ORION-X64-C04B1-Registration")
    fit = reg["fit"]
    g = read("xcaf")
    a = fit["selected"]
    doc = read("native")
    assert fit["step"] == g["step"] and doc["source"] == reg["native_sha"]
    (occ,) = [o for o in g["occurrences"] if o["world"] == fit["S"]]
    r = dict(
        step=fit["step"],
        doc=doc["source"],
        unit=fit["units"],
        R=a["R"],
        t=a["t"],
        assignment=a["assignment"],
        S=occ["child"],
        origin=[row[3] for row in fit["S"][:2]],
        j=reg["J3"],
        center=reg["center"],
        residual=a["origin"],
        solid=len(g["solids"]),
        free=sum(not x["closed"] for x in g["shells"]),
        count=len(reg["pad_residuals"]),
        stack=read("interval"),
    )
    for cycle in doc["cycles"]:
        for stage in ["first", "recompute", "reopen"]:
            err = cycle[stage]
            r.update(
                d=cycle["d"],
                plane=err["plane"],
                pad=max(err["pads"], max(map(max, reg["pad_residuals"].values()))),
                moving=max(err.values()),
            )
            assert validate(r) == "valid"
    return r


def conflicting(h):
    return set(h["nc"]) == {"T10", "T22"} and {a[1] for a in h["odb"]} == {
        v[2] for v in h["allegro"]
    } == {"PTH_500C275P_005TOL", "NTH_600P"}


if __name__ == "__main__":
    p = Path(os.environ["O"])
    record = evidence(p)
    hits = json.loads((p / "drills.json").read_text())["hits"]
    assert len(hits) == 4 and all(map(conflicting, hits.values()))
    results = [
        dict(name=name, expected=expect, observed=validate(c))
        for name, c, expect in challenges(record)
    ]
    print(len(results))
    assert all(r["expected"] == r["observed"] for r in results)
    (p / "controls.json").write_text(json.dumps(results, indent=1))
