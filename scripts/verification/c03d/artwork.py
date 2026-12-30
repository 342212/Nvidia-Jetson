"""Independent Gerbonara replay of C03-D reference and inspection artwork."""

import math, sys, zipfile, shutil, subprocess, json
from pathlib import Path
from collections import Counter
import shapely as sh
from gerbonara import GerberFile
from gerbonara.graphic_objects import Flash, Region, Line
from gerbonara.apertures import CircleAperture
from physical import NAME, ROOT, check, read_native, without_uuid, rows, write, load, nm


def reference(out):
    return {
        r["id"]: tuple(
            int(r[k]) for k in "x_nm y_nm copper_nm mask_nm paste_nm".split()
        )
        for r in rows(out / "physical/reference.csv")
    }


def gc(p):
    return tuple(nm(str(a)) for a in p)


def board_xy(ref):
    return {(39500000 + x, 71565000 - y): k for k, (x, y, *_) in ref.items()}


def region(o, q):
    # Tessellate each arc at a bounded angular step. Retain keyhole cutouts.
    vertices = []
    for p, t, (cw, c) in o.iter_segments():
        vertices.append(p)
        if cw is None:
            continue
        x, y = c
        r = math.dist(p, c)
        alpha = math.atan2(p[1] - y, p[0] - x)
        beta = math.atan2(t[1] - y, t[0] - x)
        sign = -1 if cw else 1
        width = ((beta - alpha) * sign) % math.tau or math.tau
        steps = math.ceil(width * q * 4 / math.tau)
        for j in range(1, steps):
            a = alpha + sign * j * width / steps
            vertices.append((x + r * math.cos(a), y + r * math.sin(a)))
    return sh.Polygon(vertices).buffer(0)


def copper(objects, ref, q):
    # Restrict to features near J3. Include crossing traces even if endpoints are outside.
    window = sh.box(8.7, 63.4, 70.3, 79.3)
    polygons = []
    for o in objects:
        if isinstance(o, Region):
            if not window.intersects(sh.MultiPoint(o.outline).envelope) and not any(
                o.arc_centers
            ):
                continue
            poly = region(o, q)
        else:
            if isinstance(o, Flash):
                if not (7 < o.x < 72 and 60 < o.y < 83):
                    (x, y), (u, v) = o.bounding_box()
                    check(not window.intersects(sh.box(x, y, u, v)), "external flash")
                    continue
                path = sh.Point(o.x, o.y)
            else:
                check(isinstance(o, Line), "unhandled copper")
                path = sh.LineString([(o.x1, o.y1), (o.x2, o.y2)])
            check(isinstance(o.aperture, CircleAperture), "noncircular flash")
            if not sh.dwithin(path, window, o.aperture.diameter / 2):
                continue
            poly = path.buffer(o.aperture.diameter / 2, quad_segs=q)
        if window.intersects(poly):
            check(o.polarity_dark, "clear feature")
            polygons.append(poly.intersection(window))
    # Clip before union. Every mask disk lies strictly inside its query box,
    # so this leaves both its boundary classification and exposed area intact.
    # Index whole polygon bounds to retain crossing traces and enclosing fills.
    tree = sh.STRtree(sh.get_parts(polygons))
    span = max(site[3] for site in ref.values()) / 1e6
    result = {}
    for (x, y), k in board_xy(ref).items():
        cx, cy = x / 1e6, y / 1e6
        disk = sh.Point(cx, cy).buffer(ref[k][3] / 2e6, quad_segs=q)
        check(window.contains_properly(disk), "mask outside copper analysis window")
        box = sh.box(cx - span, cy - span, cx + span, cy + span)
        local = tree.geometries.take(tree.query(box))
        union = sh.union_all(sh.intersection(local, box))
        edge = disk.boundary
        label = (
            "full"
            if union.covers(edge)
            else "partial" if union.intersects(edge) else "none"
        )
        result[k] = (label, union.intersection(disk).area)
    return result


def nvidia(work, out):
    ref = reference(out)
    coords = board_xy(ref)
    with zipfile.ZipFile(work / "a2/G.zip") as z:
        check(
            not any("paste" in n.lower() and n.endswith(".art") for n in z.namelist()),
            "paste evidence changed",
        )
        for layer in ["masktop", "l1_top"]:
            path = work / f"a2/G/{layer}.art"
            (entry,) = [n for n in z.namelist() if Path(n).name == path.name]
            check(z.read(entry) == path.read_bytes(), "Gerber original")
            content = path.read_text("latin1")
            check(
                all(
                    s in content
                    for s in ["%FSLAX45Y45*%", "%MOMM*%", "%IPPOS*%", "%LPD*%"]
                )
                and "%LPC" not in content,
                "RS274X polarity",
            )
            objects = GerberFile.open(path).objects
            hits = Counter()
            smaller = Counter()
            for o in objects:
                if (
                    layer == "masktop"
                    and isinstance(o, Region)
                    and len(o.outline) == 2
                    and o.outline[0] == o.outline[1]
                    and o.arc_centers[0]
                ):
                    c = o.arc_centers[0][1]
                    # Gerbonara reconstructs absolute centers by adding binary floats.
                    # Restore the declared five decimal coordinate grid.
                    center = gc([round(v, 5) for v in c])
                    if center in coords:
                        r = ref[coords[center]][3]
                        delta = [a - b for a, b in zip(gc(o.outline[0]), center)]
                        check(
                            4 * sum(t * t for t in delta) == r * r and o.polarity_dark,
                            "mask region",
                        )
                        hits[center] += 1
                if (
                    layer == "l1_top"
                    and isinstance(o, Flash)
                    and gc((o.x, o.y)) in coords
                ):
                    check(
                        isinstance(o.aperture, CircleAperture)
                        and o.aperture.diameter in (0.5, 0.25)
                        and o.polarity_dark,
                        "copper flash",
                    )
                    (hits if o.aperture.diameter == 0.5 else smaller)[
                        gc((o.x, o.y))
                    ] += 1
            if layer == "l1_top":
                print(
                    "Additional concentric 250 um flashes",
                    len(smaller),
                    sum(smaller.values()),
                    flush=True,
                )
            check(hits == Counter(coords.keys()), "A05 " + layer + " " + str(len(hits)))
    last = None
    for q in [64, 192]:
        ans = copper(objects, ref, q)
        labels = {k: v[0] for k, v in ans.items()}
        print(
            q,
            Counter((ref[k][3], v) for k, v in labels.items()),
            sum(v[1] for v in ans.values()),
            flush=True,
        )
        check(last is None or last == labels, "edge classification changed")
        last = labels
    write(out / "edge.csv", "id edge exposed_mm2", ((k, *v) for k, v in ans.items()))


LAYERS = {"Cu": "Copper,L1,Top", "Mask": "Soldermask,Top", "Paste": "Paste,Top"}


def decode(path, layer, ref, web=False):
    text = path.read_text()
    pol = "Negative" if layer == "Mask" else "Positive"
    for token in [
        "%FSLAX46Y46*%",
        "%MOMM*%",
        "%TF.SameCoordinates,Original*%",
        "%TF.FileFunction," + LAYERS[layer] + "*%",
        "%TF.FilePolarity," + pol + "*%",
    ]:
        check(token in text, "X2 header")
    objects = GerberFile.open(path).objects
    check(
        len(objects) == 699 and all(o.polarity_dark for o in objects),
        "native primitives",
    )
    coords = {(x + 100000000, -y - 75000000): k for k, (x, y, *_) in ref.items()}
    if not web:
        hits = {}
        for o in objects:
            check(
                isinstance(o, Flash)
                and isinstance(o.aperture, CircleAperture)
                and not o.aperture.hole_dia,
                "shape",
            )
            k = coords.get(gc((o.x, o.y)))
            check(k and k not in hits, "plot center")
            hits[k] = nm(str(o.aperture.diameter))
        return hits
    check(
        all(isinstance(o, Region) and not any(o.arc_centers) for o in objects),
        "web path",
    )
    parts = [sh.Polygon([gc(x) for x in o.outline]) for o in objects]
    check(
        all(p.is_valid for p in parts)
        and len(sh.get_parts(sh.union_all(parts))) == 699,
        "opening merge",
    )
    idx = sh.STRtree(parts)
    result = []
    for pt, k in coords.items():
        site = sh.Point(pt)
        (i,) = idx.query(site, predicate="within")
        p = parts[i]
        gap = min(
            p.distance(parts[j])
            for j in idx.query(p, predicate="dwithin", distance=1000000)
            if j != i
        )
        result.append(
            [
                k,
                int(i),
                ref[k][3],
                p.area / 1e12,
                2 * math.sqrt(p.area / math.pi),
                site.distance(p.centroid),
                site.distance(p.boundary),
                sh.hausdorff_distance(site, p),
                gap,
            ]
        )
    check(len({r[1] for r in result}) == 699, "coverage")
    return result


def check_flashes(sites, ref, layer):
    j = {"Cu": 2, "Mask": 3, "Paste": 4}[layer]
    check(sites == {k: p[j] for k, p in ref.items()}, "plot diameter")


def plots(out, dest):
    ref = reference(out)
    original = out / "original" / NAME
    check(
        subprocess.check_output(["kicad-cli", "version"], text=True).strip()
        == "10.0.9",
        "KiCad version",
    )
    dest.mkdir()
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
        base = dest / mode
        project = out / "GUI Test" / NAME if mode == "saved" else original
        if mode == "saved":
            check(
                without_uuid(list(read_native(original)))
                == without_uuid(list(read_native(project))),
                "saved geometry",
            )
        board = base / (NAME + ".kicad_pcb")
        shutil.copytree(
            project,
            base,
            ignore=shutil.ignore_patterns(
                "drawings", "validation", "evidence", ".history", "*.lck"
            ),
        )
        s = board.read_text()
        defaults = {
            "inherited": "(pad_to_mask_clearance 0.08)(pad_to_paste_clearance -0.02)(pad_to_paste_clearance_ratio 0.04)",
            "no_distance": "(pad_to_mask_clearance 0)(pad_to_paste_clearance -0.02)",
            "no_ratio": "(pad_to_mask_clearance 0)(pad_to_paste_clearance_ratio 0.04)",
            "no_mask": "(pad_to_mask_clearance 0.08)",
            "web100": "(pad_to_mask_clearance 0)(solder_mask_min_width 0.1)",
            "web350": "(pad_to_mask_clearance 0)(solder_mask_min_width 0.35)",
        }
        if mode in defaults:
            s = s.replace("(pad_to_mask_clearance 0)", defaults[mode])
            for key, field in [
                ("no_distance", "solder_paste_margin"),
                ("no_ratio", "solder_paste_margin_ratio"),
                ("no_mask", "solder_mask_margin"),
            ]:
                if key == mode:
                    import re

                    s, count = re.subn(r"\(" + field + r" [^()]+\)", "", s)
                    check(count == 699, "fixture")
            board.write_text(s)
        subprocess.run(
            [
                "kicad-cli",
                "pcb",
                "export",
                "gerbers",
                "--precision",
                "6",
                "--no-protel-ext",
                "-l",
                "F.Cu,F.Mask,F.Paste",
                "-o",
                str(base / "art") + "/",
                str(board),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        for layer in LAYERS:
            path = base / "art" / (NAME + "-F_" + layer + ".gbr")
            web = mode.startswith("web") and layer == "Mask"
            hits = decode(path, layer, ref, web)
            if web:
                write(
                    dest / (mode + ".csv"),
                    "id component nominal_nm area_mm2 equivalent_nm shift_nm inner_nm outer_nm gap_nm",
                    hits,
                )
                print(
                    mode,
                    min(t[-1] for t in hits),
                    sum(t[3] for t in hits),
                    max(t[5] for t in hits),
                )
            elif mode in ["no_ratio", "no_distance"] and layer == "Paste":
                check(
                    set(hits.values()) == {540000 if mode == "no_ratio" else 460000},
                    "paste fixture",
                )
            elif mode == "no_mask" and layer == "Mask":
                check(set(hits.values()) == {660000}, "mask fixture")
            else:
                check_flashes(hits, ref, layer)
        print(mode, "ok", flush=True)


if __name__ == "__main__":
    work, out = map(lambda p: Path(p).resolve(), sys.argv[1:3])
    check(not out.is_relative_to(ROOT), "private only")
    if sys.argv[3] == "nvidia":
        nvidia(work, out)
    else:
        plots(out, out / sys.argv[3])
