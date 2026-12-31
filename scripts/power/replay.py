"""Recompute the independent ZIP's bench and sharing fixtures with Python alone."""

import os, json
from pathlib import Path
from examples import example
from flow import contact, solve, Band, F
from contracts import read, check

o = Path(os.environ["O"])
data = json.loads((o / "scenarios.json").read_text())
check(json.loads(json.dumps(example())) == data["input"], "fixture changed")
check(
    set(data["outputs"]) == {"START", "RUN", "PULSE"} and data["commercial_W"] is None,
    "case separation",
)
for name, expected in data["outputs"].items():
    actual = {
        k: {q: v.values() if isinstance(v, Band) else v for q, v in record.items()}
        for k, record in solve(example(), name, data["selected"]).items()
    }
    check(actual == expected, name)
rows = read(o / "sharing.csv")
check(len(rows) == 124, "sharing count")
for r in rows:
    vals = contact(r["comparison_A"], int(r["n"]), r["k"], F(int(r["mohm"]), 1000))
    for k, x in vals.items():
        check(float(x) == float(r[k]), r)
print(
    "Three synthetic fixtures and 124 sensitivity cases reproduced. Commercial demand unknown."
)
