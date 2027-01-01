"""D01-C1 independent DC audit. Only comparison reads a candidate result."""

import argparse
import csv
import hashlib
import json
from collections import Counter
from decimal import Decimal as D, localcontext
from itertools import product
from pathlib import Path

BASE = Path(__file__).resolve().parents[3] / "engineering/power/budget"
SOURCES = {
    "ENGINEERING_ASSUMPTIONS": "5fe599a5e0ecb99bd4f33e72af43cad7fb18fd07f060e8779e0c8e8139de2485",
    "LOAD_REGISTER": "71233e74b9cb6a5aae0434b1aac057eeec381e053fa5acf8ba6ec58c1f219caf",
    "OPERATING_SCENARIOS": "344906b08bc6b4a63eb3df5b4b3583d323ace1c11cb27aa5073aabff6a879d77",
    "SIMULTANEITY_MATRIX": "7127cac43cc15680098f65c7eb406abca0b472431f8cbe08c7dd658ae0dca8f8",
}
KEYS = ("scenario", "point", "voltage_V", "temperature_C")
RAILS = ("INPUT", "AO", "HV", "MV", "IO")
PATH = ("wire", "inlet", "protection", "board")
CUTS = ("cable_output", "protection_input", "protection_output", "protected_bus")
META = ("plane", "feed", "case_class", "actual_W")
POLICY = {
    "relative": "1e-12",
    "absolute_SI": "1e-12",
    "exact": "Key set, plane, applicability, feed, class, missing values and actual demand state",
    "counts": {"ADAPTER": 1044, "STORAGE": 24},
    "invariants": [
        "One row per load and one sensitivity per enabled dynamic consumer",
        "Roles and rails match the frozen inventory and independent battery excluded",
        "Current closure at each shared contact group, one common return",
        "One bias per energized active stage, unity direct path",
        "Sum of consumers, contact, conversion, bias and segment losses equals terminal demand",
        "Nonnegative feed losses, upper receiving-voltage branch only and positive static margin",
        "Rating=1.25 times terminal demand, no source during interruption",
    ],
    "controls": [
        "24 V ideal 240 W gives 10 A",
        "24 V 0.07 ohm 187.52 W gives 8 A and 0.56 V low root",
        "24 V 0.1 ohm rejects 1440 W fold and 1441 W excess",
        "20 V 1 ohm 0.25 S + 2 A + 40 W gives 11.654 V upper root approximately",
    ],
    "acceptance": "No invariant failure, absent or duplicate key, extra or missing column, nonfinite number or out-of-tolerance field. This covers arithmetic only.",
}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def same(x, y):
    require(
        abs(x - y) <= D("1e-22") * max(1, abs(x), abs(y)), ("internal balance", x, y)
    )


def read(path):
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        require(
            len(set(reader.fieldnames)) == len(reader.fieldnames), "duplicated field"
        )
        data = list(reader)
        require(
            data and all(None not in r and None not in r.values() for r in data),
            "malformed table",
        )
        return data


def write(path, rows):
    with path.open("x", newline="") as f:
        out = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def save(path, obj):
    with path.open("x") as f:
        json.dump(obj, f, indent=2, sort_keys=True)
        f.write("\n")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def solve(v, r, p, g=0, cc=0):
    """Newton's method on normalized node voltage for a mixed ZIP load.
    Input volts, ohms, watts, siemens and amperes. Reject the marginal root.
    """
    with localcontext() as ctx:
        ctx.prec = 66
        v, r, p, g, cc = map(D, (v, r, p, g, cc))
        require(
            all(t.is_finite() and t >= 0 for t in (v, r, p, g, cc)) and v > 0, "domain"
        )
        a = 1 + r * g
        b = v - r * cc
        require(b > 0 and b * b > 4 * r * a * p, "fold or infeasible")
        if r == 0:
            return v, None, p / v + cc + v * g
        # u = Vnode/(b/a). Starting at 1 bounds the high root from above.
        q = r * p * a / (b * b)
        u = D(1)
        for _ in range(160):
            step = (u * u - u + q) / (2 * u - 1)
            u -= step
            if abs(step) < D("1e-56"):
                break
        else:
            raise ValueError("root convergence")
        high = u * b / a
        # Vieta product avoids subtracting two nearly equal voltages.
        low = r * p / (a * high) if p else None
        current = p / high + cc + g * high
        same(v - r * current, high)
        if low is not None:
            require(high > low > 0, "voltage branch")
            same(low * (v - low), r * (p + cc * low + g * low * low))
        return high, low, current


def contacts(i, n):
    # Current variance above uniform sharing with one exceptional site.
    mean = i / n
    excursion = mean / 4
    hot = mean + excursion
    other = mean - excursion / (n - 1)
    same(i, hot + (n - 1) * other)
    loss = D(".03") * (i * i / n + excursion * excursion * n / (n - 1))
    same(loss, D(".03") * (hot * hot + (n - 1) * other * other))
    return hot, loss


def output(c, units, tier, eta):
    watts = {k: D(0) for k in RAILS}
    locations = {k: D(0) for k in ["carrier", "module", "external"]}
    active = set()
    for r in units:
        p = D(r[tier + "_W"])
        require(p.is_finite() and p >= 0, "invalid allocation")
        if r["ownership"] != "LOAD":
            require(p == 0, "nonadditive")
            continue
        require((r["activation"] == "OFF") == (p == 0), "activation")
        if p:
            active.add(r["id"])
        watts[r["rail"]] += p
        locations[r["location"]] += p
    require(set(c["active"].split()) == active, "activity")
    require(
        {k for k in watts if watts[k]} == set(c["enabled_rails"].split()), "group state"
    )
    d = dict(
        scenario=c["id"],
        point=tier,
        feed=c["feed"],
        case_class=c["class"],
        duration_s=D(c["duration_s"]),
        actual_W="UNKNOWN",
        eta=eta,
    )
    d.update({k + "_W": v for k, v in locations.items()})
    d["load_W"] = sum(locations.values())
    same(d["load_W"], sum(watts.values()))
    amps = {"HV": watts["HV"] / 12, "MV": watts["MV"] / 5}
    combined = sum(amps.values())
    d["return_peak_A"], d["return_W"] = contacts(combined, 20)
    equivalent_return = d["return_W"] / combined if combined else D(0)
    d["return_A"] = combined
    for k, p in watts.items():
        d[k + "_W"] = p
        conduction = D(0)
        if k in amps:
            d[k + "_A"] = amps[k]
            d[k + "_peak_A"], forward = contacts(amps[k], 39 if k == "HV" else 10)
            conduction = forward + amps[k] * equivalent_return
        d[k + "_contact_W"] = conduction
        stage = p + conduction
        d[k + "_out_W"] = stage
        supplied = stage if k == "INPUT" else stage / eta
        d[k + "_loss_W"] = supplied - stage
        d[k + "_bias_W"] = D(".15") if p and k != "INPUT" else D(0)
        d[k + "_up_W"] = supplied + d[k + "_bias_W"]
    for field, name in [
        ("up", "bus"),
        ("loss", "conversion"),
        ("bias", "bias"),
        ("contact", "contact"),
    ]:
        d[name + "_W"] = sum(d[k + "_" + field + "_W"] for k in RAILS)
    same(d["bus_W"], d["load_W"] + d["contact_W"] + d["conversion_W"] + d["bias_W"])
    return d


def resistance(t):
    leg = D("0.01") * 2 * (1 + D(".00393") * (t - 25))
    return (2 * leg, D(".010"), D(".012"), D(".008"))


def distribution(base, temp, v):
    d = dict(base, temperature_C=temp, voltage_V=v)
    bus = d["bus_W"]
    anonymous = (
        "current_A",
        "terminal_V",
        "low_branch_V",
        "adapter_W",
        "rating_W",
        "margin_W",
        "expansion_W",
        "feed_W",
        "low_branch_A",
        "fold_W",
    )
    if v == "NA":
        d["plane"] = "protected bus"
        d.update(dict.fromkeys(anonymous, "NA"))
        d.update({k + "_W": "NA" for k in PATH})
        for name in CUTS:
            d[name + "_V"] = "NA"
            d[name + "_W"] = "NA"
        d["protected_bus_W"] = bus
        d["energy_J"] = bus * d["duration_s"]
        return d
    d["plane"] = "adapter"
    impedances = resistance(temp)
    r = sum(impedances)
    upper, lower, i = solve(v, r, bus)
    d.update(
        current_A=i,
        terminal_V=upper,
        low_branch_V=lower,
        low_branch_A=bus / lower,
        fold_W=v * v / (4 * r),
        adapter_W=i * v,
    )
    d["rating_W"] = d["adapter_W"] * D("1.25")
    d["margin_W"] = 240 - d["rating_W"]
    d["expansion_W"] = 192 - d["adapter_W"]
    d["energy_J"] = d["adapter_W"] * d["duration_s"]
    voltage = v
    for name, z, node in zip(PATH, impedances, CUTS):
        voltage -= z * i
        d[node + "_V"] = voltage
        d[node + "_W"] = voltage * i
        d[name + "_W"] = z * i * i
    d["feed_W"] = sum(d[k + "_W"] for k in PATH)
    same(d["adapter_W"], bus + d["feed_W"])
    same(d["protected_bus_W"], bus)
    same(d["margin_W"], d["expansion_W"] * D("1.25"))
    require(lower < v / 2 < upper and d["feed_W"] > 0, "infeasible path")
    return d


def forecast():
    require(
        all(sha(BASE / (k + ".csv")) == v for k, v in SOURCES.items()), "input drift"
    )
    loads = read(BASE / "LOAD_REGISTER.csv")
    events = read(BASE / "OPERATING_SCENARIOS.csv")
    matrix = read(BASE / "SIMULTANEITY_MATRIX.csv")
    lib = {r["id"]: r for r in loads}
    cases = {c["id"]: c for c in events}
    pairs = {(r["scenario"], r["id"]) for r in matrix}
    require(
        len(lib) == len(loads) == 63 and len(events) == len(cases) == 31, "input counts"
    )
    require(pairs == set(product(cases, lib)) and len(matrix) == 1953, "ownership")
    for r in matrix:
        require(
            all(
                r[k] == lib[r["id"]][k]
                for k in ("rail", "ownership", "location", "unit")
            )
            and r["unit"] == "W",
            "role",
        )
    result = []
    with localcontext() as ctx:
        ctx.prec = 58
        for sid, c in cases.items():
            storage = sid in ("S19", "S20")
            require(c["feed"] == ("STORAGE" if storage else "ADAPTER"), "feed")
            units = [r for r in matrix if r["scenario"] == sid]
            for name, eta in zip(("low", "mid", "high"), (".95", ".90", ".85")):
                d = output(c, units, name, D(eta))
                for temp, v in product(
                    (0, 25, 40, 50), ("NA",) if storage else (19, 24, 28)
                ):
                    result.append(distribution(d, temp, v))
    require(Counter(r["feed"] for r in result) == POLICY["counts"], "counts")
    return result


EXTRA = (
    {"return_A", "low_branch_A", "fold_W"}
    | {k + "_out_W" for k in RAILS}
    | {c + s for c in CUTS for s in ("_V", "_W")}
)


def examples():
    a, b, i = solve(24, 0, 240)
    require((a, b, i) == (24, None, 10), "ideal")
    a, b, i = solve(24, ".07", "187.52")
    for measured, want in zip((a, b, i), ("23.44", ".56", "8")):
        same(measured, D(want))
    for p in (1440, 1441):
        try:
            solve(24, ".1", p)
        except ValueError:
            continue
        raise ValueError("nonpositive margin")
    # Compare three static models calibrated to 240 W at 19 V.
    r = sum(resistance(50))
    same(r, D(".07393"))
    cases = {}
    for name, args in {
        "constant_power": (240, 0, 0),
        "constant_current": (0, 0, D(240) / 19),
        "impedance": (0, D(240) / 361, 0),
    }.items():
        v, lo, amps = solve(19, r, *args)
        cases[name] = {
            "upper_V": str(v),
            "lower_V": None if lo is None else str(lo),
            "adapter_A": str(amps),
            "adapter_W": str(19 * amps),
            "bus_W": str(v * amps),
        }
    v, lo, i = solve(20, 1, 40, ".25", 2)
    same(v, (18 + D(124).sqrt()) / D("2.5"))
    return dict(
        mixed_upper_V=str(v),
        mixed_low_V=str(lo),
        loop_ohm=str(r),
        delivered_at_240W_source=str(240 - r * (D(240) / 19) ** 2),
        models=cases,
    )


def freeze(folder):
    folder.mkdir()
    save(
        folder / "plan.json",
        dict(inputs=SOURCES, policy=POLICY, implementation=sha(Path(__file__))),
    )
    save(folder / "checks.json", examples())
    write(folder / "predictions.csv", forecast())
    save(folder / "sealed.json", {p.name: sha(p) for p in sorted(folder.iterdir())})
    print("frozen", sha(folder / "sealed.json"))


def index(rows):
    out = {tuple(r[k] for k in KEYS): r for r in rows}
    require(len(rows) == len(out), "duplicate key")
    return out


def audit(forecast_rows, answer_rows):
    pred = index(forecast_rows)
    data = index(answer_rows)
    require(pred.keys() == data.keys(), "case coverage")
    fields = set(answer_rows[0])
    require(fields == set(forecast_rows[0]) - EXTRA, "field set")
    worst = Counter()
    discrepancies = []
    numeric = 0
    for key, expected in pred.items():
        actual = data[key]
        for k in sorted(fields):
            a, e = actual[k], expected[k]
            if k in KEYS + META or e == "NA":
                ok = e == a
            else:
                numeric += 1
                try:
                    x, y = D(a), D(e)
                    ok = x.is_finite() and y.is_finite()
                    if ok:
                        delta = abs(x - y)
                        worst[k] = max(worst[k], delta)
                        ok = delta <= D(POLICY["absolute_SI"]) + D(
                            POLICY["relative"]
                        ) * abs(y)
                except ArithmeticError:
                    ok = False
            if not ok:
                discrepancies.append(dict(key=key, field=k, got=a, expected=e))
    return dict(
        rows=len(data),
        numeric_checks=numeric,
        exact_checks=len(fields) * len(data) - numeric,
        max_abs_SI={k: str(v) for k, v in worst.items()},
        discrepancies=discrepancies,
    )


def compare(folder, source, dest):
    dest.mkdir()
    seal = json.loads((folder / "sealed.json").read_text())
    require(
        set(seal) == {"plan.json", "checks.json", "predictions.csv"}
        and all(sha(folder / k) == v for k, v in seal.items()),
        "freeze integrity",
    )
    plan = json.loads((folder / "plan.json").read_text())
    require(
        plan == dict(inputs=SOURCES, policy=POLICY, implementation=sha(Path(__file__))),
        "method change",
    )
    result = audit(read(folder / "predictions.csv"), read(source))
    result.update(candidate=sha(source), seal=sha(folder / "sealed.json"))
    save(dest / "comparison.json", result)
    print(
        result["rows"],
        "rows",
        result["numeric_checks"],
        "numeric checks",
        len(result["discrepancies"]),
        "discrepancies",
    )
    require(not result["discrepancies"], "investigate differences")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_subparsers(required=True, dest="mode")
    mode.add_parser("freeze").add_argument("folder", type=Path)
    p = mode.add_parser("compare")
    for name in ("folder", "source", "dest"):
        p.add_argument(name, type=Path)
    args = parser.parse_args()
    if args.mode == "freeze":
        freeze(args.folder)
    else:
        compare(args.folder, args.source, args.dest)
