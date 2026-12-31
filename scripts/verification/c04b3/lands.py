"""Read-only join between the registered data and the sealed native footprint."""

from pathlib import Path
from collections import Counter
import os, json, hashlib, pcbnew

c = Path(os.environ["B"]) / "Controlled inputs"
o = Path(os.environ["O"])
(p,) = (c / "artwork").rglob("*.kicad_mod")
r = json.loads(next(o.glob("*-Registration.json")).read_text())
assert (
    pcbnew.GetBuildVersion().startswith("10.0.9")
    and hashlib.sha256(p.read_bytes()).hexdigest() == r["native_footprint"]
)
f = pcbnew.FootprintLoad(str(p.parent), p.stem)
sites = {}
for pad in f.Pads():
    name = pad.GetNumber()
    assert name not in sites
    row = r["records"][name]
    pt = pad.GetPosition()
    assert (
        round((row["B"][0] - 39.5) * 1e6) == pt.x
        and round((71.565 - row["B"][1]) * 1e6) == pt.y
    )
    assert (
        pad.GetSizeX() == pad.GetSizeY() == 500000
        and pad.GetShape() == pcbnew.PAD_SHAPE_CIRCLE
    )
    assert all(pad.IsOnLayer(l) for l in (pcbnew.F_Cu, pcbnew.F_Mask, pcbnew.F_Paste))
    assert pad.GetLocalSolderPasteMargin() == pad.GetLocalSolderPasteMarginRatio() == 0
    sites[name] = 500000 + 2 * pad.GetLocalSolderMaskMargin()
    assert sites[name] == row["mask_nm"]
assert set(sites) == set(r["records"]) and Counter(sites.values()) == {
    600000: 456,
    550000: 243,
}
data = dict(
    version=pcbnew.GetBuildVersion(),
    footprint=p.name,
    sha256=r["native_footprint"],
    pad_count=len(sites),
    mask_diameters_nm=Counter(sites.values()),
    copper_and_paste_nm=500000,
)
(o / "lands.json").write_text(json.dumps(data, indent=1))
print(data)
