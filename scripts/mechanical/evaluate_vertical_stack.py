"""C8 screening in integer micrometers, independent of any installed contact travel."""

from pathlib import Path
import sys, json


def screen():
    nominal = 5500 + 2500
    low, high = nominal - 150, nominal + 150
    cases = {
        "NOMINAL_REFERENCE": nominal,
        "MINIMUM_REFERENCE": low,
        "MAXIMUM_REFERENCE": high,
        "SUPPORT_MINIMUM": (4000 - 100 - 100) + (4200 - 130),
        "SUPPORT_MAXIMUM": (4000 + 100 + 100) + (4200 + 130),
    }
    return dict(
        units="um",
        seating_plane=None,
        engagement=None,
        installed_mate=None,
        supplier_geometry=False,
        commercial_applicability=False,
        release=False,
        cases={
            key: dict(
                d=d,
                offset=d - nominal,
                lower_margin=d - low,
                upper_margin=high - d,
                cover_reference=d - 4110,
                solid_reference=d - 4777,
                shell_reference=d - 5110,
                ttp_reference=d + 11180,
            )
            for key, d in cases.items()
        },
    )


if __name__ == "__main__":
    Path(sys.argv[1]).write_text(json.dumps(screen(), indent=2) + "\n")
