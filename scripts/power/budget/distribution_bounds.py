"""Prescribed plane tests and mathematical edge cases. No component recommendations."""

from decimal import Decimal as D, localcontext
from pathlib import Path
from itertools import product
import os

if __package__:
    from .distribution import loop, feeds
    from .model import feed, group, write, need, TEMPS, VOLTS, POINTS
    from .independent import feed_current
else:
    from distribution import loop, feeds
    from model import feed, group, write, need, TEMPS, VOLTS, POINTS
    from independent import feed_current


def boundary(v, p, r):
    """Check the upper root against independent bracketed receiving-voltage inversion."""
    with localcontext() as ctx:
        ctx.prec = 52
        v, p, r = map(D, (v, p, r))
        disc = v * v - 4 * r * p
        if disc <= 0:
            try:
                feed(p, v, r)
            except ValueError:
                pass
            else:
                raise AssertionError("unsafe equilibrium")
            if not disc:
                need(feed_current(p, v, r) == v / (2 * r), "fold")
            else:
                try:
                    feed_current(p, v, r)
                except ValueError:
                    pass
                else:
                    raise AssertionError("infeasible")
            return dict(
                discriminant_V2=disc,
                branch="FOLD_NO_MARGIN" if not disc else "INFEASIBLE",
                current_A="NA",
                low_V="NA",
                high_V="NA",
                slope_A_W="NA",
                error_A="NA",
            )
        i, h, l = feed(p, v, r)
        err = abs(i - feed_current(p, v, r))
        need(err <= D("1e-8") + D("1e-9") * abs(i), "independent inversion")
        return dict(
            discriminant_V2=disc,
            branch="UPPER" if r else "IDEAL",
            current_A=i,
            low_V=l if r else "NA",
            high_V=h,
            slope_A_W=1 / disc.sqrt(),
            error_A=err,
        )


def roots():
    for i, x in enumerate(feeds(), 1):
        v, p, r = x["voltage_V"], x["point_W"], x["total_R_ohm"]
        yield dict(
            id=f"F{i}", source_V=v, receiving_W=p, loop_ohm=r, **boundary(v, p, r)
        )
    for i, (p, r) in enumerate(
        [
            (120, 0),
            (120, "1e-12"),
            (720, ".1"),
            (1439, ".1"),
            ("1439.999999", ".1"),
            (1440, ".1"),
            (1441, ".1"),
        ],
        1,
    ):
        yield dict(
            id=f"EDGE{i}", source_V=24, receiving_W=p, loop_ohm=r, **boundary(24, p, r)
        )


def budgets():
    # If downstream floor exceeds Vs/2, the first constraint is loaded voltage.
    for v, load, t, floor in product(VOLTS, POINTS, TEMPS, [14, 16, 18]):
        r = loop(2, ".01", ".01", t)
        outside = sum(r.values()) - r["wire"]
        cap = D(floor) * (v - floor) / load
        yield dict(
            id=f"REG-{v}-{load}-{t}-{floor}",
            source_V=v,
            bus_W=load,
            ambient_C=t,
            assumed_floor_V=floor,
            maximum_loop_ohm=cap,
            available_wire_ohm=cap - outside,
            conditional_margin_ohm=cap - sum(r.values()),
            source_needed_V=floor + sum(r.values()) * load / floor,
        )


def landing():
    # Resistance-temperature envelope is deliberately hypothetical. No unmeasured return credit.
    for t, k, nr, scale in product(
        TEMPS, ["1", "1.25", "1.5"], [10, 20, 40], ["0", ".004"]
    ):
        rc = D(".03") * (1 + D(scale) * (t - 25))
        ret = group(D("6.4"), nr, k, rc)
        for name, amps, n, margin in [("MV", "2.4", 10, ".25"), ("HV", "4", 39, "5")]:
            a = group(D(amps), n, k, rc)
            drop = a["peak_V"] + ret["peak_V"]
            yield dict(
                id=f"{name}-{t}-{k}-{nr}-{scale}",
                rail=name,
                ambient_C=t,
                proxy_alpha_per_K=scale,
                contact_ohm=rc,
                peak_factor=k,
                return_sites=nr,
                forward_A=amps,
                shared_return_A="6.4",
                forward_peak_V=a["peak_V"],
                return_peak_V=ret["peak_V"],
                path_screen_V=drop,
                remainder_before_other_errors_V=D(margin) - drop,
                forward_heat_W=a["total_W"],
                common_heat_W=ret["total_W"],
                actual_allowance_V="UNKNOWN",
            )


if __name__ == "__main__":
    o = Path(os.environ["O"])
    for f in (roots, budgets, landing):
        data = list(f())
        write(o / (f.__name__ + ".csv"), data)
        print(f.__name__, len(data))
