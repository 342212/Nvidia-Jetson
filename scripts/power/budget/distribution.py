"""D01-B CP5. All R are effective path hypotheses, not copper design values."""

from pathlib import Path
from itertools import product
import os

if __package__:
    from .model import *
else:
    from model import *


def loop(length, plus, minus, t):
    """length m one way, conductor R per metre at 25 C. Both conductors mandatory."""
    length, plus, minus = map(num, (length, plus, minus))
    need(0 < length <= 2 and min(plus, minus) > 0, "missing loop conductor")
    return resistance(t, length * (plus + minus))


def parallel(current, paths):
    i = num(current)
    paths = list(map(num, paths))
    need(i >= 0 and paths and min(paths) > 0, "path")
    drop = i / sum(1 / r for r in paths)
    site = [drop / r for r in paths]
    return dict(
        peak_A=max(site),
        min_A=min(site),
        drop_V=drop,
        loss_W=sum(r * a * a for r, a in zip(paths, site)),
        sum_A=sum(site),
        peak_W=max(a * drop for a in site),
    )


def feeds():
    for length, rho, t, v, p in product(
        [1, 2], [".005", ".01", ".02"], TEMPS, VOLTS, POINTS
    ):
        parts = loop(length, rho, rho, t)
        r = sum(parts.values())
        v, p = map(num, (v, p))
        # First evaluate the adapter-plane point, then a *different* same-number downstream demand.
        i = p / v
        downstream = p - r * i * i
        upper = v * v / (4 * r)
        row = dict(
            point_W=p,
            voltage_V=v,
            length_m=length,
            ohm_m=rho,
            temperature_C=t,
            total_R_ohm=r,
            at_source_A=i,
            delivered_W=downstream,
            fold_W=upper,
            at_load_A="INFEASIBLE",
            high_V="NA",
            low_V="NA",
            required_source_W="NA",
            wire_W="NA",
            inlet_W="NA",
            protection_W="NA",
            board_W="NA",
        )
        if p < upper:
            j, hi, lo = feed(p, v, r)
            need(
                abs(j * hi - p) < D("1e-20")
                and abs(lo * (v - lo) / r - p) < D("1e-20"),
                "root disagreement",
            )
            row.update(
                at_load_A=j,
                high_V=hi,
                low_V=lo,
                required_source_W=j * v,
                **{k + "_W": val * j * j for k, val in parts.items()}
            )
        yield row


def contact_study():
    # Deliberately separate stress comparisons. No joint absolute-max condition.
    for tag, amps, counts in [
        ("HV_SPLIT", 4, [39, 30, 20]),
        ("MV_SPLIT", "2.4", [10, 9, 8]),
        ("EL005_ONLY", "5.4", [39, 30, 20]),
        ("EL006_ONLY", 6, [10, 9, 8]),
        ("COMMON_SPLIT", "6.4", [40, 20, 10]),
    ]:
        for n, t in product(counts, TEMPS):
            for r in [".01", ".03", ".04"]:
                for k in [1, "1.25", "1.5"]:
                    z = group(num(amps), n, k, num(r))
                    yield dict(
                        case=tag,
                        model="PRESCRIBED",
                        current_A=amps,
                        n=n,
                        temperature_C=t,
                        typical_ohm=r,
                        first_ohm=r,
                        peak_factor=k,
                        peak_A=z["peak_A"],
                        drop_V=z["peak_V"],
                        loss_W=z["total_W"],
                        hottest_W=z["peak_W"],
                        comparison_A=D(".75") - z["peak_A"],
                    )
            for first in [".01", ".04"]:
                z = parallel(amps, [first] + [".03"] * (n - 1))
                need(abs(num(amps) - z["sum_A"]) < D("1e-22"), "KCL")
                yield dict(
                    case=tag,
                    model="EQUIPOTENTIAL",
                    current_A=amps,
                    n=n,
                    temperature_C=t,
                    typical_ohm=".03",
                    first_ohm=first,
                    peak_factor=z["peak_A"] * n / num(amps),
                    peak_A=z["peak_A"],
                    drop_V=z["drop_V"],
                    loss_W=z["loss_W"],
                    hottest_W=z["peak_W"],
                    comparison_A=D(".75") - z["peak_A"],
                )


if __name__ == "__main__":
    o = Path(os.environ["O"])
    for name, func in [("feed", feeds), ("contacts", contact_study)]:
        rows = list(func())
        write(o / (name + ".csv"), rows)
        print(name, len(rows))
