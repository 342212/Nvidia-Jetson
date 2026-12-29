"""Construct the isolated C03-B mathematical model. Never writes native CAD."""

from collections import Counter
from itertools import accumulate
import io
import zipfile
from connector_geometry import (
    A2_ZIP,
    A3_ZIP,
    DOC,
    LANDMARKS,
    PADS,
    ROWS,
    SITES,
    VOID,
    WARNING,
    apply,
    archived,
    dump,
    frames,
    inputs,
    mm,
    need,
    nm,
    sha,
    table,
)


def position(record):
    return nm(record["X_mm"]), nm(record["Y_mm"])


def build(args):
    out = args.out / "mechanical/connector/geometry"
    out.mkdir(parents=True, exist_ok=True)
    need(not any(out.iterdir()), "Use a fresh private output directory")
    source = archived(args.a2 / A2_ZIP, "C03A2_contact_comparison.csv")
    ref = {p["J3"]: p for p in source}
    need(len(source) == 699 and set(ref) == set(SITES) - VOID, "Ledger occupancy")
    with zipfile.ZipFile(args.a2 / "A.zip") as z, z.open(z.namelist()[0]) as f:
        placements = [
            s.split("!")
            for s in io.TextIOWrapper(f, encoding="latin1")
            if s.startswith("S!PACKAGE!") and s.split("!", 4)[3] == "J3"
        ]
    need(
        len(placements) == 1 and placements[0][4:6] == ["NO", "0.000"], "J3 orientation"
    )
    origin = tuple(map(nm, placements[0][6:8]))
    # Use two complete rows as witnesses. Record break indices, not guessed periodicity.
    starts = []
    breaks = []
    pitch = {nm("0.90"), nm("1.30")}
    for r in "CD":
        xs = [position(ref[r + str(j)])[0] for j in range(1, 66)]
        dx = [b - a for a, b in zip(xs, xs[1:])]
        need(set(dx) == pitch, "Unsupported pitch")
        starts.append(xs[0])
        breaks.append([i for i, d in enumerate(dx, 1) if d == max(pitch)])
    need(starts[1] - starts[0] == nm("0.20"), "Stagger disagrees with drawing")
    y0 = position(ref["A3"])[1]
    step = position(ref["B3"])[1] - y0
    need(step == nm("1.50"), "Incorrect row pitch")
    coords = {}
    for i, r in enumerate(ROWS):
        p = i % 2
        xs = accumulate(
            (max(pitch) if j in breaks[p] else min(pitch) for j in range(1, 65)),
            initial=starts[p],
        )
        for j, x in enumerate(xs, 1):
            k = r + str(j)
            coords[k] = (x, y0 + i * step)
            if k in ref:
                need(coords[k] == position(ref[k]), "Row rule fails " + k)
    occupied = [coords[k] for k in ref]
    center = tuple((max(v) + min(v)) // 2 for v in zip(*occupied))
    systems, maps = frames(origin, coords["L3"], center)
    dump(
        out / "geometry_parameters.json",
        dict(
            task="C03-B",
            status=WARNING,
            variant="P3737 A05 J3 C8",
            rows=ROWS,
            columns=65,
            board_origin_of_local_nm=origin,
            array_center_board_nm=center,
            reference_grid_nm=1000,
            row_step_nm=step,
            first_row_board_y_nm=y0,
            template_rows="CD",
            wide_after_column_by_zero_based_row_parity=breaks,
            starts_board_x_nm=starts,
            horizontal_steps_nm=sorted(pitch),
            terminal_count=699,
            void_policy="index probes extrapolated from full rows, no lands or holes",
        ),
    )
    dump(out / "coordinate_systems.json", systems)
    dump(out / "transformation_matrices.json", maps)
    pads = []
    layers = []
    numbers = []
    voids = []
    landmarks = []
    exceptions = []
    coverage = {
        r["J3"]: int(r["positive_region_samples_of_360"])
        for r in archived(args.a3 / A3_ZIP, "region_samples.csv")
    }
    for k, (x, y) in coords.items():
        i, j = ROWS.index(k[0]), int(k[1:])
        u, v = apply(maps["E->H"]["forward"], (x, y))
        if k in VOID:
            voids.append((k, i, j - 1, 10 - i, j - 1, u, v, "PROBE_ONLY"))
            continue
        p = ref[k]
        m = ROWS[10 - i] + str(j)
        need(m == p["Molex_carrier"], "Mapping " + k)
        mask = nm(p["Mask_NV_mm"])
        need(
            mask == nm(p["Mask_ODB_mm"]) == nm(p["Mask_RS274X_mm"]),
            "Mask disagreement " + k,
        )
        expansion = (mask - 500000) // 2
        hold = (
            "RESERVED_HOLD"
            if p["classification"] == "RESERVED_HOLD"
            else "NO_CONNECTION_AUTHORIZED"
        )
        pads.append(
            (
                k,
                k,
                m,
                k[0],
                j,
                u,
                v,
                mm(u),
                mm(v),
                mm(x),
                mm(y),
                "circle",
                500000,
                mask,
                500000,
                expansion,
                0,
                0,
                "front",
                p["padstack"],
                "C03-A2/J3/" + k,
                "REFERENCE_ONLY",
                hold,
                "HOLD",
            )
        )
        for name, diam, rad, role in [
            ("F.Cu", 500000, 0, "positive_land"),
            ("F.Mask", mask, expansion, "opening_not_material"),
            ("F.Paste", 500000, 0, "stencil_opening"),
        ]:
            layers.append((k, name, "circle", diam, rad, role))
        numbers.append((k, k, m, j - 1, i, j - 1, 10 - i))
        if k in LANDMARKS:
            landmarks.append((k, m, x, y, u, v))
        if mask != 600000:
            exceptions.append((k, "REDUCED_MASK", "preserve exported opening"))
        if coverage[k]:
            exceptions.append(
                (
                    k,
                    "FULL_REGION" if coverage[k] == 360 else "PARTIAL_REGION",
                    "board context only",
                )
            )
    need(Counter(r[13] for r in pads) == {600000: 456, 550000: 243}, "Mask counts")
    table(out / "pad_geometry.csv", PADS, pads)
    table(
        out / "pad_layers.csv",
        "pad_number layer shape diameter_nm radial_margin_nm polarity",
        layers,
    )
    table(
        out / "pad_number_mapping.csv",
        "pad_number nvidia_id molex_id ax ay bx by",
        numbers,
    )
    table(
        out / "void_positions.csv", "id ay ax by bx probe_x_nm probe_y_nm status", voids
    )
    table(
        out / "orientation_landmarks.csv",
        "nvidia_id molex_id board_x_nm board_y_nm local_x_nm local_y_nm",
        landmarks,
    )
    table(
        out / "geometry_exceptions.csv", "pad_number exception disposition", exceptions
    )
    for name in ["README.md", "pad.schema.json"]:
        (out / name).write_bytes((DOC / name).read_bytes())
    dump(
        out / "geometry_manifest.json",
        dict(
            version=1,
            status=WARNING,
            source_sha256=args.sources,
            files_sha256={p.name: sha(p) for p in sorted(out.iterdir())},
        ),
    )
    print(
        f"Built {len(pads)} isolated pads, {len(layers)} layer records, {len(voids)} void probes"
    )


if __name__ == "__main__":
    build(inputs(__doc__))
