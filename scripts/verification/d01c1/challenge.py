"""Frozen R2 controls. Exercise real forecast records, no production solver imports.

Run with PYTHONPATH=scripts/verification python3 -m d01c1.challenge.
Mutations are in memory only. Only the controls file supplies expected outcomes.
"""

import json
from collections import Counter
from decimal import Context, Decimal as D, localcontext
from functools import partial
from hashlib import sha256
from pathlib import Path

from . import flow, interfaces, roots

CONTROLS = Path(__file__).with_name("challenge_controls.json")
LOCK = "3319807ebb876784f7c172c289280bee3c80378a46c8cb1af8c216f8a6bd48c7"
OUTCOMES = ("VALID", "INVALID", "UNSUPPORTED", "INDETERMINATE", "INSUFFICIENT_EVIDENCE")
NEAR = D("0.99999999999999999999")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def equal(x, y, reason):
    require(abs(x - y) <= D("2e-22") * max(1, abs(y)), reason)


def check_record(reference, edits=None, *, units=("V", "A", "ohm"), legs=(2, 2)):
    """Audit selected DC identities before checking residual fields against the freeze inputs."""
    row = reference | (edits or {})
    require(units == ("V", "A", "ohm"), "feed SI units")
    require(legs == (2, 2), "physical cable requires supply and return")  # metres
    require(row["actual_W"] == "UNKNOWN", "unknown demand")
    require(0 < row["eta"] <= 1, "efficiency")
    for rail in flow.RAILS:
        bias = D(".15") if row[rail + "_W"] and rail != "INPUT" else D(0)
        require(row[rail + "_bias_W"] == bias, rail + " controller bias")
    equal(row["contact_W"], row["HV_contact_W"] + row["MV_contact_W"], "connector loss")
    equal(row["external_W"], reference["external_W"], "export ownership")
    if reference["feed"] == "STORAGE":
        require(row["plane"] == "protected bus", "stored-energy reference")
        require(row["adapter_W"] == "NA" and row["feed"] == "STORAGE", "adapter absent")
        equal(row["energy_J"], row["bus_W"] * row["duration_s"], "stored energy")
    else:
        v, i = row["voltage_V"], row["current_A"]
        loop = D(".04") * (1 + D(".00393") * (row["temperature_C"] - 25))
        root = roots.solve(v, loop + D(".03"), row["bus_W"])
        equal(i, root.current_A, "lower-current branch")
        equal(row["wire_W"], loop * i**2, "cable loss")
        equal(row["rating_W"], v * i * D("1.25"), "single reserve")
        equal(row["margin_W"], 240 - row["rating_W"], "terminal margin")

    # Exercise the same keyed comparison as the recovered CSV audit, including
    # fields outside the explicit identities above. Extra forecast columns have
    # no counterpart in the original D01-B table.
    pred = {k: str(v) for k, v in reference.items()}
    answer = {k: str(v) for k, v in row.items() if k not in flow.EXTRA}
    report = flow.audit([pred], [answer])
    require(not report["discrepancies"], "stale or inconsistent output")


def check_loads(event, loads, *, remove=False, duplicate=False, change=None):
    rows = [r.copy() for r in loads]
    if remove or duplicate:
        consumer = next(r for r in rows if r["id"] == "CPU_HV")
        if remove:
            rows.remove(consumer)
        if duplicate:
            rows.append(consumer.copy())
    if change:
        key, edits = change
        next(r for r in rows if r["id"] == key).update(edits)
    require(len(rows) == len({r["id"] for r in rows}) == 63, "consumer inventory")
    require(all(r["scenario"] == event["id"] for r in rows), "state association")
    for r in rows:
        if r["id"] in ("CPU_HV", "CPU_MV"):
            require(r["rail"] == r["id"][4:], "module supply")
    flow.output(event, rows, "high", D(".85"))


def check_source(evidence, data):
    if evidence is None:
        return "INSUFFICIENT_EVIDENCE", "missing source digest"
    require(evidence == flow.SOURCES["LOAD_REGISTER"], "unrecognized source digest")
    require(sha256(data).hexdigest() == evidence, "changed frozen bytes")


def assess(
    query,
    *,
    split="SENSITIVITY_CASE",
    contact_basis="UNKNOWN",
    current_A=None,
    credited=(),
    demand="UNKNOWN",
):
    """Differentiate use of assumptions from unsupported hardware claims."""
    require(split == "SENSITIVITY_CASE", "unverified rail allocation")
    require(not credited, "no extra J62 return credit")
    require(contact_basis == "UNKNOWN", "no qualified continuous contact rating")
    require(current_A is None, "no evidenced operating current")
    if query == "demand" and demand == "UNKNOWN":
        return "INDETERMINATE", "consumer demand unknown"
    if query == "current" and current_A is None:
        return "INDETERMINATE", "operating current unknown"
    if query in ("release", "stability"):
        return "UNSUPPORTED", "outside static arithmetic"
    require(query == "screen", "unknown scope")


def alternative_split():
    # An independent 60/40 sensitivity keeps the total at 60 W.
    hv, mv = D(36) / 12, D(24) / 5
    for i, n in ((hv, 39), (mv, 10), (hv + mv, 20)):
        peak, loss = flow.contacts(i, n)
        expected = D("1.25") * i / n
        equal(peak, expected, "unequal site")
        equal(
            loss,
            D(".03") * (expected**2 + (i - expected) ** 2 / (n - 1)),
            "site dissipation",
        )


def near_fold(current):
    equal(current, roots.solve(2, 1, NEAR).current_A, "near-fold current")


def cases():
    rows = flow.forecast()

    def record(sid):
        return next(
            r
            for r in rows
            if r["scenario"] == sid
            and r["point"] == "high"
            and r["temperature_C"] == 50
            and r["voltage_V"] in (19, "NA")
        )

    n = record("S12")
    storage = record("S19")
    nominal = partial(check_record, n)
    events = {e["id"]: e for e in flow.read(flow.BASE / "OPERATING_SCENARIOS.csv")}
    matrix = flow.read(flow.BASE / "SIMULTANEITY_MATRIX.csv")

    def loads(sid):
        return [r for r in matrix if r["scenario"] == sid]

    inventory = partial(check_loads, events["S12"], loads("S12"))
    screen = partial(
        interfaces.screen,
        config=1,
        roots=[("C4", 4)],
        devices=1,
        usb=[1, 2],
        ss_ports=6,
        hub=True,
    )
    data = (flow.BASE / "LOAD_REGISTER.csv").read_bytes()
    evidence = flow.SOURCES["LOAD_REGISTER"]
    # Prove the base witnesses for reference and inventory mutations work
    # before classifying individual failures. Never accept a disabled checker.
    inventory()
    check_loads(events["S20"], loads("S20"))
    check_source(evidence, data)
    assess("screen")
    # Binary64 rounds P to the fold. Do not use this as a reference.
    rounded = D.from_float(1 - (1 - float(NEAR)) ** 0.5)
    return {
        "nominal": nominal,
        "alternative_split": alternative_split,
        "storage_only": partial(check_record, storage),
        "shared_roots": partial(
            screen, fanout=2, devices=2, classification=interfaces.HYPOTHETICAL
        ),
        "ideal_math": partial(roots.solve, 24, 0, 240),
        "high_demand_screen": partial(check_record, record("S13")),
        "shed_storage": partial(check_record, record("S20")),
        "zero_load": partial(roots.solve, 19, ".07", 0),
        "near_fold_precise": partial(near_fold, flow.solve(2, 1, NEAR)[2]),
        "zero_resources": partial(
            screen, roots=[], devices=0, usb=[], ss_ports=0, hub=False
        ),
        "at_current_limit": partial(roots.solve, 24, ".07", "187.52", limit_A=8),
        "standby": partial(check_record, record("S01")),
        "voltage_units": partial(nominal, units=("mV", "A", "ohm")),
        "current_units": partial(nominal, units=("V", "mA", "ohm")),
        "resistance_units": partial(nominal, units=("V", "A", "mohm")),
        "missing_return": partial(nominal, legs=(2, 0)),
        "negative_resistance": partial(roots.solve, 24, "-.01", 10),
        "efficiency": partial(nominal, dict(eta=D("1.01"))),
        "zero_efficiency": partial(nominal, dict(eta=0)),
        "bias": partial(nominal, dict(HV_bias_W=0)),
        "duplicate_bias": partial(nominal, dict(HV_bias_W=n["HV_bias_W"] * 2)),
        "wrong_root": partial(
            nominal, dict(current_A=n["low_branch_A"], terminal_V=n["low_branch_V"])
        ),
        "source_plane": partial(check_record, storage, dict(plane="")),
        "storage_as_adapter": partial(
            check_record, storage, dict(feed="ADAPTER", adapter_W=storage["bus_W"])
        ),
        "double_cable": partial(nominal, dict(wire_W=n["wire_W"] * 2)),
        "double_contact": partial(nominal, dict(contact_W=n["contact_W"] * 2)),
        "double_reserve": partial(nominal, dict(rating_W=n["rating_W"] * D("1.25"))),
        "unknown_zero": partial(nominal, dict(actual_W=0)),
        "export_as_local": partial(
            nominal, dict(external_W=0, carrier_W=n["carrier_W"] + n["external_W"])
        ),
        "infinite_demand": partial(roots.solve, 19, ".07", D("Infinity")),
        "nan_demand": partial(roots.solve, 19, ".07", D("NaN")),
        "near_fold_rounded": partial(near_fold, rounded),
        "storage_activation": partial(
            check_loads,
            events["S20"],
            loads("S20"),
            change=("USB_A1", dict(activation="ON", high_W="4.5")),
        ),
        "false_evidence": partial(check_source, "0" * 64, data),
        "stale_input": partial(check_source, evidence, data + b"\n"),
        "stale_scenario": partial(check_loads, events["S13"], loads("S12")),
        "fractional_device": partial(
            screen, fanout=2.5, devices=2.5, classification=interfaces.HYPOTHETICAL
        ),
        "string_flag": partial(screen, hub="False"),
        "missing_consumer": partial(inventory, remove=True),
        "duplicate_load": partial(inventory, duplicate=True),
        "supply": partial(inventory, change=("CPU_MV", dict(rail="HV"))),
        "split_as_fact": partial(assess, "screen", split="VERIFIED"),
        "invalid_allocation": partial(inventory, change=("CPU_HV", dict(high_W="-1"))),
        "controller_overbooked": partial(
            screen, roots=[("C4", 4), ("C4", 4)], devices=2
        ),
        "wrong_capacity": partial(nominal, dict(margin_W=300 - n["rating_W"])),
        "no_root": partial(roots.solve, 24, ".1", 1441),
        "unsupported_current": partial(assess, "screen", current_A=1),
        "fold": partial(roots.solve, 24, ".1", 1440),
        "contact_omitted": partial(nominal, dict(contact_W=0)),
        "reserve_omitted": partial(nominal, dict(rating_W=n["adapter_W"])),
        "insufficient_current": partial(
            roots.solve, 24, ".07", "187.52", limit_A="7.99"
        ),
        "ground_credit": partial(assess, "screen", credited=("J62",)),
        "absolute_as_normal": partial(
            assess, "screen", contact_basis="ABSOLUTE_MAXIMUM"
        ),
        "omitted_return_heat": partial(
            nominal, dict(contact_W=n["contact_W"] - n["return_W"])
        ),
        "duplicate_case": partial(flow.index, [n, n]),
        "stale_output": partial(nominal, dict(duration_s=storage["duration_s"])),
        "production_release": partial(assess, "release"),
        "dynamic_stability": partial(assess, "stability"),
        "unmeasured_demand": partial(assess, "demand", demand=n["actual_W"]),
        "unspecified_current": partial(assess, "current"),
        "missing_evidence": partial(check_source, None, data),
    }


def run():
    raw = CONTROLS.read_bytes()
    require(sha256(raw).hexdigest() == LOCK, "challenge controls changed")
    policy = json.loads(raw)
    with localcontext(Context(prec=58)):
        probes = cases()
        names = [key for kind in OUTCOMES for key in policy[kind]]
        require(
            len(names) == len(set(names)) and set(names) == set(probes),
            "control coverage",
        )
        results = []
        for kind in OUTCOMES:
            for name in policy[kind]:
                try:
                    value = probes[name]()
                except ValueError as exc:
                    actual, reason = "INVALID", str(exc)
                else:
                    if isinstance(value, dict):
                        require(
                            value["hardware"] == "DENIED"
                            and value["mapping"] == interfaces.HOLD,
                            "interface release",
                        )
                    actual, reason = (
                        value if isinstance(value, tuple) else ("VALID", "accepted")
                    )
                results.append(
                    dict(id=name, expected=kind, actual=actual, reason=reason)
                )
    errors = [r for r in results if r["expected"] != r["actual"]]
    return dict(
        lock=LOCK,
        observed=dict(Counter(r["actual"] for r in results)),
        false_acceptances=sum(r["actual"] == "VALID" for r in errors),
        false_rejections=sum(r["expected"] == "VALID" for r in errors),
        unexpected=[r["id"] for r in errors],
        results=results,
    )


if __name__ == "__main__":
    report = run()
    print(json.dumps(report, indent=2, sort_keys=True))
    if report["unexpected"]:
        raise SystemExit(1)
