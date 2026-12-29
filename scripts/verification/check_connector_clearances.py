"""All-pairs nominal clearances and separate positive top-artwork study."""

from pathlib import Path
import sys, math, zipfile, tempfile
from itertools import combinations
from collections import Counter
from decimal import Decimal, localcontext

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "generation"))
from connector_geometry import A3_ZIP, archived, dump, inputs, need, records, table
from validate_connector_geometry import validate


def circles(rows):
    """Group by exact diameter sum before comparing irrational clearances."""
    groups = {k: {} for k in ("center", "copper", "mask", "paste")}
    near = {}
    density = Counter()
    values = [
        (
            p["pad_number"],
            int(p["x_local_nm"]),
            int(p["y_local_nm"]),
            [
                0,
                int(p["copper_diameter_nm"]),
                int(p["mask_opening_nm"]),
                int(p["paste_opening_nm"]),
            ],
        )
        for p in rows
    ]
    for (i, x, y, r), (j, u, v, s) in combinations(values, 2):
        d2 = (x - u) ** 2 + (y - v) ** 2
        for k, l in ((i, j), (j, i)):
            if k not in near or (d2, l) < near[k]:
                near[k] = (d2, l)
            if d2 <= 2000000**2:
                density[k] += 1
        for idx, (name, g) in enumerate(groups.items()):
            diam = r[idx] + s[idx]
            need(4 * d2 > diam**2, name + " overlap " + i + " " + j)
            if diam not in g or d2 < g[diam][0]:
                g[diam] = (d2, [(i, j)])
            elif d2 == g[diam][0]:
                g[diam][1].append((i, j))
    result = {}
    with localcontext() as ctx:
        ctx.prec = 40
        for name, g in groups.items():
            distance, pairs = min(
                (Decimal(d2).sqrt() - Decimal(diam) / 2, pairs)
                for diam, (d2, pairs) in g.items()
            )
            result[name] = dict(
                min_nm=str(distance), ties=len(pairs), example=pairs[0], pairs=pairs
            )
    return result, near, density


def polygon(prim, q):
    from gerbonara import graphic_primitives as gp
    from shapely import LineString, Point, Polygon

    if isinstance(prim, gp.Circle):
        return Point(prim.x, prim.y).buffer(prim.r, quad_segs=q)
    if isinstance(prim, gp.Line):
        return LineString([(prim.x1, prim.y1), (prim.x2, prim.y2)]).buffer(
            prim.width / 2, quad_segs=q
        )
    pts = []
    for a, b, (clock, c) in prim.to_arc_poly().segments:
        pts.append(a)
        if clock is None:
            continue
        rad = math.dist(a, c)
        s = -1 if clock else 1
        phi = math.atan2(a[1] - c[1], a[0] - c[0])
        da = s * (
            ((math.atan2(b[1] - c[1], b[0] - c[0]) - phi) * s) % math.tau or math.tau
        )
        count = math.ceil(abs(da) * 4 * q / math.tau)
        for i in range(1, count):
            t = phi + da * i / count
            pts.append((c[0] + rad * math.cos(t), c[1] + rad * math.sin(t)))
    return Polygon(pts)


def parts(g):
    if g.geom_type == "Polygon":
        if not g.is_empty:
            yield g
    elif hasattr(g, "geoms"):
        for item in g.geoms:
            yield from parts(item)


def artwork(primitives, rows, q, output=None):
    import shapely as sh
    from shapely.affinity import affine_transform

    # Reference envelope, clipped before union. All clear primitives are remote.
    window = sh.box(7.15, 60.565, 71.85, 82.565)
    geometries = []
    invalid = 0
    for obj in primitives:
        (l, b), (r, t) = obj.bounding_box()
        if r < 7.15 or t < 60.565 or l > 71.85 or b > 82.565:
            continue
        need(obj.polarity_dark, "Unhandled clear polarity within window")
        g = polygon(obj, q)
        if not g.is_valid:
            invalid += 1
            g = sh.make_valid(g)
        geometries.extend(parts(g.intersection(window)))
    union = sh.union_all(geometries)
    # Clip by spatial queries so only nearby polygons enter each aperture calculation.
    tree = sh.STRtree(geometries)
    exposed = []
    report = []
    for p in rows:
        point = sh.Point(float(p["x_reference_mm"]), float(p["y_reference_mm"]))
        ap = point.buffer(int(p["mask_opening_nm"]) / 2e6, quad_segs=q)
        local = sh.union_all([geometries[i] for i in tree.query(ap)])
        wet = ap.intersection(local)
        need(wet.area > 0, "No copper inside aperture")
        edge = ap.boundary.intersection(local).length
        exposed.append(wet)
        report.append(
            [
                p["pad_number"],
                wet.area,
                wet.area / ap.area,
                edge / ap.length,
                edge / wet.length,
                1 - edge / wet.length,
            ]
        )
    # Find the closest pair of exposed shapes, never a self-distance.
    idx = sh.STRtree(exposed)
    dist, i, j = min(
        (p.distance(exposed[j]), i, int(j))
        for i, p in enumerate(exposed)
        for j in idx.query(p, predicate="dwithin", distance=1.0)
        if i < j
    )
    if output:
        table(
            output / "exposed.csv",
            "id exposed_mm2 aperture_coverage aperture_edge_on_copper mask_boundary_fraction copper_boundary_fraction",
            [[r[0], *[f"{x:.9f}" for x in r[1:]]] for r in report],
        )
        # Store full union in its own file. Convert board mm to local H mm.
        local = affine_transform(union, [1, 0, 0, -1, -39.5, 71.565])
        (output / "board_union.wkb").write_bytes(
            sh.to_wkb(sh.normalize(local), byte_order=1)
        )
        # Display path is separately simplified by up to 1 um.
        commands = []
        for p in parts(local.simplify(0.001, preserve_topology=True)):
            for ring in (p.exterior, *p.interiors):
                commands.append(
                    "M" + " ".join(f"{x:.4f},{y:.4f}" for x, y in ring.coords) + "Z"
                )
        (output / "display_path.txt").write_text("".join(commands))
    return dict(
        quadrant_segments=q,
        repaired_paths=invalid,
        copper_window_mm2=round(union.area, 8),
        exposed_mm2=round(sum(r[1] for r in report), 8),
        min_exposed_gap_mm=round(dist, 8),
        closest_exposed=[rows[k]["pad_number"] for k in (i, j)],
        fully_covered=sum(r[3] > 0.99999999 for r in report),
        mean_mask_boundary_fraction=round(sum(r[4] for r in report) / len(rows), 8),
    )


def run(args):
    from gerbonara.rs274x import GerberFile

    validate(args)
    rows = records(args.out / "mechanical/connector/geometry/pad_geometry.csv")
    dest = args.out / "analysis"
    dest.mkdir(exist_ok=True)
    minima, near, density = circles(rows)
    coords = {
        r["pad_number"]: (int(r["x_local_nm"]), int(r["y_local_nm"])) for r in rows
    }
    dx = Counter()
    dy = Counter()
    stagger = Counter()
    from connector_geometry import ROWS

    for k, (x, y) in coords.items():
        i, j = ROWS.index(k[0]), int(k[1:])
        if (n := k[0] + str(j + 1)) in coords:
            dx[coords[n][0] - x] += 1
        if i < 10 and (n := ROWS[i + 1] + str(j)) in coords:
            stagger[coords[n][0] - x] += 1
            dy[coords[n][1] - y] += 1
    table(
        dest / "neighbors.csv",
        "id closest_id center_squared_nm2 others_within_2mm",
        [(k, near[k][1], near[k][0], density[k]) for k in coords],
    )
    dump(dest / "minimum_pairs.json", minima)
    bounds = [[min(v), max(v)] for v in zip(*coords.values())]
    aperture = sum(math.pi * (int(r["mask_opening_nm"]) / 2e6) ** 2 for r in rows)
    cu = len(rows) * math.pi / 16
    metrics = dict(
        pair_count=math.comb(len(rows), 2),
        center_bounds_nm=bounds,
        center_mean_nm=[sum(v) / len(rows) for v in zip(*coords.values())],
        dx_nm=dx,
        dy_nm=dy,
        vertical_neighbor_dx_nm=stagger,
        local_density_histogram=dict(Counter(density.values())),
        isolated=dict(
            copper_mm2=cu,
            exposed_mm2=cu,
            mask_mm2=aperture,
            paste_mm2=cu,
            coverage=cu / aperture,
            mask_boundary_fraction=0,
            copper_boundary_fraction=1,
        ),
        stencil=[
            dict(
                t_mm=t,
                wall_mm2=math.pi * 0.5 * t,
                ratio=0.5 / (4 * t),
                area_mm2=math.pi / 16,
            )
            for t in (0.127, 0.13)
        ],
    )
    with tempfile.TemporaryDirectory() as d, zipfile.ZipFile(args.a2 / "G.zip") as z:
        f = Path(d) / "l1_top.art"
        f.write_bytes(z.read(next(n for n in z.namelist() if n.endswith("l1_top.art"))))
        primitives = [o for t in GerberFile.open(f).objects for o in t.to_primitives()]
    metrics["convergence"] = artwork(primitives, rows, 64)
    metrics["artwork"] = artwork(primitives, rows, 128, dest)
    prior = archived(args.a3 / A3_ZIP, "region_samples.csv")
    need(
        len(prior) == 699
        and sum(int(p["positive_region_samples_of_360"]) == 360 for p in prior) == 235,
        "A3 region reference",
    )
    metrics["artwork"]["coverage"] = metrics["artwork"]["exposed_mm2"] / aperture
    import shapely as sh

    geom = sh.from_wkb((dest / "board_union.wkb").read_bytes())
    tree = sh.STRtree(list(geom.geoms))
    owner = {}
    for r in rows:
        pt = sh.Point(float(r["x_local_mm"]), float(r["y_local_mm"]))
        ids = tree.query(pt, predicate="within")
        need(len(ids) == 1, "Ambiguous copper component")
        owner[r["pad_number"]] = ids[0]
    shared = [(a, b) for a, b in minima["center"]["pairs"] if owner[a] == owner[b]]
    need(shared, "No shared reference copper detected")
    metrics["artwork"]["shared_example"] = shared[0]
    metrics["artwork"]["connected_copper_gap_nm"] = 0
    exposed = records(dest / "exposed.csv")
    full = {
        r["id"] for r in exposed if float(r["aperture_edge_on_copper"]) > 0.99999999
    }
    need(
        full
        == {r["J3"] for r in prior if int(r["positive_region_samples_of_360"]) == 360},
        "Full boundary mismatch",
    )
    metrics["artwork"]["edge_counts"] = dict(
        Counter(
            (
                "full"
                if r["id"] in full
                else ("partial" if float(r["aperture_edge_on_copper"]) else "none")
            )
            for r in exposed
        )
    )
    dump(dest / "metrics.json", metrics)
    print(metrics)
    print({k: (r["min_nm"], r["example"], r["ties"]) for k, r in minima.items()})


if __name__ == "__main__":
    run(inputs(__doc__))
