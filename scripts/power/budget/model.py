"""D01-B static positive-power extension. SI quantities, decimal roots and D01-A rational contact/efficiency kernels."""

import csv, sys, os, json, hashlib
from pathlib import Path
from decimal import Decimal as D, localcontext
from fractions import Fraction
from collections import defaultdict

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from flow import Band, contact, conversion, need, value, sensitivity

BASE = Path(__file__).resolve().parents[3]
A = BASE / "engineering/power/budget"
RAILS = ("INPUT", "AO", "HV", "MV", "IO")
LEVELS = {"low": ".95", "mid": ".9", "high": ".85"}
TEMPS = (0, 25, 40, 50)
VOLTS = (19, 24, 28)
POINTS = (120, 150, 180, 192, 200, 240, 300)


def num(x):
    if isinstance(x, Fraction):
        return D(x.numerator) / x.denominator
    d = D(str(x))
    need(d.is_finite(), "nonfinite")
    return d


def table(path):
    with Path(path).open(newline="") as f:
        return list(csv.DictReader(f))


def write(path, rows):
    rows = list(rows)
    with open(path, "w", newline="") as f:
        obj = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        obj.writeheader()
        obj.writerows(rows)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def resistance(temp, wire):
    t, r = num(temp), num(wire)
    need(r >= 0 and 0 <= t <= 50, "cable or ambient")
    return {
        "wire": r * (1 + D(".00393") * (t - 25)),
        "inlet": D(".010"),
        "protection": D(".012"),
        "board": D(".008"),
    }


def feed(p, v, r):
    """High voltage root by rationalized current. At the fold no incremental margin remains."""
    p, v, r = map(num, (p, v, r))
    need(v > 0 and r >= 0 and p >= 0, "source")
    if r == 0:
        return p / v, v, None  # ideal limit has no second equilibrium
    disc = v * v - 4 * r * p
    need(disc > 0, "fold or infeasible")
    i = 2 * p / (v + disc.sqrt())
    return i, v - r * i, r * i


def group(i, n, k, rc):
    a = contact(i, n, k, rc)
    return {s: num(v) for s, v in a.items()}


def solve(
    rails,
    v=24,
    temp=25,
    eta=0.9,
    wire=0.04,
    rc=0.03,
    k=1.25,
    reserve=0.25,
    storage=False,
    counts=(39, 10, 20),
):
    with localcontext() as ctx:
        ctx.prec = 45
        need(not set(rails) - set(RAILS), "unknown or excluded rail")
        x = [rails[r] for r in RAILS]
        if None in x:
            return None
        ps = dict(zip(RAILS, map(num, x)))
        v, eta, rc, k, reserve = map(num, (v, eta, rc, k, reserve))
        need(
            min(ps.values()) >= 0
            and rc >= 0
            and reserve >= 0
            and 0 < eta < 1
            and v > 0,
            "input",
        )
        need(
            len(counts) == 3
            and all(1 <= n <= m for n, m in zip(counts, (39, 10, 245))),
            "contacts",
        )
        resist = resistance(temp, wire)
        hv, mv = ps["HV"] / 12, ps["MV"] / 5
        currents = [hv, mv, hv + mv]
        h, m, g = [group(i, n, k, rc) for i, n in zip(currents, counts)]
        share = hv / (hv + mv) if hv + mv else D(0)
        extra = {
            "HV": h["total_W"] + g["total_W"] * share,
            "MV": m["total_W"] + g["total_W"] * (1 - share),
        }
        out = dict(
            load_W=sum(ps.values()),
            contact_W=sum(extra.values()),
            return_W=g["total_W"],
            HV_A=hv,
            MV_A=mv,
            HV_peak_A=h["peak_A"],
            MV_peak_A=m["peak_A"],
            return_peak_A=g["peak_A"],
        )
        loss = bias = bus = D(0)
        for r, p in ps.items():
            terminal = p + extra.get(r, 0)
            q = D(".15") if r != "INPUT" and p else D(0)
            if r != "INPUT":
                # Reuse D01-A's unit validation, conversion and separate quiescent accounting.
                _, heat = conversion(
                    value(sensitivity(terminal, "W"), "W"),
                    value(sensitivity(eta, "ratio"), "ratio"),
                )
                heat = num(heat.lo)
            else:
                heat = D(0)
            out.update(
                {
                    r + "_W": p,
                    r + "_contact_W": extra.get(r, 0),
                    r + "_loss_W": heat,
                    r + "_bias_W": q,
                    r + "_up_W": terminal + heat + q,
                }
            )
            loss += heat
            bias += q
            bus += terminal + heat + q
        out.update(bus_W=bus, bias_W=bias, conversion_W=loss)
        names = "current_A terminal_V low_branch_V adapter_W rating_W margin_W expansion_W wire_W inlet_W protection_W board_W feed_W".split()
        if storage:
            return out | dict.fromkeys(names, "NA")
        r = sum(resist.values())
        i, y, z = feed(bus, v, r)
        path = {a + "_W": b * i * i for a, b in resist.items()}
        adapter = i * v
        need(
            abs(
                adapter
                - (out["load_W"] + loss + bias + out["contact_W"] + sum(path.values()))
            )
            < D("1e-32"),
            "energy residual",
        )
        return (
            out
            | dict(
                current_A=i,
                terminal_V=y,
                low_branch_V=z,
                adapter_W=adapter,
                rating_W=adapter * (1 + reserve),
                margin_W=240 - adapter * (1 + reserve),
                expansion_W=D(240) / (1 + reserve) - adapter,
                feed_W=sum(path.values()),
            )
            | path
        )


def oracle(rails, v=24, temp=25, eta=0.9, wire=0.04, rc=0.03, k=1.25, reserve=0.25):
    r = solve(rails, v, temp, eta, wire, rc, k, reserve)
    return None if r is None else {key: float(n) for key, n in r.items()}


def inputs():
    if __package__:
        from .scenarios import validate
    else:
        from scenarios import validate
    raw = table(A / "LOAD_REGISTER.csv")
    matrix = table(A / "SIMULTANEITY_MATRIX.csv")
    loads = {r["id"]: r for r in raw}
    cases = table(A / "OPERATING_SCENARIOS.csv")
    links = defaultdict(dict)
    validate(cases, matrix, raw)
    for r in matrix:
        m = links[r["scenario"]]
        need(r["id"] not in m, "duplicate")
        m[r["id"]] = r
    for c in cases:
        if c["class"] == "D":
            continue
        m = links[c["id"]]
        need(m.keys() == loads.keys(), "missing load")
        yield c, m, loads


def aggregate(m, loads, point):
    ps = dict.fromkeys(RAILS, D(0))
    loc = dict.fromkeys(["external", "carrier", "module"], D(0))
    for key, row in m.items():
        l = loads[key]
        if l["ownership"] != "LOAD":
            continue
        need(l["rail"] == row["rail"] and l["location"] == row["location"], "routing")
        p = row[point + "_W"]
        if p == "UNKNOWN":
            return None, None
        p = num(p)
        need(p >= 0, "negative")
        ps[l["rail"]] += p
        loc[l["location"]] += p
    return ps, loc


def budget():
    for c, m, loads in inputs():
        for point, eta in LEVELS.items():
            rails, loc = aggregate(m, loads, point)
            need(rails is not None, "unresolved sensitivity")
            storage = c["feed"] == "STORAGE"
            for temp in TEMPS:
                for v in ([24] if storage else VOLTS):
                    r = solve(rails, v, temp, eta, storage=storage)
                    dt = num(c["duration_s"])
                    source = r["bus_W"] if storage else r["adapter_W"]
                    yield dict(
                        scenario=c["id"],
                        point=point,
                        duration_s=dt,
                        energy_J=dt * source,
                        plane="protected bus" if storage else "adapter",
                        voltage_V="NA" if storage else v,
                        temperature_C=temp,
                        feed=c["feed"],
                        case_class=c["class"],
                        eta=eta,
                        carrier_W=loc["carrier"],
                        external_W=loc["external"],
                        module_W=loc["module"],
                        actual_W="UNKNOWN",
                        **r
                    )


if __name__ == "__main__":
    o = Path(os.environ["O"])
    rows = list(budget())
    write(o / "budget.csv", rows)
    print(len(rows), "conditional cases")
