"""D01-B-R1 adversarial validation.

The independent verifier imports no primary numerical implementation. Candidate
input and execution checks run in a separate process. Output corruptions are
applied only to copies, then passed to explicit physical consistency checks.
Use Python without -O and a fresh private directory for each invocation.
"""

import argparse
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve()
A = HERE.parents[3] / "engineering/power/budget"
ATOL = 1e-8
RTOL = 1e-9
ACCEPT, REJECT, UNKNOWN, UNSUPPORTED = (
    "ACCEPT",
    "REJECT",
    "INDETERMINATE",
    "UNSUPPORTED",
)

# The first line per group lists valid controls. The second lists corruptions.
# Every quantity below is an analytic fixture, never a supplier constraint.
SPEC = [
    (
        "inventory",
        "original",
        "missing duplicate misrail bad_unit stale no_temperature zero_unknown promoted stress_input overallocate",
    ),
    (
        "scenario",
        "original",
        "slot_radio missing_switch port_collision wrong_port double_clock disabled_demand",
    ),
    (
        "quantity",
        "volts amps ohms",
        "voltage_unit current_unit resistance_unit stress_alias",
    ),
    (
        "numerics",
        "lossless near_fold",
        "above_fold exact_fold negative bad_eta ideal_eta sv nonfinite",
    ),
    (
        "physical",
        "pair",
        "missing_return missing_forward no_length negative_resistance too_long",
    ),
    ("storage", "valid", "reversed no_window excess_efficiency"),
    ("wave", "uniform", "reversed duplicate_time not_finite missing_stop wrong_signal"),
    (
        "dc_output",
        "valid",
        "low_branch half_loop wrong_plane no_guard double_loss twice_reserve energy_error missing_return claimed_total",
    ),
    ("contact_output", "valid", "group_guarantee missing_ground unqualified_hot"),
    ("hold_output", "valid", "linear_formula no_factor_two wrong_energy"),
    (
        "heat_output",
        "valid",
        "exported_inside repeat_conversion cable_omitted warm_ambient",
    ),
]


def expected():
    cases = {
        f"{group}/{name}": verdict
        for group, good, bad in SPEC
        for names, verdict in [(good, ACCEPT), (bad, REJECT)]
        for name in names.split()
    }
    cases.update({"numerics/unknown": UNKNOWN, "contact_output/release": UNSUPPORTED})
    return cases


def encode(value):
    return (
        json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n"
    ).encode()


def write(path, obj):
    with path.open("xb") as f:
        f.write(encode(obj))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def freeze(folder):
    folder.mkdir(exist_ok=False, parents=True)
    write(
        folder / "expectations.json",
        dict(
            cases=expected(),
            absolute=ATOL,
            relative=RTOL,
            harness=sha(HERE.read_bytes()),
        ),
    )
    digest = sha((folder / "expectations.json").read_bytes())
    with (folder / "expectations.sha").open("x") as f:
        f.write(digest + "  expectations.json\n")
    print(digest)


def load_frozen(folder):
    binary = (folder / "expectations.json").read_bytes()
    if sha(binary) != (folder / "expectations.sha").read_text().split()[0]:
        raise ValueError("unsealed expectations")
    doc = json.loads(binary)
    if doc["harness"] != sha(HERE.read_bytes()) or doc["cases"] != expected():
        raise ValueError("changed harness or cases")
    return doc["cases"]


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def equals(x, y, reason):
    require(
        math.isfinite(x) and math.isfinite(y) and abs(x - y) <= ATOL + RTOL * abs(y),
        reason,
    )


def candidate(group, name):
    """Independent test stimuli, evaluated only by this separate candidate process."""
    if group == "inventory":
        import inventory

        rows = inventory.read(A / "LOAD_REGISTER.csv")
        target = next(r for r in rows if r["id"] == "CPU_MV")
        if name == "missing":
            rows.remove(target)
        elif name == "duplicate":
            rows.append(target.copy())
        elif name == "overallocate":
            next(r for r in rows if r["id"] == "USB_A4")["high_W"] = "40"
        elif name != "original":
            target.update(
                {
                    "misrail": {"rail": "HV"},
                    "bad_unit": {"unit": "kW"},
                    "stale": {"revision": "superseded"},
                    "no_temperature": {"ambient_max_C": ""},
                    "zero_unknown": {"continuous_W": "0"},
                    "promoted": {
                        "classification": "VERIFIED_REQUIREMENT",
                        "verification": "VERIFIED",
                    },
                    "stress_input": {
                        "source": "EL006",
                        "continuous_W": "30",
                        "classification": "VERIFIED_REQUIREMENT",
                    },
                }[name]
            )
        inventory.validate(rows)
    elif group == "scenario":
        import scenarios

        inv, cases, matrix = [
            scenarios.read(A / (p + ".csv"))
            for p in ("LOAD_REGISTER", "OPERATING_SCENARIOS", "SIMULTANEITY_MATRIX")
        ]
        case = {r["id"]: r for r in cases}
        if name == "slot_radio":
            case["S12"]["active"] += " PCIE RADIO"
        elif name == "missing_switch":
            case["S13"]["active"] = case["S13"]["active"].replace("PCIE_SWITCH", "")
        elif name == "port_collision":
            case["S12"]["active"] += " HDMI"
        elif name == "wrong_port":
            case["S11"]["active"] += " SINK"
        elif name == "double_clock":
            matrix.append(
                next(
                    r for r in matrix if r["id"] == "REFCLK" and r["scenario"] == "S12"
                )
            )
        elif name == "disabled_demand":
            next(r for r in matrix if r["scenario"] == "S01" and r["id"] == "SSD1")[
                "high_W"
            ] = "10"
        scenarios.validate(cases, matrix, inv)
    elif group == "quantity":
        sys.path.insert(0, str(HERE.parents[1]))
        import flow

        if name == "stress_alias":
            key = "REQ-PWR-0006"
            flow.value((6, "A", key), "A", "VERIFIED", {key: (6, "A", "OPERATING")})
        else:
            observed, required = {
                "volts": ("V", "V"),
                "amps": ("mA", "A"),
                "ohms": ("mohm", "ohm"),
                "voltage_unit": ("W", "V"),
                "current_unit": ("V", "A"),
                "resistance_unit": ("mA", "ohm"),
            }[name]
            flow.value(flow.sensitivity(1, observed), required)
    elif group == "numerics":
        import model

        rails = dict(INPUT=1, AO=1, IO=8, HV=12, MV=5)
        if name == "lossless":
            current, high, low = model.feed(120, 24, 0)
            if (current, high, low) != (5, 24, None):
                raise ArithmeticError("incorrect zero-loss root")
        elif name in ("near_fold", "exact_fold", "above_fold"):
            p = {"near_fold": "99.999999", "exact_fold": 100, "above_fold": 101}[name]
            i, y, z = model.feed(p, 20, 1)
            if name == "near_fold" and abs(float(i) - 9.999) > 1e-9:
                raise ArithmeticError("incorrect high-voltage branch")
        else:
            if name == "sv":
                rails["SYS_VIN_SV"] = 1
            elif name in ("negative", "unknown", "nonfinite"):
                rails["HV"] = {"negative": -1, "unknown": None, "nonfinite": "NaN"}[
                    name
                ]
            eta = {"bad_eta": 1.01, "ideal_eta": 1}.get(name, 0.9)
            if model.solve(rails, eta=eta) is None:
                return UNKNOWN
    elif group == "physical":
        import distribution

        probes = {
            "pair": (2, 0.01, 0.01),
            "missing_return": (2, 0.01, 0),
            "missing_forward": (2, 0, 0.01),
            "no_length": (0, 0.01, 0.01),
            "negative_resistance": (2, 0.01, -0.01),
            "too_long": (2.5, 0.01, 0.01),
        }
        distribution.loop(*probes[name], 25)
    elif group == "storage":
        import transients

        top, end, eta = {
            "valid": (24, 16, 0.9),
            "reversed": (16, 24, 0.9),
            "no_window": (16, 16, 0.9),
            "excess_efficiency": (24, 16, 1.01),
        }[name]
        transients.hold(240, 0.020, top, end, eta)
    elif group == "wave":
        import transients

        # 24 V supply, 10 A, 0.1 ohm loop over the 2 ms path fixture.
        wave = [(i * 0.0001, 23.0) for i in range(21)]
        if name == "reversed":
            wave[6], wave[7] = wave[7], wave[6]
        elif name == "duplicate_time":
            wave[7] = wave[6]
        elif name == "missing_stop":
            wave.pop()
        elif name == "wrong_signal":
            wave[7] = (0.0007, 24.0)
        elif name == "not_finite":
            wave[7] = (0.0007, float("nan"))
        transients.verify_wave("path", wave, 0.0001)
    else:
        raise KeyError(group)
    return ACCEPT


def dc(row):
    """Validate both receiving and source terminal equations and one reserve."""
    x = row
    require(x["plane"] == "adapter" and x["actual_W"] == "UNKNOWN", "evidence or plane")
    require(
        x["terminal_V"] > x["voltage_V"] / 2 and x["current_A"] >= 0, "wrong branch"
    )
    equals(x["adapter_W"], x["voltage_V"] * x["current_A"], "adapter power")
    equals(x["bus_W"], x["terminal_V"] * x["current_A"], "bus power")
    equals(x["adapter_W"], x["bus_W"] + x["feed_W"], "feed loss")
    equals(
        x["feed_W"],
        sum(x[k + "_W"] for k in ["board", "protection", "inlet", "wire"]),
        "physical loop",
    )
    equals(
        x["wire_W"],
        x["current_A"] ** 2 * 0.04 * (1 + 0.00393 * (x["temperature_C"] - 25)),
        "copper loop",
    )
    equals(
        x["bus_W"],
        x["load_W"] + x["contact_W"] + x["conversion_W"] + x["bias_W"],
        "stage partition",
    )
    equals(x["rating_W"], 1.25 * x["adapter_W"], "reserve applied once")
    equals(x["energy_J"], x["duration_s"] * x["adapter_W"], "pulse energy")
    equals(x["contact_W"], x["MV_contact_W"] + x["HV_contact_W"], "return allocation")
    if x["HV_A"] + x["MV_A"] > 0:
        require(x["return_W"] > 0, "missing return")


def contact(row):
    require(
        row["rating"] == "SENSITIVITY" and row["j62"] == "EXCLUDED",
        "capacity or grounding",
    )
    require(row["returns"] > 0, "return absent")
    equals(
        row["peak_A"], row["factor"] * row["current_A"] / row["sites"], "peak estimate"
    )
    equals(row["peak_W"], row["peak_A"] ** 2 * row["ohm"], "hot contact")
    if row["request"] == "release":
        return UNSUPPORTED
    return ACCEPT


def bridge(row):
    equals(
        row["delivered_J"], row["delivered_W"] * row["duration_s"], "delivered energy"
    )
    equals(
        row["delivered_J"],
        0.5
        * row["nominal_F"]
        * (row["initial_open_V"] ** 2 - row["terminal_floor_V"] ** 2),
        "ideal stored energy",
    )


def thermal(row):
    equals(
        row["adapter_W"],
        row["enclosure_heat_W"] + row["external_W"] + row["wire_W"],
        "enclosure boundary",
    )
    equals(
        row["enclosure_heat_W"],
        row["carrier_heat_W"] + row["module_heat_W"],
        "thermal partition",
    )
    equals(
        row["theta_K_W"] * row["module_heat_W"], 80 - row["temperature_C"], "TTP screen"
    )


def fixture(group):
    if group == "dc_output":
        # 10 A through a 70 mΩ path at 25 °C. 0.07 W allocated contact loss.
        return dict(
            plane="adapter",
            actual_W="UNKNOWN",
            voltage_V=24,
            terminal_V=23.3,
            current_A=10,
            bus_W=233,
            adapter_W=240,
            rating_W=300,
            feed_W=7,
            wire_W=4,
            inlet_W=1,
            protection_W=1.2,
            board_W=0.8,
            temperature_C=25,
            duration_s=0.02,
            energy_J=4.8,
            contact_W=0.07,
            HV_contact_W=0.04,
            MV_contact_W=0.03,
            return_W=0.02,
            HV_A=3,
            MV_A=2,
            load_W=209.09,
            conversion_W=23.24,
            bias_W=0.60,
        )
    if group == "contact_output":
        return dict(
            rating="SENSITIVITY",
            request="screen",
            j62="EXCLUDED",
            returns=20,
            sites=10,
            current_A=6,
            factor=1.25,
            peak_A=0.75,
            ohm=0.04,
            peak_W=0.0225,
        )
    if group == "hold_output":
        return dict(
            delivered_W=240,
            duration_s=0.020,
            delivered_J=4.8,
            nominal_F=0.03,
            initial_open_V=24,
            terminal_floor_V=16,
        )
    if group == "heat_output":
        return dict(
            adapter_W=240,
            external_W=60,
            wire_W=4,
            enclosure_heat_W=176,
            module_heat_W=60,
            carrier_heat_W=116,
            temperature_C=50,
            theta_K_W=0.5,
        )
    raise KeyError(group)


def attack(group, name):
    row = fixture(group)
    edits = dict(
        low_branch={"terminal_V": 0.7},
        half_loop={"wire_W": 2},
        wrong_plane={"plane": "bus"},
        no_guard={"protection_W": 0},
        double_loss={"bus_W": 256.24},
        twice_reserve={"rating_W": 375},
        energy_error={"energy_J": 4.6},
        missing_return={"return_W": 0},
        claimed_total={"actual_W": 240},
        group_guarantee={"rating": "GUARANTEED"},
        missing_ground={"returns": 0},
        unqualified_hot={"peak_W": 0.018},
        release={"request": "release"},
        linear_formula={"nominal_F": 0.6},
        no_factor_two={"nominal_F": 0.015},
        wrong_energy={"delivered_J": 0.48},
        exported_inside={"enclosure_heat_W": 236, "carrier_heat_W": 176},
        repeat_conversion={"carrier_heat_W": 139.24},
        cable_omitted={"wire_W": 0},
        warm_ambient={"temperature_C": 25},
    )
    if name != "valid":
        row.update(edits[name])
    return {
        "dc_output": dc,
        "contact_output": contact,
        "hold_output": bridge,
        "heat_output": thermal,
    }[group](row) or ACCEPT


def exercise(fn, case):
    try:
        code = fn(*case.split("/"))
        return dict(code=code)
    except ValueError as exc:
        return dict(code=REJECT, reason=str(exc))
    except Exception as exc:
        return dict(code="ERROR", reason=repr(exc))


def assess(answers, labels):
    require(answers.keys() == labels.keys(), "missing or extra case")
    metrics = {
        "correct_accepted": 0,
        "incorrect_rejected": 0,
        "false_acceptances": 0,
        "false_rejections": 0,
        "unsupported": 0,
        "indeterminate": 0,
        "errors": 0,
    }
    problems = []
    for key, label in labels.items():
        got = answers[key]["code"]
        if label == got:
            bucket = {
                ACCEPT: "correct_accepted",
                REJECT: "incorrect_rejected",
                UNKNOWN: "indeterminate",
                UNSUPPORTED: "unsupported",
            }[label]
        else:
            problems.append(key)
            bucket = {ACCEPT: "false_acceptances", REJECT: "false_rejections"}.get(
                got, "errors"
            )
        metrics[bucket] += 1
    return dict(metrics=metrics, problems=problems)


def run(folder, output):
    cases = load_frozen(folder)
    output.mkdir(exist_ok=False, parents=True)
    external = [k for k in cases if "_output/" not in k]
    received = subprocess.check_output(
        [sys.executable, "-B", str(HERE), "--child"],
        text=True,
        input=json.dumps(external),
    )
    replies = json.loads(received)
    output_only = {k: exercise(attack, k) for k in cases if k not in external}
    replies.update(output_only)
    score = assess(replies, cases)
    report = dict(
        **score,
        checks=replies,
        primary=assess(
            {k: replies[k] for k in external}, {k: cases[k] for k in external}
        ),
        independent_outputs=assess(output_only, {k: cases[k] for k in output_only}),
        frozen=sha((folder / "expectations.json").read_bytes()),
        inputs={p.name: sha(p.read_bytes()) for p in HERE.parent.glob("*.py")},
    )
    write(output / "results.json", report)
    print(score)
    require(not score["problems"], "unexpected outcomes")
    return report


if __name__ == "__main__":
    if sys.argv[1:] == ["--child"]:
        print(json.dumps({k: exercise(candidate, k) for k in json.load(sys.stdin)}))
    else:
        parser = argparse.ArgumentParser()
        parser.add_argument("action", choices=["freeze", "run"])
        parser.add_argument("folder", type=Path)
        parser.add_argument("output", nargs="?", type=Path)
        args = parser.parse_args()
        if args.action == "freeze":
            freeze(args.folder)
        elif args.output is not None:
            run(args.folder, args.output)
        else:
            parser.error("fresh destination required")
