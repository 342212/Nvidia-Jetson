"""Signed worst-case interval ledger. Integer micrometres. Blank means unbounded by evidence."""

import csv, os, itertools, json, math
from pathlib import Path
from collections import Counter

O = Path(os.environ.get("O", "."))
dg = "NVIDIA DG-10653-001 v1.81"
ds = "NVIDIA DS-10662-001 v1.81"
aspec = "Molex 2028280001-AS A3"


def solve(terms):
    # One variable per physical contributor. Combine repeat references BEFORE bounding.
    grouped = Counter()
    dims = {}
    for label, k, nom, low, high in terms:
        if label in dims and dims[label] != (nom, low, high):
            raise ValueError("conflicting datum")
        if low > 0 or high < 0:
            raise ValueError("tolerance signs")
        grouped[label] += k
        dims[label] = (nom, low, high)
    base = sum(k * dims[n][0] for n, k in grouped.items())
    shifts = [sorted((k * dims[n][1], k * dims[n][2])) for n, k in grouped.items()]
    return base, base + sum(p[0] for p in shifts), base + sum(p[1] for p in shifts)


def calculate():
    components = [
        ("cover", 1, 4000, -100, 100),
        ("attachment", 1, 0, -100, 100),
        ("spacer", 1, 4200, -130, 130),
    ]
    nominal, low, high = solve(components)
    corners = [
        list(a) + [sum(a), sum(a) - 8000]
        for a in itertools.product((3900, 4100), (-100, 100), (4070, 4330))
    ]
    assert (min(c[-2] for c in corners), max(c[-2] for c in corners)) == (low, high)
    _, bmin, bmax = solve(components[:2])
    assert solve([("shared", 1, 4000, -200, 200), ("shared", -1, 4000, -200, 200)]) == (
        0,
        0,
        0,
    )
    return dict(
        nominal=nominal,
        low=low,
        high=high,
        margins=[low - 7850, 8150 - high],
        corners=corners,
        required_nominal=[7850 - bmin + 130, 8150 - bmax - 130],
        exact_spacer=[7850 - bmin, 8150 - bmax],
        illustration_margins=[low - 7800, 8200 - high],
        sensitivity={"cover": 1, "attachment": 1, "spacer": 1, "C8": -1},
        conditional_shim={b: [7850 - b, 8150 - b] for b in (3800, 4000, 4200)},
    )


if __name__ == "__main__":
    result = calculate()
    assert result["margins"] == [20, -380] and result["required_nominal"] == [
        4180,
        3820,
    ]
    points = json.loads((O / "fit.json").read_text())["carrier"]
    result["corner_screen_mm"] = [
        min(
            math.dist([points["J3"][0] + x, points["J3"][1] + y], v)
            for n, v in points.items()
            if n != "J3"
        )
        for x, y in itertools.product((-32.35, 32.35), (-11, 11))
    ]
    print(result)
    (O / "interval.json").write_text(json.dumps(result, indent=1))
    with (O / "ORION-X64-C04B1-Tolerances.csv").open("w") as stream:
        write = csv.writer(stream).writerow
        write(
            [
                "term",
                "datum",
                "nominal_um",
                "lower_tol_um",
                "upper_tol_um",
                "sign",
                "source_and_revision",
                "printed_page_figure",
                "scope",
                "dependency_and_inclusion",
            ]
        )

        def add(name, datum, n, t, k, doc, page, scope, inc):
            write(
                [name, datum, n, None if t is None else -t, t, k, doc, page, scope, inc]
            )

        add(
            "carrier class",
            "mated contribution",
            5500,
            None,
            -1,
            "Molex 2034560003 PSD A7",
            "sheet 2",
            "A05 J3",
            "in D0 only",
        )
        add(
            "conditional mate",
            "mated contribution",
            2500,
            None,
            -1,
            "Molex 2048430001 PSD A4",
            "sheet 2",
            "candidate only",
            "in D0 only",
        )
        add(
            "D0",
            "facing PCB planes",
            8000,
            None,
            -1,
            aspec,
            "23 Fig 15",
            "nominal only",
            "sum classes once",
        )
        add(
            "comparison",
            "direct board support",
            8000,
            150,
            0,
            aspec,
            "9 §2.7",
            "effective height screen",
            "recommendation vs D0, no random connector tolerance",
        )
        add(
            "illustration",
            "facing PCB planes",
            8000,
            200,
            0,
            dg,
            "10 Fig 3-3",
            "separate screen",
            "never add to comparison",
        )
        add(
            "cover",
            "bottom plate faces",
            4000,
            100,
            1,
            ds,
            "54 Fig 7-3",
            "DG example",
            "inside B and cover span",
        )
        add(
            "attachment",
            "PCB to plate deviation",
            0,
            100,
            1,
            dg,
            "11 Table 3-1 text",
            "centered error only",
            "inside B, absolute gap unknown",
        )
        add(
            "B",
            "PCB underside to support",
            4000,
            200,
            1,
            dg,
            "10–11 Fig 3-3 Table 3-1",
            "example installed",
            "use aggregate OR cover and deviation",
        )
        add(
            "spacer",
            "carrier top to plate",
            4200,
            130,
            1,
            dg,
            "11 Table 3-1",
            "example",
            "S independent interval once",
        )
        add(
            "D demand",
            "facing PCB planes",
            8200,
            330,
            0,
            dg,
            "11 Table 3-1",
            "computed example",
            "B+S",
        )
        add(
            "carrier PCB",
            "front to back",
            1570,
            150,
            0,
            "NVIDIA 607-13737-1000-A05",
            "sheet 1 notes",
            "subject to fab region conditions",
            "rear restraints only",
        )
        add(
            "module PCB",
            "M bottom to top",
            1570,
            None,
            0,
            "P3701 SKU0 2023-01-31",
            "600-63701-BASE-A06",
            "model only",
            "outside d",
        )
        add(
            "upper substack",
            "TTP to cover split",
            11290,
            320,
            0,
            ds,
            "54 Fig 7-3",
            "housing",
            "inside cover span",
        )
        add(
            "cover span",
            "TTP to bottom exterior",
            15290,
            420,
            0,
            ds,
            "54 Fig 7-3",
            "assembled incl gaps",
            "shares cover and joint stack",
        )
        add(
            "top flatness",
            "TTP zone width",
            100,
            None,
            0,
            ds,
            "54 Fig 7-3",
            "one zone width",
            "no bilateral height term",
        )
        add(
            "model B",
            "PCB underside to plate",
            4110,
            None,
            0,
            "P3701 SKU0 2023-01-31",
            "367-0600-000A",
            "model only",
            "alternative observation includes 110 gap",
        )
        for term, k, source, page in [
            ("seat carrier", -1, aspec, "23 Fig 15"),
            ("seat module", -1, aspec, "23 Fig 15"),
            ("connector variation", -1, aspec, "23 Fig 15"),
            ("engagement and compression", 0, dg, "11 Table 3-1"),
            ("local bow and tilt", 1, aspec, "8–9 §§2.6–2.8"),
            (
                "preload compliance and thermal change",
                1,
                "NVIDIA TDG-10943-001 v1.3",
                "14–15 §3.2.1",
            ),
        ]:
            add(
                term,
                "local facing planes",
                None,
                None,
                k,
                source,
                page,
                "unbounded here",
                "require controlled limits and remove any shared terms",
            )
        for c in result["corners"]:
            add(
                "corner",
                "facing PCB planes",
                c[3],
                None,
                0,
                dg,
                "11 Table 3-1",
                "computed um",
                "cover %d attachment %+d spacer %d offset %+d"
                % (c[0], c[1], c[2], c[4]),
            )
