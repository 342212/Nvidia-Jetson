"""Join concentric reference flashes to Allegro, and summarize existing C03-D plots."""

import sys, zipfile
from collections import Counter
from pathlib import Path
from gerbonara import GerberFile
from gerbonara.graphic_objects import Flash
from physical import ROOT, NAME, write, check, rows, xy, digest, load
from artwork import reference, board_xy, gc, decode, check_flashes, LAYERS


def reconcile(work, out):
    check(not out.is_relative_to(ROOT), "private only")
    ref = reference(out)
    coords = board_xy(ref)
    src = work / "a2"
    hashes = load(ROOT / "validation/C03A2_sources.json")
    for name, alias in [("Allegro_layout_ascii_extract", "A"), ("Gerber_files", "G")]:
        check(
            digest(src / (alias + ".zip"))
            == hashes["P3737_A05_" + name + ".zip"]["sha256"],
            "archive",
        )
    with zipfile.ZipFile(src / "G.zip") as z:
        path = src / "G/l1_top.art"
        (key,) = [n for n in z.namelist() if Path(n).name == path.name]
        check(z.read(key) == path.read_bytes(), "copper source")
    flashes = Counter(
        gc((o.x, o.y))
        for o in GerberFile.open(path).objects
        if isinstance(o, Flash)
        and gc((o.x, o.y)) in coords
        and o.aperture.diameter == 0.25
    )
    vias = Counter()
    with zipfile.ZipFile(src / "A.zip") as z, z.open(z.namelist()[0]) as f:
        for line in f:
            if line.startswith(b"S!VIA CLASS!TOP!"):
                r = line.decode("latin1").split("!")
                if xy(r[6:]) in coords:
                    check(
                        r[4] == "CIRCLE"
                        and xy(r[8:]) == (250000, 250000)
                        and "VML_T_L2_025C010P" in r,
                        "via stack",
                    )
                    vias[xy(r[6:])] += 1
    check(flashes == vias and len(vias) == sum(vias.values()) == 292, "via sites")
    edge = rows(out / "edge.csv")
    check(len(edge) == 699 and {r["id"] for r in edge} == set(ref), "edges")
    via_ids = {coords[pt] for pt in vias}
    write(
        out / "vias.csv",
        "id edge via",
        ((r["id"], r["edge"], int(r["id"] in via_ids)) for r in edge),
    )
    print(Counter((r["edge"], r["id"] in via_ids) for r in edge))
    records = []
    for mode in [
        "delivered",
        "saved",
        "inherited",
        "no_distance",
        "no_ratio",
        "no_mask",
        "web100",
        "web350",
    ]:
        for layer in LAYERS:
            file = out / "experiments" / mode / "art" / f"{NAME}-F_{layer}.gbr"
            if mode.startswith("web") and layer == "Mask":
                measures = rows(out / "experiments" / (mode + ".csv"))
                check(
                    len(measures) == len({r["component"] for r in measures}) == 699,
                    "web count",
                )
                print(
                    mode,
                    min(float(r["gap_nm"]) for r in measures),
                    sum(float(r["area_mm2"]) for r in measures),
                    max(float(r["shift_nm"]) for r in measures),
                )
                records.append(
                    (mode, layer, "regions", 699, "varies", "changed contours")
                )
            else:
                actual = decode(file, layer, ref)
                changed = {
                    ("no_mask", "Mask"): 660000,
                    ("no_ratio", "Paste"): 540000,
                    ("no_distance", "Paste"): 460000,
                }.get((mode, layer))
                if changed:
                    check(set(actual.values()) == {changed}, "stress")
                else:
                    check_flashes(actual, ref, layer)
                for size, count in sorted(Counter(actual.values()).items()):
                    records.append(
                        (
                            mode,
                            layer,
                            "circles",
                            count,
                            size,
                            "expected change" if changed else "exact by site",
                        )
                    )
    write(
        out / "layers.csv", "fixture layer form count diameter_nm comparison", records
    )


if __name__ == "__main__":
    reconcile(*map(lambda p: Path(p).resolve(), sys.argv[1:]))
