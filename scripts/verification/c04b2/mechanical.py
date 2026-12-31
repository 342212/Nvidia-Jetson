"""Conditional fixture resultants, statics and integer micrometre screens."""

from fractions import Fraction as Q
import os, json, csv
from pathlib import Path
from .source import register, guard, digest

table = register()


def force(action, kind="moving average"):
    guard(kind == "moving average", "no preload or peak conversion")
    guard(action in ["mate", "unmate"], "no axial normal-force sum")
    r = table["FM" if action == "mate" else "FU"]
    guard(r["units"] == "N/pin", "normalization")
    return 699 * Q(r["maximum" if action == "mate" else "minimum"])


def reactions(f, x, y, twist):
    # Nonnegative vertical reactions only. Unknown support compliance leaves one DOF.
    a, b = Q(str(x)) / 79, Q(str(y)) / 92
    guard(f >= 0 and 0 <= a <= 1 and 0 <= b <= 1, "resultant outside supports")
    low = max(0, a + b - 1)
    high = min(a, b)
    q = {"lower": low, "separable": a * b, "upper": high}[twist]
    # MEC17,14,15,16 respectively
    out = [f * (1 - a - b + q), f * (a - q), f * (b - q), f * q]
    guard(
        min(out) >= 0
        and sum(out) == f
        and out[1] + out[3] == f * a
        and out[2] + out[3] == f * b,
        "equilibrium",
    )
    return out


def screen(band="direct support recommendation", compliance=None):
    guard(band == "direct support recommendation", "no engagement window")
    guard(compliance is None, "unknown compliance")
    lo, hi = 8000 - 150, 8000 + 150
    b = (3800, 4200)
    s = (4070, 4330)
    sums = [i + j for i in b for j in s]
    return dict(
        low=min(sums),
        nominal=8200,
        high=max(sums),
        margins=[min(sums) - lo, hi - max(sums)],
        exact_spacer=[lo - min(b), hi - max(b)],
        required_nominal=[lo - min(b) + 130, hi - max(b) - 130],
    )


def run(o, b):
    src = b / "evidence/interval.json"
    guard(
        digest(src)
        == "0a999f18ba8e0734bb047103a1e729cef532de628ec161df92fa46e1c9cebf6c",
        "stack provenance",
    )
    audit = json.loads(src.read_text())
    guard(all(audit[k] == v for k, v in screen().items()), "support disagreement")
    native = json.loads((o / "native_load.json").read_text())
    rows = []
    for case in ["J3", "area_midpoint", "land_centroid"]:
        x, y = native[case]
        for label, f in [
            ("mate_mean_ceiling", force("mate")),
            ("unmate_mean_floor", force("unmate")),
            ("what_if_100N", Q(100)),
            ("what_if_200N", Q(200)),
        ]:
            for choice in ["lower", "separable", "upper"]:
                u = reactions(f, x, y, choice)
                # Positive downward load magnitude. Reverse signs for tensile removal fixture.
                mx = -f * (Q(str(y)) - 46) / 1000
                my = f * (Q(str(x)) - Q("39.5")) / 1000
                rows.append(
                    [
                        case,
                        x,
                        y,
                        label,
                        f,
                        mx,
                        my,
                        choice,
                        *u,
                        u[0] + u[1],
                        u[2] + u[3],
                        "SCENARIO_ONLY",
                    ]
                )
    with (o / "ORION-X64-C04B2-Force-Analysis.csv").open("w") as file:
        writer = csv.writer(file)
        writer.writerow(
            "point x_B_mm y_B_mm comparison F_magnitude_N Mx_down_Nm My_down_Nm q_case MEC17_N MEC14_N MEC15_N MEC16_N lower_pair_N upper_pair_N status".split()
        )
        writer.writerows(
            [
                [format(float(v), ".12g") if isinstance(v, Q) else v for v in r]
                for r in rows
            ]
        )
    (o / "mechanical.json").write_text(
        json.dumps(
            dict(
                screen_um=screen(),
                rows=len(rows),
                mate_avg_max_N=float(force("mate")),
                unmate_avg_min_N=float(force("unmate")),
                preload=None,
                travel=None,
            ),
            indent=1,
        )
    )


if __name__ == "__main__":
    run(Path(os.environ["O"]), Path(os.environ["B"]))
