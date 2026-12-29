"""Inspect KiCad 10.0.9 X2 circle plots. Keep raw comparison files outside release outputs."""

import argparse, csv, json, re, shutil, subprocess, tempfile
from pathlib import Path
from collections import Counter
import pcbnew as k
from verify_native_connector_footprint import (
    N,
    P,
    L,
    OFFSET,
    paths,
    library,
    model,
    native,
    compare,
    ROOT,
)
from connector_geometry import need, dump, nm, sha, table, read

LAYERS = {"Cu": "Copper,L1,Top", "Mask": "Soldermask,Top", "Paste": "Paste,Top"}


def parse(path, layer, ref):
    s = path.read_text()
    polarity = "Negative" if layer == "Mask" else "Positive"
    need(
        all(
            t in s
            for t in (
                "%TF.FilePolarity," + polarity + "*%",
                "%TF.FileFunction," + LAYERS[layer] + "*%",
                "%MOMM*%",
                "%LPD*%",
                "%FSLAX46Y46*%",
                "%TF.SameCoordinates,Original*%",
            )
        ),
        "plot frame/polarity",
    )
    tools = {}
    bysite = {v[:2]: i for i, v in ref.items()}
    points = {}
    tool = pin = None
    for line in s.splitlines():
        if m := re.fullmatch(r"%ADD(\d+)C,([0-9.]+)\*%", line):
            tools[m[1]] = nm(m[2])
        elif m := re.fullmatch(r"D(\d+)\*", line):
            tool = m[1]
        elif m := re.fullmatch(r"%TO.P,J3,([A-L]\d+)\*%", line):
            pin = m[1]
        elif m := re.fullmatch(r"X(-?\d+)Y(-?\d+)D03\*", line):
            x, y = int(m[1]) - OFFSET[0], -int(m[2]) - OFFSET[1]
            key = bysite.get((x, y))
            need(
                key and key not in points and (layer != "Cu" or pin == key),
                "flash identity",
            )
            points[key] = (x, y, tools[tool])
            pin = None
        elif line in (
            "G01*",
            "M02*",
            "%MOMM*%",
            "%FSLAX46Y46*%",
            "%LPD*%",
        ) or line.startswith(("G04 ", "%TF.", "%TA.", "%TO.", "%TD")):
            continue
        else:
            raise ValueError("unexpected plot primitive " + line[:50])
    need(points.keys() == ref.keys() and s.strip().endswith("M02*"), "missing flash")
    return points, dict(
        count=len(points),
        definitions=len(tools),
        polarity=polarity,
        diameters_nm=dict(Counter(v[2] for v in points.values())),
    )


def plot(pcb, dest):
    dest.mkdir(parents=True, exist_ok=False)
    subprocess.run(
        [
            "kicad-cli",
            "pcb",
            "export",
            "gerbers",
            "-l",
            "F.Cu,F.Mask,F.Paste",
            "--no-protel-ext",
            "--precision",
            "6",
            "-o",
            str(dest) + "/",
            str(pcb),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    return {layer: dest / (N + "-F_" + layer + ".gbr") for layer in LAYERS}


def evidence(out, files, ref):
    a = {}
    stats = {}
    for layer, path in files.items():
        a[layer], stats[layer] = parse(path, layer, ref)
    actual = {i: (*a["Cu"][i], a["Mask"][i][2], a["Paste"][i][2]) for i in ref}
    result, _ = compare("native_plot", actual, ref)
    mod, pcb = paths(out)
    v = out / "validation"
    table(
        v / "native_flashes.csv",
        "id x_nm y_nm copper_nm mask_nm paste_nm",
        [[i, *p] for i, p in actual.items()],
    )
    artifact = [
        mod,
        pcb,
        pcb.with_suffix(".kicad_pro"),
        out / "fp-lib-table",
        v / "native_flashes.csv",
    ]
    report = dict(
        comparison=result,
        layers=stats,
        source_sha256={f.relative_to(out).as_posix(): sha(f) for f in artifact},
        raw_plot_sha256={l: sha(f) for l, f in files.items()},
    )
    dump(v / "native_plots.json", report)
    print(result, stats)


def fresh(out):
    for name, h in read(out / "validation/native_plots.json")["source_sha256"].items():
        need(sha(out / name) == h, "stale evidence")


def fixture(out, folder, name):
    folder.mkdir()
    for file in [*paths(out)[1:], out / (N + ".kicad_pro"), out / "fp-lib-table"]:
        shutil.copyfile(file, folder / file.name)
    shutil.copytree(library(out), folder / (N + ".pretty"))
    pcb = paths(folder)[1]
    b = k.LoadBoard(str(pcb))
    (f,) = b.GetFootprints()
    settings = b.GetDesignSettings()
    if name == "replace":
        del f
        b.DeleteAllFootprints()
        f = k.FootprintLoad(str(library(folder)), P)
        f.SetFPIDAsString(L + ":" + P)
        f.SetPosition(k.VECTOR2I(*OFFSET))
        b.Add(f)
    if name in ("board_mask", "replace", "unset_mask"):
        settings.m_SolderMaskExpansion = 80000
    if name in ("board_absolute", "replace", "unset_absolute"):
        settings.m_SolderPasteMargin = -20000
    if name in ("board_ratio", "replace", "unset_ratio"):
        settings.m_SolderPasteMarginRatio = 0.04
    if name.startswith("web"):
        settings.m_SolderMaskMinWidth = int(name[3:]) * 1000
    if name.startswith("fp_"):
        f.SetLocalSolderMaskMargin(100000)
        f.SetLocalSolderPasteMargin(-30000)
        f.SetLocalSolderPasteMarginRatio(0.02)
    for p in f.Pads():
        if name in ("unset_mask", "fp_unset"):
            p.SetLocalSolderMaskMargin(None)
        if name in ("unset_absolute", "fp_unset"):
            p.SetLocalSolderPasteMargin(None)
        if name in ("unset_ratio", "fp_unset"):
            p.SetLocalSolderPasteMarginRatio(None)
    need(k.SaveBoard(str(pcb), b), "stress save")
    reloaded = k.LoadBoard(str(pcb))
    settings = reloaded.GetDesignSettings()
    (fp,) = reloaded.GetFootprints()
    values = [
        settings.m_SolderMaskExpansion,
        settings.m_SolderPasteMargin,
        settings.m_SolderPasteMarginRatio,
        settings.m_SolderMaskMinWidth,
    ]
    overrides = [
        fp.GetLocalSolderMaskMargin(),
        fp.GetLocalSolderPasteMargin(),
        fp.GetLocalSolderPasteMarginRatio(),
    ]
    return pcb, values, overrides


def stress(out, root, ref):
    results = []
    for (
        name
    ) in "resave board_mask board_absolute board_ratio web100 web350 fp_override replace unset_absolute unset_ratio unset_mask fp_unset".split():
        pcb, board, fp = fixture(out, root / name, name)
        files = plot(pcb, pcb.parent / "plots")
        case = dict(name=name, board=board, footprint=fp)
        for i, (layer, file) in enumerate(files.items(), 2):
            if (
                layer == "Mask"
                and name.startswith("web")
                and "G36*" in file.read_text()
            ):
                s = file.read_text()
                case[layer] = {
                    "regions": s.count("G36*"),
                    "flashes": s.count("D03*"),
                    "needs_polygon_check": True,
                }
                continue
            points, stats = parse(file, layer, ref)
            case[layer] = {
                "mismatch": sum(p[2] != ref[key][i] for key, p in points.items()),
                "diameters": stats["diameters_nm"],
            }
        results.append(case)
        print(name, board, fp, case["Mask"], case["Paste"], flush=True)
        dump(out / "validation/margin_tests.json", results)


if __name__ == "__main__":
    arg = argparse.ArgumentParser(description=__doc__)
    for a in ("project", "geometry", "scratch"):
        arg.add_argument("--" + a, type=Path, required=True)
    arg.add_argument("--stress", action="store_true")
    a = arg.parse_args()
    out = a.project.resolve()
    library(out)
    ref = model(a.geometry)
    need(not a.scratch.resolve().is_relative_to(ROOT), "private plots only")
    a.scratch.mkdir(parents=True)
    need(
        subprocess.check_output(["kicad-cli", "version"], text=True).strip()
        == "10.0.9",
        "CLI",
    )
    evidence(out, plot(paths(out)[1], a.scratch / "plots"), ref)
    if a.stress:
        stress(out, a.scratch, ref)
    fresh(out)
