"""Run with activated KiCad 10 Python bindings."""

from pathlib import Path
import os, pcbnew, json, hashlib

(p,) = Path(os.environ["I"], "artwork").rglob("*.kicad_mod")
assert pcbnew.GetBuildVersion().startswith("10.0.9")
f = pcbnew.FootprintLoad(str(p.parent), p.stem)
pads = {a.GetNumber(): [a.GetPosition().x, a.GetPosition().y] for a in f.Pads()}
assert len(pads) == len(list(f.Pads())) == 699
Path(os.environ["O"], "kicad.json").write_text(
    json.dumps(
        dict(
            version=pcbnew.GetBuildVersion(),
            sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
            nm=pads,
        )
    )
)
