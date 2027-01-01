"""Independent D01-B numerical reference. No primary engine or answer imports.

The solver uses current-vector sums and a receiving-voltage bisection.
The hold-up check integrates time over open capacitor voltage with Simpson panels.
The CLI separates creation of immutable expectations from comparisons.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
from collections import defaultdict
from decimal import Decimal, localcontext
from pathlib import Path

RAILS = ("INPUT", "AO", "IO", "HV", "MV")
ABS, REL = 1e-8, 1e-9
HOLD_ABS, HOLD_REL = 1e-9, 1e-8


def number(value):
    x = Decimal(str(value))
    if not x.is_finite():
        raise ValueError("finite SI quantities required")
    return x


def feed_current(bus, voltage, resistance):
    """Bisect the stable-side *static* branch, without a claim of dynamic stability."""
    if voltage <= 0 or bus < 0 or resistance < 0:
        raise ValueError("invalid feed")
    if not resistance or not bus:
        return bus / voltage
    lower, upper = voltage / 2, voltage
    if lower * lower < resistance * bus:
        raise ValueError("outside feed maximum")
    if lower * lower == resistance * bus:
        return lower / resistance
    for _ in range(104):
        test = (lower + upper) / 2
        if test * (voltage - test) > resistance * bus:
            lower = test
        else:
            upper = test
    return bus / ((lower + upper) / 2)


def current_vector(total, count, ratio):
    if count < 2:
        raise ValueError("at least two contacts")
    high = total * ratio / count
    others = (total - high) / (count - 1)
    if high < 0 or others < 0 or count < 2:
        raise ValueError("current sharing")
    return [high] + [others] * (count - 1)


def oracle(rails, v=24, temp=25, eta=0.9, wire=0.04, rc=0.03, k=1.25, reserve=0.25):
    """Single operating point. Inputs are SI except temperature in °C and dimensionless ratios.

    Resistances are the two-wire 25 °C loop and a single contact respectively.
    Contact heat is integrated over 39+10 forward and 20 hypothetical return paths.
    """
    with localcontext() as ctx:
        ctx.prec = 52
        if any(rails[r] is None for r in RAILS):
            return None
        if set(rails) != set(RAILS):
            raise ValueError("unexpected rail")
        v, temp, eta, wire, rc, k, reserve = map(
            number, (v, temp, eta, wire, rc, k, reserve)
        )
        values = [number(rails[r]) for r in RAILS]
        if min(values + [wire, rc, reserve]) < 0 or not (1 <= k <= 10 and 0 < eta <= 1):
            raise ValueError("invalid inputs")
        direct, always, peripheral, hv, mv = values
        a, b = hv / 12, mv / 5
        paths = (
            current_vector(a, 39, k)
            + current_vector(b, 10, k)
            + current_vector(a + b, 20, k)
        )
        contact = sum(rc * i * i for i in paths)
        loads = sum(values)
        stages = sum(x > 0 for x in values[1:])
        bias = number(".15") * stages
        # Single efficiency in the study allows consolidation before conversion.
        switched = always + peripheral + mv + hv + contact
        conversion = switched * (1 - eta) / eta
        bus = direct + switched + conversion + bias
        copper = wire * (1 + number(".00393") * (temp - 25))
        if copper < 0:
            raise ValueError("temperature extrapolation")
        loop = copper + number(".030")
        amps = feed_current(bus, v, loop)
        feed = amps * amps * loop
        source = amps * v
        if abs(source - bus - feed) > number("1e-19") * max(1, source):
            raise ArithmeticError("unbalanced watts")
        rating = source * (1 + reserve)
        result = dict(
            bus_W=bus,
            adapter_W=source,
            current_A=amps,
            rating_W=rating,
            margin_W=240 - rating,
            contact_W=contact,
            conversion_W=conversion,
            bias_W=bias,
            feed_W=feed,
            load_W=loads,
        )
        return {key: float(x) for key, x in result.items()}


def bridge(eta, esr, fraction):
    """240 W for 20 ms, 24 V initial, 16 V terminal cutoff after ESR drop.

    For each open voltage u, capacitor charge derivative gives dt/C = -du/I.
    Simpson integration of 1/I supplies duration per farad of *available* C.
    """
    power = 240 / eta
    stop = 16 + power * esr / 16
    if not (0 < fraction <= 1 and 0 < eta <= 1 and 0 <= esr and stop < 24):
        raise ValueError("invalid hold-up case")

    def terminal(u):
        if u * u < 4 * esr * power:
            raise ValueError("CPL collapse")
        return (u + math.sqrt(u * u - 4 * esr * power)) / 2

    def integral(n):
        step = (24 - stop) / n
        samples = (
            terminal(stop + j * step) * (1 if j in (0, n) else 4 if j % 2 else 2)
            for j in range(n + 1)
        )
        return math.fsum(samples) * step / (3 * power)

    scale = integral(1024)
    if abs(integral(512) - scale) > 1e-12:
        raise ArithmeticError("refine quadrature")
    effective = 0.020 / scale
    return dict(
        nominal_F=effective / fraction,
        delivered_J=240 * 0.020,
        initial_terminal_V=terminal(24),
        final_open_V=stop,
        dissipated_esr_J=0.5 * effective * (24**2 - stop**2) - power * 0.020,
    )


def trials():
    """Controls use synthetic numbers only. They are not module load assertions."""
    mixed = dict(INPUT=1, AO=2, IO=31, HV=36, MV=10)
    zero = dict.fromkeys(RAILS, 0)
    yield "all_off", "numeric", dict(rails=zero)
    yield "five_amp", "numeric", dict(rails=dict(zero, INPUT=118.25))
    yield "uniform", "numeric", dict(rails=mixed, k=1)
    yield "full", "numeric", dict(rails=mixed)
    yield "no_copper", "numeric", dict(rails=mixed, rc=0, wire=0)
    yield "cold_low", "numeric", dict(rails=mixed, v=19, temp=0, eta=0.85)
    yield "warm_high", "numeric", dict(rails=mixed, v=28, temp=50, eta=0.95)
    yield "asymmetric", "numeric", dict(rails=dict(mixed, HV=0, MV=7), rc=0.04, k=1.5)
    yield "unknown", "indeterminate", dict(rails=dict(mixed, IO=None))
    yield "missing", "KeyError", dict(
        rails={k: v for k, v in mixed.items() if k != "AO"}
    )
    yield "negative_power", "ValueError", dict(rails=dict(mixed, IO=-1))
    yield "collapse", "ValueError", dict(rails=dict(zero, INPUT=1000), wire=1)
    for name, key, x in [
        ("zero_eta", "eta", 0),
        ("excess_eta", "eta", 1.001),
        ("no_supply", "v", 0),
        ("negative_rc", "rc", -0.01),
        ("negative_loop", "wire", -0.01),
        ("low_share", "k", 0.99),
        ("negative_remainder", "k", 10.1),
        ("negative_reserve", "reserve", -0.01),
    ]:
        yield name, "ValueError", {"rails": mixed, key: x}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, data):
    with path.open("x") as fp:
        json.dump(data, fp, sort_keys=True, indent=2, allow_nan=False)
        fp.write("\n")


def freeze(folder):
    """No candidate data are read by this operation."""
    folder = Path(folder)
    folder.mkdir(exist_ok=True, parents=True)
    rows = {}
    for name, label, kwargs in trials():
        item = {"input": kwargs, "expected": label}
        if label == "numeric":
            item["outputs"] = oracle(**kwargs)
        rows[name] = item
    expected = dict(
        controls=rows,
        hold=dict(
            H_BRIDGE_IDEAL=bridge(1, 0, 1),
            H_BRIDGE_ADVERSE=bridge(0.9, 0.02, 0.8 * 0.9 * 0.9 * 0.9),
        ),
        dc_tolerance=[ABS, REL],
        hold_tolerance=[HOLD_ABS, HOLD_REL],
    )
    target = folder / "expected.json"
    save(target, expected)
    print(digest(target))
    return digest(target)


def compare(row, target, abs_limit=ABS, rel_limit=REL):
    """Return all deviations, including missing or non-finite numeric results."""
    errors = {}
    for k, val in target.items():
        try:
            actual = float(row[k])
        except (KeyError, ValueError, TypeError):
            errors[k] = "absent or non-numeric"
            continue
        if not math.isfinite(actual) or abs(actual - val) > abs_limit + rel_limit * abs(
            val
        ):
            errors[k] = f"{actual} vs {val}"
    return errors


# Frozen before primary execution. The source-revision matched original can be
# retained alongside the report even if primary software is subsequently fixed.
FROZEN = "ae6ce42c421c13b500ce3fec08c964328860b33c5e03c49a9e85f8fe92887a2e"


def expectations(path):
    if digest(path) != FROZEN:
        raise ValueError("expectations changed")
    return json.loads(path.read_text())


def challenge(expected, replies):
    """Score external JSON replies. A crash or wrong error class never counts as rejection."""
    stats = dict(
        correct_accepted=0,
        incorrect_rejected=0,
        false_acceptances=0,
        false_rejections=0,
        unsupported=0,
        indeterminate=0,
        numerical_mismatch=0,
    )
    results = {}
    if set(expected) != set(replies):
        raise ValueError("missing or extra case")
    for name, e in expected.items():
        row = replies[name]
        status = row["status"]
        label = e["expected"]
        if status == label == "numeric":
            diffs = compare(row.get("outputs", {}), e["outputs"])
            verdict = "numerical_mismatch" if diffs else "correct_accepted"
        elif status == "numeric":
            verdict = "false_acceptances"
        elif label == "numeric":
            verdict = "false_rejections"
        elif label == status == "indeterminate":
            verdict = "indeterminate"
        elif label == status and label in ("KeyError", "ValueError"):
            verdict = "incorrect_rejected"
        else:
            verdict = "unsupported"
        stats[verdict] += 1
        results[name] = dict(expected=label, observed=status, verdict=verdict)
        if verdict == "numerical_mismatch":
            results[name]["fields"] = diffs
    return dict(counts=stats, cases=results)


def controls(folder):
    """Run a *candidate adapter* subprocess after reading the frozen digest.

    This reference module does not import any primary implementation. Only
    SI input dictionaries cross into the external scoring target.
    """
    import subprocess
    import sys

    cases = expectations(folder / "expected.json")["controls"]
    adapter = """import json,sys
from model import oracle
out={}
for key,kwargs in json.load(sys.stdin).items():
    try:
        result=oracle(**kwargs)
        out[key]=dict(status='indeterminate' if result is None else 'numeric',outputs=result)
    except Exception as error:
        out[key]=dict(status=type(error).__name__,message=str(error))
print(json.dumps(out,allow_nan=False))
"""
    reply = subprocess.check_output(
        [sys.executable, "-B", "-c", adapter],
        input=json.dumps({key: d["input"] for key, d in cases.items()}),
        text=True,
        cwd=Path(__file__).resolve().parent,
    )
    answers = json.loads(reply)
    save(folder / "response.json", answers)
    result = challenge(cases, answers)
    save(folder / "controls.json", result)
    print(result["counts"])
    if any(
        item["verdict"]
        not in {"correct_accepted", "incorrect_rejected", "indeterminate"}
        for item in result["cases"].values()
    ):
        raise ValueError("challenge discrepancy")


def hold_check(folder, hold_path):
    cases = expectations(folder / "expected.json")["hold"]
    with hold_path.open() as f:
        results = [r for r in csv.DictReader(f) if r["id"] in cases]
    by_id = {r["id"]: r for r in results}
    if len(results) != len(by_id) or set(cases) != set(by_id):
        raise ValueError("missing or duplicate hold-up case")
    errors = {
        k: compare(by_id[k], target, HOLD_ABS, HOLD_REL) for k, target in cases.items()
    }
    save(
        folder / "storage.json",
        dict(sha256=digest(hold_path), results=results, errors=errors),
    )
    print(errors)
    if any(errors.values()):
        raise ValueError("storage disagreement")


def csv_rows(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def snapshot_tables(source):
    """Review raw inventory against the independent functional census and state rules."""
    loads = csv_rows(source / "LOAD_REGISTER.csv")
    scenarios = csv_rows(source / "OPERATING_SCENARIOS.csv")
    matrix = csv_rows(source / "SIMULTANEITY_MATRIX.csv")
    ids = {r["id"] for r in loads}
    owned = {r["id"] for r in loads if r["ownership"] == "LOAD"}
    if len(ids) != len(loads) or len({r["consumer"] for r in loads}) != len(loads):
        raise ValueError("duplicate ownership")
    coverage = csv_rows(source / "LOAD_COVERAGE.csv")
    if {r["subsystem"] for r in coverage} != {f"SUB-{i:02}" for i in range(1, 42)}:
        raise ValueError("incomplete coverage")
    for r in coverage:
        key = r["subsystem"]
        linked = {x["id"] for x in loads if key in x["sheets"].split()}
        primary = {x["id"] for x in loads if key == x["subsystem"]}
        if (
            not linked
            or set(r["linked"].split()) != linked
            or (set(r["owned"].split()) - {"SHARED"}) != primary
        ):
            raise ValueError("mapping " + key)
    if not {f"S{i:02}" for i in range(1, 23)} <= {r["id"] for r in scenarios}:
        raise ValueError("incomplete state set")
    states = {r["id"]: r for r in scenarios}
    if len(states) != len(scenarios) or len(matrix) != len(states) * len(ids):
        raise ValueError("incomplete matrix")
    table = defaultdict(dict)
    for r in matrix:
        s, l = r["scenario"], r["id"]
        if s not in states or l not in ids or l in table[s]:
            raise ValueError("unknown or duplicate activation")
        table[s][l] = r
    edges = {
        (r["start"], r["end"])
        for r in csv_rows(source.parent / "POWER_SEQUENCE_TRANSITIONS.csv")
    }
    for s, meta in states.items():
        active, disabled = set(meta["active"].split()), set(meta["disabled"].split())
        branch = meta["path"].split()
        if not all((x, y) in edges for x, y in zip(branch, branch[1:])):
            raise ValueError("state jump " + s)
        if active & disabled or active | disabled != owned:
            raise ValueError("load partition " + s)
        for branchload in loads:
            id = branchload["id"]
            entry = table[s][id]
            if any(
                branchload[key] != entry[key]
                for key in ["rail", "location", "ownership", "unit"]
            ):
                raise ValueError("load metadata " + s + id)
            if id in owned:
                lo, mid, hi = (
                    number(entry[key + "_W"]) for key in ("low", "mid", "high")
                )
                if (
                    not (0 <= lo <= mid <= hi)
                    or (id in active) != (lo > 0)
                    or (id in disabled and hi != 0)
                ):
                    raise ValueError("demand partition " + s + id)
        if {"DP", "HDMI"} <= active or "SINK" in active:
            raise ValueError("role collision " + s)
        if {
            "PHY_10G",
            "SSD1",
            "SSD2",
            "PCIE",
            "RADIO",
            "USB_A1",
            "USB_C1",
            "USB_C2",
        } <= active:
            if "PCIE_SWITCH" not in active or meta["class"] != "C":
                raise ValueError("unproven root allocation")
        if (
            active & {"USB_A1", "USB_A2", "USB_A3", "USB_A4"}
            and not {"USB_HUB", "USB_CTL"} <= active
        ):
            raise ValueError("missing hub")
        if active & {"USB_C1", "USB_C2"} and "PD_CTL" not in active:
            raise ValueError("missing PD policy")
        if active & {"SSD1", "SSD2", "RADIO", "PCIE"} and "REFCLK" not in active:
            raise ValueError("missing clock")
        if meta["state"] in ("STANDBY", "INIT", "MV", "HV", "DRAIN") and any(
            table[s][id]["rail"] == "IO" for id in active
        ):
            raise ValueError("early or late switched load")
    return states, table


def forecast(source, folder):
    """Freeze independent scenario and heat expectations from load inputs only."""
    states, table = snapshot_tables(source)
    rows = []
    for s, controls in states.items():
        for point, eff in (("low", 0.95), ("mid", 0.90), ("high", 0.85)):
            watts = {rail: Decimal(0) for rail in RAILS}
            exported = Decimal(0)
            for r in table[s].values():
                if r["ownership"] != "LOAD":
                    continue
                x = number(r[point + "_W"])
                watts[r["rail"]] += x
                if r["location"] == "external":
                    exported += x
            for v in (19, 24, 28):
                for t in (0, 25, 40, 50):
                    out = oracle(watts, v=v, temp=t, eta=eff)
                    if controls["feed"] == "STORAGE":
                        cabinet = out["bus_W"] - float(exported)
                        for f in (
                            "adapter_W",
                            "current_A",
                            "rating_W",
                            "margin_W",
                            "feed_W",
                        ):
                            out.pop(f)
                    else:
                        cable = out["current_A"] ** 2 * 0.04 * (1 + 0.00393 * (t - 25))
                        cabinet = out["adapter_W"] - float(exported) - cable
                    p = float(watts["HV"] + watts["MV"])
                    heat = dict(
                        module_heat_W=p,
                        enclosure_heat_W=cabinet,
                        carrier_heat_W=cabinet - p,
                    )
                    if p:
                        heat["theta_K_W"] = (80 - t) / p
                    rows.append(
                        dict(
                            key=[s, point, v, t],
                            feed=controls["feed"],
                            budget=out,
                            thermal=heat,
                        )
                    )
    watched = [
        "LOAD_REGISTER",
        "LOAD_COVERAGE",
        "OPERATING_SCENARIOS",
        "SIMULTANEITY_MATRIX",
    ]
    path = folder / "forecast.json"
    save(
        path,
        dict(hashes={n: digest(source / (n + ".csv")) for n in watched}, rows=rows),
    )
    print(len(rows), digest(path))


def grid_check(folder, source, path, kind, expected_digest):
    forecast = folder / "forecast.json"
    if digest(forecast) != expected_digest:
        raise ValueError("forecast changed")
    data = json.loads(forecast.read_text())
    if any(digest(source / (n + ".csv")) != h for n, h in data["hashes"].items()):
        raise ValueError("stale forecast")
    expect = {}
    for r in data["rows"]:
        s, point, v, t = r["key"]
        key = s, point, None if r["feed"] == "STORAGE" else v, t
        # Loss of source has no adapter voltage. Collapse only identical predictions.
        if key in expect and r[kind] != expect[key][kind]:
            raise ValueError("storage voltage dependence")
        expect[key] = r
    rows = csv_rows(path)
    worst = defaultdict(float)
    seen = set()
    anomalies = []
    for r in rows:
        key = (
            r["scenario"],
            r["point"],
            None if r["voltage_V"] == "NA" else float(r["voltage_V"]),
            float(r["temperature_C"]),
        )
        if key not in expect or key in seen:
            raise ValueError("unexpected grid row " + repr(key))
        seen.add(key)
        target = expect[key][kind]
        errors = compare(r, target)
        if r.get("feed", expect[key]["feed"]) != expect[key]["feed"]:
            errors["feed"] = "plane"
        if errors:
            anomalies.append([key, errors])
        else:
            for field, val in target.items():
                worst[field] = max(worst[field], abs(float(r[field]) - val))
    report = dict(
        rows=len(rows),
        expected=len(expect),
        abs_limit=ABS,
        rel_limit=REL,
        source_digest=expected_digest,
        answer_digest=digest(path),
        discrepancies=anomalies,
        abs_error_max=worst,
        missing=sorted(expect.keys() - seen),
    )
    save(folder / (kind + "-check.json"), report)
    print(len(rows), len(anomalies), dict(worst))
    if anomalies or set(expect) != seen:
        raise ValueError("scenario disagreement")


def sharing_cases():
    """Blind KVL/KCL solution for N-1 equal paths and one outlier.

    All branches have equal terminal drop. Ordinary current j and special
    current j*(Rordinary/Rspecial) add to the injected current.
    """
    from fractions import Fraction as F

    expectations = []
    for n in [8, 10]:
        for special in [F(1, 100), F(4, 100)]:
            nominal = F(3, 100)
            amps = F(12, 5)
            common = amps / (n - 1 + nominal / special)
            outlier = amps - (n - 1) * common
            drop = common * nominal
            hottest = max(common, outlier)
            answers = dict(
                peak_A=hottest,
                min_A=min(common, outlier),
                sum_A=amps,
                drop_V=drop,
                loss_W=amps * drop,
                peak_W=hottest * drop,
            )
            expectations.append(
                dict(
                    operation="parallel",
                    input=["2.4", [str(float(special))] + ["0.03"] * (n - 1)],
                    expected={k: float(x) for k, x in answers.items()},
                )
            )
    for length, plus, minus, temp in [
        (2, ".01", ".01", 0),
        (2, ".008", ".012", 50),
        (1, ".009", ".015", 25),
    ]:
        copper = length * (F(plus) + F(minus)) * (1 + F(393, 100000) * (temp - 25))
        expectations.append(
            dict(
                operation="loop",
                input=[length, plus, minus, temp],
                expected=dict(
                    wire=float(copper), inlet=0.010, protection=0.012, board=0.008
                ),
            )
        )
    return expectations


def sharing_check(folder):
    import subprocess
    import sys

    data = folder / "sharing.json"
    if digest(data) != SHARING_DIGEST:
        raise ValueError("sharing expectations changed")
    cases = json.loads(data.read_text())
    code = """import json,sys
from decimal import Decimal as D
import distribution as candidate
rows=[]
for task,params in json.load(sys.stdin):
    if task=='parallel':
        row=candidate.parallel(D(params[0]),list(map(D,params[1])))
    else:
        row=candidate.loop(*map(D,params))
    rows.append({k:str(v) for k,v in row.items()})
print(json.dumps(rows))
"""
    reply = subprocess.check_output(
        [sys.executable, "-B", "-c", code],
        input=json.dumps([(r["operation"], r["input"]) for r in cases]),
        text=True,
        cwd=Path(__file__).resolve().parent,
    )
    replies = json.loads(reply)
    diffs = [compare(a, b["expected"]) for a, b in zip(replies, cases, strict=True)]
    print(diffs)
    save(
        folder / "sharing-check.json",
        dict(cases=len(cases), responses=replies, errors=diffs),
    )
    if any(diffs):
        raise ValueError("distribution disagreement")


SHARING_DIGEST = "1894515f04e5534ed038a7f43a40943e0b46d5d0e9a4fc37d0a0203fbb91c35f"

FORECAST_DIGEST = "a56496e2483d6cd6e13657ec41314873ada58a78f556cd0e956dc682d116cd43"


def main():
    import argparse

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "operation",
        choices=["freeze", "controls", "sharing", "budget", "thermal", "hold"],
    )
    p.add_argument(
        "directory",
        type=Path,
        help="Fresh private directory for reference set and all reports",
    )
    p.add_argument(
        "answer",
        nargs="?",
        type=Path,
        help="For budget, thermal and hold, candidate CSV",
    )
    args = p.parse_args()
    folder = args.directory
    source = Path(__file__).resolve().parents[3] / "engineering/power/budget"
    if args.operation == "freeze":
        freeze(folder)
        save(folder / "sharing.json", sharing_cases())
        forecast(source, folder)
    elif args.operation == "controls":
        controls(folder)
    elif args.operation == "sharing":
        sharing_check(folder)
    elif not args.answer:
        p.error("missing candidate CSV")
    elif args.operation == "hold":
        hold_check(folder, args.answer)
    else:
        grid_check(folder, source, args.answer, args.operation, FORECAST_DIGEST)


if __name__ == "__main__":
    main()
