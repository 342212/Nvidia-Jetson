"""Independent source assertions and numerical screens for the private evidence set."""

from pathlib import Path
from fractions import Fraction as F
import os, json, fitz, hashlib
from contracts import read, check, sha, E, private

o, w, i, b = [Path(os.environ[k]) for k in ("O", "W", "I", "B")]
inputs = [
    *i.glob("P3737*"),
    *i.glob("Jetson*pdf"),
    *(b / "input").glob("*.pdf"),
    *w.glob("*.nvxlsx"),
    Path("/workspace/sv/policy/electrical_policy.csv"),
    Path("/workspace/sv/history/review/independent.json"),
]
digests = {p.name: sha(p) for p in inputs}
check(digests == json.loads((o / "source-hashes.json").read_text()), "source mismatch")
check(
    hashlib.sha256(json.dumps(digests, sort_keys=True).encode()).hexdigest()
    == "7ac041c437ab2ac2c2a95fce8f5e5541c27978d133f02bc7fdfe126340738e60",
    "original manifest changed",
)
private(o)
ds = fitz.open(next(i.glob("*Data-Sheet*pdf")))
dg = fitz.open(next(i.glob("*Series_Design*pdf")))
for name in dg.embfile_names():
    check((w / name).read_bytes() == dg.embfile_get(name), "attachment")
pages = {n: " ".join(ds[n - 1].get_text().split()) for n in (48, 49)}
for n, el in enumerate(read(E)[:15], 1):
    check(el["limit_id"] == f"EL{n:03}", "order")
    text = pages[48 if n <= 11 else 49]
    values = " ".join(el[s] for s in ["minimum", "typical", "maximum", "unit"] if el[s])
    tag = el["parameter"] + " " if n not in [9, 10, 11] else ""
    check(tag + values in text, el["limit_id"])
check("5.4 A @20V" in pages[48] and "6.0 A @5V" in pages[48], "stress test points")
boxes = [[round(x, 1) for x in path["rect"]] for path in dg[33].get_drawings()]
coords = [
    [423.9, 250.5, 538.3, 250.5],
    [423.9, 245.9, 423.9, 326.5],
    [423.9, 253.4, 452.4, 301.0],
    [423.9, 321.6, 506.3, 345.7],
    [455.9, 296.5, 455.9, 319.5],
]
check(all(r in boxes for r in coords), "review timing leaders")
parts = {r["ref"]: r["part"] for r in read(o / "components.csv")}
for k, r in {
    "R421": "100kohm 5%",
    "R422": "47kohm 5%",
    "R585": "10R 5% 1/8W",
    "R591": "10R 5% 1/8W",
}.items():
    check(r in parts[k], k)
sch = fitz.open(next(i.glob("*Concept*pdf")))
check("Vth- = (100k/47k+1)*2.0V" in sch[31].get_text(), "reference model")
ratios = [
    1 + F(100 * top, 47 * bottom) for top, bottom in [(95, 105), (100, 100), (105, 95)]
]
result = dict(
    basis="P3737 A05 K, design only. R421/R422 opposite 5 percent extremes. Ideal thresholds as drawn on sheet 32 without IC tolerance, current, dynamic lag or source drop. Ordered min, nominal, max. No ORION settings.",
    falling_V=[float(r * 2) for r in ratios],
    rising_V=[float(r * F(21, 10)) for r in ratios],
    bleed="A05 sheet 34. At nominal 3.3 V and ideal closed Q516. R585 and R591 at nominal. Verify pulse rating, duty, load and gate drive. Not a measured decay or a resistor overload conclusion.",
    initial_each_W=float(F("3.3") ** 2 / 10),
    initial_total_A=float(F("3.3") / 5),
    ideal_decay_time_constant_s_per_F=5,
    figure="DG-10653-001 v1.81 p20 Figure 5-2. PDF points from upper left, not time measurements. L54 plateau, common leader, short and long dimensions, L62 leader.",
    path_boxes=coords,
)
check(max(result["falling_V"]) < 7, "HV warning sensitivity")
(o / "reference-screens.json").write_text(json.dumps(result, indent=2) + "\n")
print(
    len(inputs), "sources and exports checked. Falling sensitivity", result["falling_V"]
)
