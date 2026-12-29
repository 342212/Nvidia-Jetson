"""Measure effective margins on a stock library part in memory. No files are saved."""

import json
import os
from pathlib import Path
import pcbnew as k


def probe():
    if not k.GetBuildVersion().startswith("10.0.9"):
        raise RuntimeError("Use the pinned KiCad 10.0.9 bindings")
    stock = "BGA-68_5.0x5.0mm_Layout9x9_P0.5mm_Ball0.3mm_Pad0.25mm_NSMD"
    source = Path(os.environ["KICAD10_FOOTPRINT_DIR"]) / "Package_BGA.pretty"
    fp = k.FootprintLoad(str(source), stock)
    board = k.BOARD()
    board.Add(fp)
    settings = board.GetDesignSettings()
    pad = next(p for p in fp.Pads() if p.GetNumber() == "A1")
    results = {}

    def margins(obj, mask=None, paste=None, ratio=None):
        obj.SetLocalSolderMaskMargin(mask)
        obj.SetLocalSolderPasteMargin(paste)
        obj.SetLocalSolderPasteMarginRatio(ratio)

    def record(name, expected):
        v = pad.GetSolderPasteMargin(k.F_Paste)
        actual = [pad.GetSolderMaskExpansion(k.F_Mask), v.x, v.y]
        results[name] = actual
        if expected != actual:
            raise ValueError((name, expected, actual))

    settings.m_SolderMaskExpansion = 23000
    settings.m_SolderPasteMargin = -12000
    settings.m_SolderPasteMarginRatio = 0.04
    record("inherited_board", [23000, -2000, -2000])
    margins(fp, 31000, -19000, 0.02)
    record("inherited_footprint", [31000, -14000, -14000])
    margins(pad, 25000, 0, None)
    record("zero_absolute_only", [25000, 5000, 5000])
    margins(pad, 50000, 0, 0.0)
    record("both_explicit", [50000, 0, 0])
    margins(pad, 0, 0, 0.0)
    record("explicit_zero", [0, 0, 0])
    margins(pad)
    margins(fp)
    record("reset_to_none", [23000, -2000, -2000])
    return dict(
        stock=stock, version=k.GetBuildVersion(), mask_paste_x_paste_y_nm=results
    )


if __name__ == "__main__":
    print(json.dumps(probe(), sort_keys=True, indent=2))
