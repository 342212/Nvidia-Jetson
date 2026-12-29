"""C03-A only. Read DG 1.81 and the local corrected register. Emit aggregate evidence."""
import argparse
import contextlib
import sys
import hashlib
import io
import json
from pathlib import Path
import sqlite3

import fitz
import openpyxl

ROWS = "ABCDEFGHJKL"
VOID = {r + str(c) for r in "ABKL" for c in (1, 2, 64, 65)}
DG = "ec8bdadfe7a534cfe7e8eb0cd3a4cf0a103a7df5f5b09b40a2e553c4fa7726a0"
PIN = "c544f3a26dfaa51cf0fe6e88b5080eeb7967f7c2c11da1d274ced97f247e2682"


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def occupancy(path, database):
    check(hashlib.sha256(path.read_bytes()).hexdigest() == DG, "DG revision")
    printed = {}
    with fitz.open(path) as pdf:
        for page in (18, 19, 20):
            for table in pdf[page].find_tables().tables:
                header, *lines = table.extract()
                if header[-1] not in ("F", "L"):
                    continue
                for line in lines:
                    if line[0] is None:  # Wrapped L53 and J62 notes, no new index.
                        continue
                    for letter, cell in zip(header, line, strict=True):
                        if letter and letter in ROWS:
                            pos = letter + str(int(line[0]))
                            check(pos not in printed, "Repeated DG position")
                            printed[pos] = bool((cell or "").strip())
        raw = pdf.embfile_get("Jetson_AGX_Orin_Series_Pin_Descriptions.nvxlsx")
    check(hashlib.sha256(raw).hexdigest() == PIN, "PIN revision")
    book = openpyxl.load_workbook(io.BytesIO(raw), data_only=True)
    header, *lines = book["Jetson_AGX_Orin_Pin_Matrix"].values
    check("".join(header[1:]) == ROWS and len(lines) == 65, "Matrix headers")
    matrix = {letter + str(line[0]): bool(cell) for line in lines
              for letter, cell in zip(header[1:], line[1:], strict=True)}
    check(printed == matrix and len(printed) == 715, "DG/PIN occupancy")
    check({p for p, present in matrix.items() if not present} == VOID, "Void set")
    occupied = {p for p, present in printed.items() if present}
    pins = [line[2] for line in list(book["Jetson_AGX_Orin_DG"].values)[1:]]
    with sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True) as db:
        rows = db.execute("SELECT connector_position,reserved_status FROM contact_registry").fetchall()
    check(len(rows) == len(pins) == len(occupied) == 699, "Population")
    check(occupied == set(pins) == {row[0] for row in rows}, "Registry")
    return occupied, sum(status == "RESERVED" for _, status in rows)


def transform(occupied):
    # Independent DG Figure 3-2 callouts, normalized to the logical grid.
    carrier = {"L3": (2, 0), "L63": (62, 0), "A3": (2, 10), "A63": (62, 10)}
    points = {p: (int(p[1:])-1, ROWS.index(p[0])) for p in occupied}
    results = {}
    for name, (a, b, c, d), (tx, ty) in (
            ("identity", (1, 0, 0, 1), (0, 0)),
            ("flip_x", (-1, 0, 0, 1), (64, 0)),
            ("flip_y", (1, 0, 0, -1), (0, 10)),
            ("rotate_180", (-1, 0, 0, -1), (64, 10)),
            ("rotate_90_cw", (0, -1, 1, 0), (10, 0)),
            ("rotate_270_cw", (0, 1, -1, 0), (0, 64)),
            ("transpose", (0, 1, 1, 0), (0, 0)),
            ("anti_transpose", (0, -1, -1, 0), (10, 64))):
        mapped = {p: (a*x+b*y+tx, c*x+d*y+ty) for p, (x, y) in points.items()}
        check(len(set(mapped.values())) == 699, "Collision")
        results[name] = dict(matrix=[[a, b], [c, d]], translation=[tx, ty],
                             preserves_occupied_set=set(mapped.values()) == set(points.values()),
                             dg_callout_matches=sum(mapped[k] == v for k, v in carrier.items()))
    check([k for k, r in results.items() if r["dg_callout_matches"] == 4] == ["flip_y"],
          "Figure correspondence")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("guide", type=Path)
    parser.add_argument("database", type=Path)
    args = parser.parse_args()
    with contextlib.redirect_stdout(sys.stderr):
        positions, reserved = occupancy(args.guide, args.database)
    print(json.dumps(dict(scope="DG Fig 3-2 module to upright carrier drawing, index units only",
                          dg_sha256=DG, pin_sha256=PIN, cells=715, occupied=len(positions),
                          reserved_included=reserved, voids=sorted(VOID), occupancy_mismatches=0,
                          transforms=transform(positions), independent_landmarks=4,
                          additional_predictions=4, manufacturer_checked=False,
                          reference_layout_checked=False, pcb_transform="INSUFFICIENT_EVIDENCE",
                          footprint_authorized=False), indent=2))
