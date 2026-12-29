"""C03-A3 arithmetic screens. No CAD or private files required.

Use --check to compare the committed result. With no options print JSON.
Source dimensions in C03A_DIMENSION_REGISTER.csv, in mm. Compute signed
distances in integer micrometres. Round only the two Euclidean distances.
"""
import argparse
import csv
from decimal import Decimal
from itertools import product
import json
from math import hypot
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTER = ROOT / "mechanical/connector/C03A_DIMENSION_REGISTER.csv"
RESULT = ROOT / "validation/C03A3_stack_results.json"


def um(mm):
    value = Decimal(mm) * 1000
    if not value.is_finite() or value != value.to_integral_value() or value < 0:
        raise ValueError(f"Invalid dimension in mm: {mm}")
    return int(value)


def band(center, tolerance):
    return center - tolerance, center + tolerance


def screen(nominal, bottom, spacer, sweep, half_band, illustration):
    """Compare rigid support extrema with two distinct board spacing screens."""
    b, tb = bottom
    s, ts = spacer
    recommended = band(nominal, half_band)
    illustrated = band(nominal, illustration)
    corners = [plate + stand for plate, stand in product(band(b, tb), band(s, ts))]
    low, high = min(corners), max(corners)
    # A feasible nominal must satisfy BOTH endpoint inequalities.
    required_min = recommended[0] - b + tb + ts
    required_max = recommended[1] - b - tb - ts
    return {
        "nominal_gap": nominal,
        "dg_installed_bottom": band(b, tb),
        "dg_spacer": band(s, ts),
        "as_support_screen_and_dg_example": recommended,
        "dg_illustration": illustrated,
        "plate_gap_at_nominal": band(nominal - b, tb),
        "plate_gap_over_example": band(nominal - b, tb + half_band),
        "plate_gap_over_illustration": band(nominal - b, tb + illustration),
        "nominal_support_demand": b + s,
        "support_range": [low, high],
        "offsets_LL_LH_HL_HH": [v - nominal for v in corners],
        "screen_margins_lower_upper": [low - recommended[0], recommended[1] - high],
        "illustration_margins_lower_upper": [low - illustrated[0], illustrated[1] - high],
        "mismatch_vs_example": [low - recommended[1], high - recommended[0]],
        "mismatch_vs_illustration": [low - illustrated[1], high - illustrated[0]],
        "spacer_nominal_min_required": required_min,
        "spacer_nominal_max_permitted": required_max,
        "fixed_spacer_feasible_with_given_tolerances": required_min <= required_max,
        "dg_nominal_sweep": sweep,
        "dg_remaining_sweep_at_high_support": sweep - (high - nominal),
        "screen_status": ("WITHIN_RECOMMENDATION" if low >= recommended[0]
                          and high <= recommended[1] else "OUTSIDE_DOCUMENTED_RANGE"),
        "absolute_axial_limits": None,
        "electrical_engagement_range": None,
        "allowable_compression": None,
        "minimum_wipe": None,
        "qualified": False,
    }


def calculate():
    with REGISTER.open(encoding="utf-8", newline="") as source:
        rows = {r["id"]: r for r in csv.DictReader(source)}

    def value(key, field="value"):
        if rows[key]["unit"] != "mm":
            raise ValueError(f"Expected mm at {key}")
        raw = rows[key][field]
        if field == "tolerance" and not raw.startswith("±"):
            raise ValueError(f"Expected symmetric tolerance at {key}")
        return um(raw.removeprefix("±"))

    def pair(key):
        return value(key), value(key, "tolerance")

    # AS A3 §§2.6–2.8, and C03-A2 reference support frame. The
    # body center is 25.565 mm above the support rectangle center.
    dx = (79000 - value("D01")) / 2
    # For either vertical edge, take the nearer of the two support rows.
    distances = [
        round(min(hypot(dx, y - axis) for axis in (-46000, 46000)))
        for y in (25565 + value("D02") / 2, 25565 - value("D02") / 2)
    ]
    result = {
        "task": "C03-A3",
        "units": "um",
        "model": "independent rigid endpoints, no added bow or seating allowance",
        "reference_pcb_thickness": band(1570, 150),
        "reference_corner_distance_upper_lower": distances,
        "recommended_max_corner_distance": 30000,
        "reference_proximity_margin_upper_lower": [30000 - d for d in distances],
    }
    for name, half, diagram, example, spacer in (
        ("C8", "D08", "D10", "D12", "D14"),
        ("C5", "D07", "D09", "D11", "D13"),
    ):
        nominal = value("D06") + value(half)
        if (pair(example) != (nominal, 150) or value(diagram) != nominal
                or pair("D15") != (4000, value("D24", "tolerance") + 100)):
            raise ValueError(f"Reconcile {name} dimensions with AS and DG before use")
        result[name] = screen(nominal, pair("D15"), pair(spacer), value("D16"),
                              value(example, "tolerance"), value(diagram, "tolerance"))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with recorded JSON")
    args = parser.parse_args()
    output = json.dumps(calculate(), indent=2, allow_nan=False) + "\n"
    if args.check:
        if RESULT.read_text(encoding="utf-8") != output:
            raise SystemExit("Mismatch in C03A3_stack_results.json")
        print("Arithmetic matches C03-A3. No mechanical qualification inferred.")
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
