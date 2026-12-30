"""Read-only C03-D proof of nominal clearances from KiCad's loaded pads.

Run with KiCad 10.0.9's Python bindings on a private physical.py audit root.
The full pair ledger stores exact squared distances and rounded display values.
Only integer quantities participate in this second check.
"""

import csv
import sys
from collections import Counter
from pathlib import Path

import pcbnew as k

from physical import MOD, NAME, check, insert, rows

MINIMUM_NM = {"center": 900000, "copper": 400000, "mask": 300000, "paste": 400000}


def read_pads(part, origin):
    check(part is not None, "missing footprint")
    pos = part.GetPosition()
    check((pos.x, pos.y) == origin and part.GetOrientationDegrees() == 0, "placement")
    check(part.GetLayer() == k.F_Cu, "side")
    pads = {}
    for pad in part.Pads():
        xy = pad.GetPosition()
        size = pad.GetSize()
        mask = pad.GetSolderMaskExpansion(k.F_Mask)
        paste = pad.GetSolderPasteMargin(k.F_Paste)
        check(pad.GetShape() == k.PAD_SHAPE_CIRCLE and size.x == size.y, "land")
        check(paste.x == paste.y, "paste")
        diameters = (size.x, size.x + 2 * mask, size.x + 2 * paste.x)
        insert(pads, pad.GetNumber(), (xy.x - pos.x, xy.y - pos.y, *diameters))
    return pads


def prove(pads, directory):
    """Prove each lower bound and identify every equality without a square root."""
    seen = set()
    ties = Counter()
    best = {}
    nearest = {}
    with (directory / "pairs.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            a, b = sorted((row["a"], row["b"]))
            check(a != b and (a, b) not in seen, "duplicate or self pair")
            seen.add((a, b))
            x1, y1, *d1 = pads[a]
            x2, y2, *d2 = pads[b]
            sq = (x1 - x2) ** 2 + (y1 - y2) ** 2
            check(sq == int(row["squared_distance_nm2"]), "squared distance")
            for key, other in ((a, b), (b, a)):
                if key not in best or sq < best[key]:
                    best[key] = sq
                    nearest[key] = [other]
                elif sq == best[key]:
                    nearest[key].append(other)

            # For circular lands, gap >= g iff 4 * distance² >= (2g + d1 + d2)².
            for (name, gap), u, v in zip(
                MINIMUM_NM.items(), (0, *d1), (0, *d2), strict=True
            ):
                residual = 4 * sq - (2 * gap + u + v) ** 2
                check(residual >= 0, f"{name} below minimum at {a}/{b}")
                if residual == 0:
                    ties[name, a, b, gap] += 1

    check(len(seen) == 243951, "incomplete pair set")
    reported = Counter(
        (r["measure"], *sorted((r["a"], r["b"])), int(r["nm"]))
        for r in rows(directory / "minimum_pairs.csv")
    )
    check(reported == ties, "minimum pairs")
    counts = Counter(t[0] for t in ties)
    check(set(counts) == set(MINIMUM_NM), "unattained minimum")
    neighbors = Counter((a, b, best[a]) for a, ns in nearest.items() for b in ns)
    check(
        neighbors
        == Counter(
            (r["id"], r["nearest"], int(r["squared_nm2"]))
            for r in rows(directory / "nearest.csv")
        ),
        "nearest neighbors",
    )
    print(len(seen), "pairs", dict(counts), len(neighbors), "directed nearest ties")


def audit(root):
    check(k.GetBuildVersion().split("+")[0] == "10.0.9", "KiCad version")
    project = root / "original" / NAME
    directory = root / "physical"
    ref = {}
    fields = ("x_nm", "y_nm", "copper_nm", "mask_nm", "paste_nm")
    for r in rows(directory / "reference.csv"):
        insert(ref, r["id"], tuple(int(r[f]) for f in fields))
    check(len(ref) == 699, "reference population")
    part = k.FootprintLoad(str(project / (NAME + ".pretty")), MOD)
    pads = read_pads(part, (0, 0))
    board = k.LoadBoard(str(project / (NAME + ".kicad_pcb")))
    (instance,) = board.GetFootprints()
    check(pads == ref == read_pads(instance, (100000000, 75000000)), "site data")
    prove(pads, directory)


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
