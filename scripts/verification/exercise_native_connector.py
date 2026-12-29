"""Exercise C03-C guards on disposable copies. Emit aggregate CSV to stdout."""

import argparse, csv, re, shutil, sys, tempfile
from pathlib import Path
from statistics import mean
import pcbnew as k
from verify_native_connector_footprint import (
    N,
    P,
    ROOT,
    paths,
    raw,
    model,
    need,
    compare,
    unpack,
    records,
)
from check_connector_plots import fresh
from generate_private_connector_footprint import destination

PAD = re.compile(r'\(pad "([^"]+)" smd circle\n.*?\n\t\)', re.S)


def controls(out, ref):
    a, b = raw(out)
    compare("library", unpack(a), ref)
    compare("board", unpack(b, True), ref)
    fresh(out)


def fixtures(out, g, ref):
    mod, pcb = paths(out)
    src = mod.read_text()
    board = pcb.read_text()
    pads = {m[1]: m[0] for m in PAD.finditer(src)}
    need(len(pads) == 699, "pad syntax")
    p = pads["A3"]
    reserved = next(
        r["pad_number"]
        for r in records(g / "pad_geometry.csv")
        if r["electrical_restriction"] == "RESERVED_HOLD"
    )

    def change(s, t):
        return src.replace(s, t, 1)

    def site(x, y):
        return f"(at {x/1e6:.10g} {y/1e6:.10g})"

    def transform(sx, sy, dx=0, dy=0):
        def apply(m):
            x, y = ref[m[1]][:2]
            return m[0].replace(site(x, y), site(sx * x - dx, sy * y - dy))

        return PAD.sub(apply, src)

    geo = "library geometry"
    yield "missing", mod, change(p, ""), geo
    yield "duplicate", mod, change('pad "A3"', 'pad "A4"'), "duplicate ID"
    extra = p.replace('"A3"', '"A1"').replace("-28.5", "-30.3")
    extra = re.sub(
        r"\(uuid .*?\)", '(uuid "27dbb32a-88e1-4cd4-9924-9dff78cfbf67")', extra
    )
    yield "occupied void", mod, change(p, p + "\n\t" + extra), geo
    yield "swapped IDs", mod, src.replace('pad "A3"', 'pad "tmp"').replace(
        'pad "A4"', 'pad "A3"'
    ).replace('pad "tmp"', 'pad "A4"'), geo
    yield "mirror X", mod, transform(-1, 1), geo
    yield "mirror Y", mod, transform(1, -1), geo
    yield "rotate 180", mod, transform(-1, -1), geo
    yield "origin", pcb, board.replace("(at 100 75)", "(at 100 76)"), "placement"
    dx, dy = [round(mean(axis)) for axis in list(zip(*ref.values()))[:2]]
    yield "recenter on centroid", mod, transform(1, 1, dx, dy), geo
    yield "pitch", mod, change("(at -27.6 7.7)", "(at -27.5 7.7)"), geo
    yield "stagger", mod, change("(at -28.3 6.2)", "(at -28.5 6.2)"), geo
    yield "copper", mod, change("(size 0.5 0.5)", "(size 0.51 0.51)"), geo
    mask = "(solder_mask_margin 0.05)"
    small = "(solder_mask_margin 0.025)"
    yield "mask", mod, change(mask, small), geo
    yield "swap mask membership", mod, change(small, "TEMP").replace(
        mask, small, 1
    ).replace("TEMP", mask), geo
    yield "paste ratio", mod, change(
        "margin_ratio 0)", "margin_ratio 0.04)"
    ), "size or paste ratio"
    yield "paste absolute", mod, change("paste_margin 0)", "paste_margin 0.01)"), geo
    hole = p.replace("smd", "thru_hole").replace(
        '(layers "F.Cu" "F.Mask" "F.Paste")', '(drill 0.2)(layers "*.Cu" "*.Mask")'
    )
    yield "through hole", mod, change(p, hole), "technology"
    yield "net", pcb, board.replace(
        '(pad "A3" smd circle', '(pad "A3" smd circle (net "TEST")'
    ), "electrical net"
    for name, feature in [
        (
            "zone",
            '(zone (net "") (layer "F.Cu") (hatch edge 0.5) (polygon (pts (xy 1 1) (xy 2 1) (xy 2 2))))',
        ),
        ("trace", '(segment (start 1 1) (end 2 2) (width 0.1) (layer "F.Cu"))'),
        ("via", '(via (at 1 1) (size 0.5) (drill 0.2) (layers "F.Cu" "B.Cu"))'),
    ]:
        yield name, pcb, board.rstrip()[:-1] + feature + ")", "board feature"
    yield "reserved removed", mod, change(pads[reserved], ""), geo
    yield "wrong side", mod, change(
        '(layer "F.Cu")', '(layer "B.Cu")'
    ), "identity or side"
    table = out / "fp-lib-table"
    yield "global library substitution", table, table.read_text().replace(
        "\x24{KIPRJMOD}", "\x24{KICAD10_FOOTPRINT_DIR}"
    ), "project registration"
    yield "embedded drift", pcb, board.replace(
        "(at -28.5 7.7)", "(at -28.4 7.7)"
    ), "board geometry"
    yield "production path", None, None, "No repository output"
    yield "missing warning", mod, change("NOT FOR FABRICATION", ""), "warning"
    yield "mechanical feature", mod, change(
        p,
        '(fp_circle (center 0 0)(end 1 0)(stroke (width 0.1)(type solid))(fill no)(layer "Edge.Cuts"))\n\t'
        + p,
    ), "extra feature"
    flashes = out / "validation/native_flashes.csv"
    yield "stale flash ledger", flashes, flashes.read_text().replace(
        "500000", "510000", 1
    ), "stale evidence"
    manifest = g / "geometry_manifest.json"
    yield "modified manifest", manifest, manifest.read_text() + " ", "manifest"


def run(projects, g):
    need(k.GetBuildVersion().split("+")[0] == "10.0.9", "KiCad")
    ref = model(g)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["case", "mutation", "semantic_check", "result", "native_load"])
    errors = []
    for idx, out in enumerate(projects, 1):
        controls(out, ref)
        writer.writerow(
            [f"valid{idx}", "positive control", "all", "accepted", "see readback"]
        )
    out = projects[0]
    with tempfile.TemporaryDirectory(prefix="C03C isolated ") as tmp:
        copy = Path(tmp) / N
        need(not copy.resolve().is_relative_to(ROOT), "private only")
        shutil.copytree(out, copy)
        for i, (label, path, data, reason) in enumerate(fixtures(out, g, ref), 1):
            load = "N/A"
            if path:
                target = (
                    copy / path.relative_to(out)
                    if path.is_relative_to(out)
                    else copy / path.name
                )
                need(data != path.read_text(), "ineffective fixture " + label)
                target.write_text(data)
            try:
                if not path:
                    destination(ROOT / "hardware/kicad/libraries/footprints")
                elif path.parent == g:
                    model(copy)
                else:
                    controls(copy, ref)
            except ValueError as exc:
                verdict = (
                    "detected" if str(exc) == reason else "wrong guard " + str(exc)
                )
            else:
                verdict = "unexpected acceptance"
            if path in paths(out):
                try:
                    result = (
                        k.FootprintLoad(str(target.parent), P)
                        if path.suffix == ".kicad_mod"
                        else k.LoadBoard(str(target))
                    )
                    load = "loaded" if result else "rejected"
                except (OSError, RuntimeError):
                    load = "rejected"
            writer.writerow([f"{i:02d}", label, reason, verdict, load])
            if verdict != "detected":
                errors.append(label)
            if path:
                shutil.copyfile(path, target)
        need(i == 30 and not errors, str(errors))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--geometry", type=Path, required=True)
    p.add_argument("projects", type=Path, nargs="+")
    args = p.parse_args()
    run(args.projects, args.geometry)
