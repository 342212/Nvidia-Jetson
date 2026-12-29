"""Measure nonzero-web mask polygons from C03-C's isolated stress cases."""

import re, argparse, math
from pathlib import Path
import shapely as sh
from connector_geometry import read, records, dump, need, ROOT


def inspect(path, pads):
    s = path.read_text()
    need(
        "%FSLAX46Y46*%" in s
        and "%MOMM*%" in s
        and "%TF.FilePolarity,Negative*%" in s
        and "%LPC" not in s
        and "D03*" not in s,
        "web format",
    )
    polys = []
    for body in re.findall(r"G36\*(.*?)G37\*", s, re.S):
        pts = []
        for line in body.splitlines():
            if line in ("", "G01*"):
                continue
            m = re.fullmatch(r"X(-?\d+)Y(-?\d+)D0([12])\*", line)
            need(m and (m[3] == "2") == (not pts), "unrecognized contour")
            pts.append((int(m[1]) - 100000000, -int(m[2]) - 75000000))
        poly = sh.Polygon(pts)
        need(poly.is_valid, "invalid web polygon")
        polys.append(poly)
    union = sh.union_all(polys)
    parts = sh.get_parts(union)
    idx = sh.STRtree(parts)
    hits = []
    for p in pads:
        center = sh.Point(int(p["x_nm"]), int(p["y_nm"]))
        (hit,) = idx.query(center, predicate="within")
        hits.append(int(hit))
    need(len(set(hits)) == len(parts) == len(pads) == 699, "merged or missing site")
    groups = {}
    for row, i in zip(pads, hits):
        point = sh.Point(int(row["x_nm"]), int(row["y_nm"]))
        part = parts[i]
        d = int(row["mask_nm"])
        samples = groups.setdefault(d, [])
        samples.append(
            dict(
                area_mm2=part.area / 1e12,
                equivalent_diameter_nm=2 * math.sqrt(part.area / math.pi),
                centroid_shift_nm=point.distance(part.centroid),
                inner_radius_nm=point.distance(part.boundary),
                outer_radius_nm=float(sh.hausdorff_distance(point, part)),
            )
        )
    population = {}
    for d, sites in groups.items():
        population[d] = dict(
            count=len(sites),
            nominal_area_mm2=math.pi * (d / 2e6) ** 2,
            ranges={
                key: [min(r[key] for r in sites), max(r[key] for r in sites)]
                for key in sites[0]
            },
        )
    clearance = min(
        parts[i].distance(parts[j])
        for i, g in enumerate(parts)
        for j in idx.query(g, predicate="dwithin", distance=1e6)
        if i < j
    )
    return dict(
        contours=len(polys),
        by_nominal_diameter_nm=population,
        connected_openings=len(parts),
        covered_centers=len(hits),
        centers_sharing_opening=len(hits) - len(set(hits)),
        minimum_separate_web_nm=round(clearance, 3),
        total_open_area_mm2=union.area / 1e12,
        exact_circles=False,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project", required=True, type=Path)
    p.add_argument("--scratch", required=True, type=Path)
    args = p.parse_args()
    v = args.project.resolve() / "validation"
    need(not v.is_relative_to(ROOT), "private only")
    pads = records(v / "native_flashes.csv")
    result = {}
    for case in read(v / "margin_tests.json"):
        if case["Mask"].get("needs_polygon_check"):
            (path,) = (args.scratch / case["name"] / "plots").glob("*Mask.gbr")
            result[case["name"]] = inspect(path, pads)
    dump(v / "web_polygons.json", result)
    print(result)
