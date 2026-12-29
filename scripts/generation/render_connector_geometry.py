"""Render verified C03-B results to self-contained private inspection files."""

from pathlib import Path
import json
import re
from connector_geometry import (
    LANDMARKS,
    inputs,
    need,
    read,
    records,
    sha,
    SITES,
    VOID,
    check,
)


def collect(out):
    g = out / "mechanical/connector/geometry"
    a = out / "analysis"
    manifest = read(g / "geometry_manifest.json")
    for file, digest in manifest["files_sha256"].items():
        need(
            Path(file).name == file and sha(g / file) == digest, "Invalid model " + file
        )
    pads = records(g / "pad_geometry.csv")
    exposure = {p["id"]: p for p in records(a / "exposed.csv")}
    islands = {p["id"]: p for p in records(a / "model_comparison.csv")}
    errors = {
        p["id"]: p
        for p in records(a / "contact_errors.csv")
        if p["source"] == "ASCII_NV"
    }
    need(
        {p["pad_number"] for p in pads}
        == set(SITES) - VOID
        == errors.keys()
        == exposure.keys()
        == islands.keys(),
        "Unmatched ledgers",
    )
    model = []
    for p in pads:
        key = p["pad_number"]
        e = exposure[key]
        island = islands[key]
        need(
            p["manufacturer_contact_id"] in SITES
            and p["electrical_restriction"]
            in ("RESERVED_HOLD", "NO_CONNECTION_AUTHORIZED"),
            "Unexpected labels",
        )
        model.append(
            dict(
                k=key,
                mc=p["manufacturer_contact_id"],
                x=float(p["x_local_mm"]),
                y=float(p["y_local_mm"]),
                xn=int(p["x_local_nm"]),
                yn=int(p["y_local_nm"]),
                m=int(p["mask_opening_nm"]) / 1e6,
                cover=float(e["aperture_coverage"]),
                boundary=float(e["mask_boundary_fraction"]),
                region=float(island["region_area_fraction"]),
                group=int(island["window_island"]),
                edge=island["union_edge"],
                err=float(errors[key]["radial_nm"]),
                hold=p["electrical_restriction"],
            )
        )
    voids = [
        dict(k=v["id"], x=int(v["probe_x_nm"]) / 1e6, y=int(v["probe_y_nm"]) / 1e6)
        for v in records(g / "void_positions.csv")
    ]
    need(
        {v["k"] for v in voids} == VOID and len(model) == 699 and len(voids) == 16,
        "Site inventory",
    )
    matrices = read(g / "transformation_matrices.json")
    frames = {"H": [[1, 0, 0], [0, 1, 0], [0, 0, 1]]}
    for name in ["E", "D", "C", "F_local", "F_board", "G", "U"]:
        frames[name] = (
            matrices["H->U"]["forward"]
            if name == "U"
            else matrices[name + "->H"]["inverse"]
        )
        check(frames[name])
    layers = {}
    for layer, file in [("PATH", "display_path"), ("REGION", "region_path")]:
        path = (a / (file + ".txt")).read_text()
        need(re.fullmatch(r"[MZ0-9 .,\-]+", path), "Invalid overlay")
        layers[layer] = path
    return dict(PADS=model, VOIDS=voids, MARKS=LANDMARKS, FRAMES=frames, **layers)


def viewer(out, data):
    html = Path(__file__).with_name("connector_geometry.html").read_text()
    for key, value in data.items():
        content = (
            value
            if isinstance(value, str)
            else json.dumps(value, separators=(",", ":"), allow_nan=False).replace(
                "<", r"\u003c"
            )
        )
        html = html.replace("@@" + key + "@@", content)
    need("@@" not in html, "Unbound HTML template")
    (out / "ORION-X64-Connector-Geometry.html").write_text(html, encoding="utf8")


if __name__ == "__main__":
    root = inputs(__doc__, controlled=False).out
    data = collect(root)
    viewer(root, data)
