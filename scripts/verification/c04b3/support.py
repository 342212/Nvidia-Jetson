"""Conditional axial support budget in integer micrometres. No force model."""

from pathlib import Path
import os, json, itertools, csv


def solve(
    bottom=4000,
    bottom_tol=200,
    support=4200,
    support_tol=130,
    other=0,
    target=8000,
    band=150,
):
    if min(bottom_tol, support_tol, other, band) < 0:
        raise ValueError("Negative uncertainty")
    low, high = target - band, target + band
    b0, b1 = bottom - bottom_tol, bottom + bottom_tol
    corners = [
        b + s + e
        for b, s, e in itertools.product(
            (b0, b1), (support - support_tol, support + support_tol), (-other, other)
        )
    ]
    exact = [low - b0 + other, high - b1 - other]
    fixed = [exact[0] + support_tol, exact[1] - support_tol]
    delta = low - min(corners), high - max(corners)
    return dict(
        demand=[min(corners), max(corners)],
        band=[low, high],
        fixed_exact=exact,
        fixed_nominal=fixed,
        feasible=fixed[0] <= support <= fixed[1],
        fixed_solution_exists=fixed[0] <= fixed[1],
        nominal_bias=bottom + support - target,
        upper_excess=max(0, -delta[1]),
        lower_deficit=max(0, delta[0]),
        recentered_bidirectional_minimum_each=max(
            0, bottom_tol + support_tol + other - band
        ),
        correction_to_center=[target - max(corners), target - min(corners)],
        direct_datum_remaining=band - support_tol - other,
    )


def selection(b_tol=200, residual=0, target=8000, b=4000, band=150, pitch=0):
    # residual includes all errors after sorting or locking. End stops counted as settings.
    if min(b_tol, residual, pitch, band) < 0 or residual > band:
        raise ValueError("No guaranteed setting")
    margin = band - residual
    reach = max(0, b_tol - margin)
    mid = target - b
    if pitch > 2 * margin:
        raise ValueError("Dead zone between settings")
    intervals = (2 * reach + pitch - 1) // pitch if pitch else None
    return dict(
        center_span=[mid - b_tol, mid + b_tol],
        minimum_span=[mid - reach, mid + reach],
        minimum_range=2 * reach,
        pitch_limit=2 * margin,
        grid_count=intervals + 1 if intervals is not None else None,
        grid_span=intervals * pitch if intervals is not None else None,
    )


def run():
    out = Path(os.environ["O"])
    base = solve()
    assert (
        base["demand"] == [7870, 8530]
        and not solve(support_tol=0)["fixed_solution_exists"]
    )
    retained = json.loads(
        (Path(os.environ["B"]) / "evidence/interval.json").read_text()
    )
    assert sorted({sum(v[:3]) for v in retained["corners"]}) == sorted(
        {
            a + b + c
            for a, b, c in itertools.product((3900, 4100), (-100, 100), (4070, 4330))
        }
    )
    assert base["demand"] == [retained["low"], retained["high"]]
    data = dict(
        units="um",
        base=base,
        selection=[
            dict(residual=u, **selection(residual=u))
            for u in (0, 10, 20, 50, 100, 130, 150)
        ],
        conditional_grid=selection(residual=130, pitch=40),
        sensitivity=[dict(extra=u, **solve(other=u)) for u in (0, 10, 20, 50, 100)],
        measured_bands={b: [7850 - b, 8150 - b] for b in range(3800, 4201, 10)},
        elastic_limits=None,
    )
    (out / "budget.json").write_text(json.dumps(data, indent=1))
    rows = [
        [
            "A",
            "Tighten support",
            "Infeasible alone",
            "Even perfect support needs >=4.05 and <=3.95",
            "Recenter by -0.20 and remove >=0.18 total half-width",
            "No support tolerance can offset B alone",
            "Tighter machining and gauging",
            "No selective assembly assumed",
            "Overconstraint or loss of seating",
            "Installed bottom-stack limits and capability",
        ],
        [
            "B",
            "Change reference datum",
            "Conditional",
            "Direct datum 8.00 +/-0.15 total",
            "If support +/-0.13 only 0.02 remains",
            "Residual datum, flatness and thermal error",
            "Machine and inspect common reference faces",
            "Isolate cover variation without bypassing required bearing",
            "Competing hard stops or board bending",
            "Approved load path, coplanarity and accessible datums",
        ],
        [
            "C",
            "Select shims after measuring B",
            "Conditional",
            "Pitch <=2(0.15-u) for residual u",
            "Reach 3.95-u through 4.05+u at minimum, or 3.80 to 4.20 for nominal targeting",
            "At u=0.13 pitch <=0.04, no other error budget at limit",
            "Grade sets and record metrology",
            "Use shorter base for additive-only shims, serialize matched sets",
            "Wrong bin, migration or tilt",
            "Actual B per station, retention and uncertainty study",
        ],
        [
            "D",
            "Adjust support",
            "Conditional",
            "Setting and lock error plus other residual <=0.15",
            "0.10+2u minimum usable range or 0.40 for nominal B compensation",
            "Existing full stack needs -0.53 to +0.13 correction for exact centering",
            "Calibrate usable travel and lock shift",
            "Gauge all stations together under representative load",
            "Drift, lock shift or skew",
            "Access, repeatability and load-cycle data",
        ],
        [
            "E",
            "Compliant support",
            "Unqualified",
            "Dimensional mismatch only",
            "Original high end needs 0.38 relief, recentered +/-0.18 at least to enter band",
            "No guaranteed usable travel",
            "Characterize force versus displacement over life",
            "Verify engagement at both extremes",
            "Overload, creep or disengagement",
            "Qualified stiffness, preload, stroke, fatigue and joint limits",
        ],
        [
            "F",
            "Revise mounting architecture",
            "Conditional",
            "Reduce independent stack spread from 0.66 to <=0.30 and center it",
            "Remove >=0.36 spread before other uncertainties",
            "At +/-0.13 support all remaining terms <=0.02",
            "Requalify datum scheme and mechanical interfaces",
            "Inspect all four bearing stations, cooling and tool access",
            "Warp, load redistribution or connector stress",
            "Released section, revised GD&T, structural and thermal validation",
        ],
    ]
    with (out / (os.environ["P"] + "-Support-Feasibility.csv")).open(
        "w", newline=""
    ) as f:
        q = csv.writer(f, lineterminator="\n")
        q.writerow(
            [
                "id",
                "alternative",
                "screen",
                "tolerance_mm",
                "accommodation_mm",
                "residual_uncertainty_mm",
                "manufacturing",
                "assembly",
                "failure_modes",
                "missing_evidence",
            ]
        )
        q.writerows(rows)


if __name__ == "__main__":
    run()
