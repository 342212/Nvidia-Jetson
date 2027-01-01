"""Offline browser view generated from the validated D01-B inputs only."""

from pathlib import Path
import os, json
from model import inputs

cases = {}
for s, links, loads in inputs():
    cells = []
    for k, x in links.items():
        if x["ownership"] != "LOAD" or x["activation"] == "OFF":
            continue
        vals = [float(x[p + "_W"]) for p in ("low", "mid", "high")]
        assert min(vals) > 0
        cells.append(
            [k, loads[k]["consumer"], x["rail"], x["location"], loads[k]["group"], vals]
        )
    cases[s["id"]] = [
        s["title"],
        s["class"],
        s["feed"],
        s["events"],
        cells,
        s["mode"],
        s["state"],
    ]
text = (
    Path(__file__)
    .with_name("explorer.html")
    .read_text()
    .replace(
        "__INPUTS__", json.dumps(cases, separators=(",", ":")).replace("<", "\\u003c")
    )
)
(Path(os.environ["O"]) / "ORION-X64-D01B-Power-Explorer.html").write_text(text)
