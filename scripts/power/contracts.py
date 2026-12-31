"""Generate controlled views from existing EL, subsystem and policy records."""

import csv, os, json, hashlib
from pathlib import Path
from collections import Counter
from graphlib import TopologicalSorter

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / "engineering/power"
R = ROOT / "engineering/requirements"
E = R / "A05R2_ELECTRICAL_LIMITS.csv"
REG = R / "database/subsystem_registry.csv"


def read(p):
    with open(p, newline="") as f:
        return list(csv.DictReader(f))


def write(p, rows):
    with open(p, "w", newline="") as f:
        d = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        d.writeheader()
        d.writerows(rows)


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def evidence():
    return {
        str(p.relative_to(ROOT)): sha(p)
        for p in [
            E,
            REG,
            R / "database/requirements.csv",
            R / "database/requirement_sources.csv",
            ROOT / "validation/A06V_power_review.csv",
            ROOT / "validation/C04B2_manufacturer_requirements.csv",
            ROOT / "engineering/reviews/A06-V_CRITICAL_FINDINGS.md",
            ROOT / "engineering/reviews/C04-B2_ELECTRICAL_CONTACT_ANALYSIS.md",
        ]
    }


def check_evidence(lock=None):
    if lock is None:
        lock = json.loads((A / "evidence.lock.json").read_text())
    check(lock == evidence(), "stale public evidence")
    cross = {r["requirement_id"]: r for r in read(R / "database/requirements.csv")}
    for r in read(E):
        id = int(r["limit_id"][2:])
        if id not in [1, 2, 3, 4, 5, 6, 7, 8, 12, 13, 14, 15]:
            continue
        q = cross[f"REQ-PWR-{id:04}"]
        check(
            q["parameter"] == r["parameter"]
            and q["unit"] == r["unit"]
            and all(q[a + "_value"] == r[a] for a in ["minimum", "typical", "maximum"]),
            "A06-P mismatch " + str(id),
        )
    for id in range(201, 206):
        check(f"REQ-PWR-{id:04}" in cross, "missing interface record")


def requirements():
    rows = {v["limit_id"]: v for v in read(E)}
    result = []
    for name, nom, abs_v, abs_i, n in [
        ("SYS_VIN_HV", 12, 1, 5, 39),
        ("SYS_VIN_MV", 13, 2, 6, 10),
        ("PMIC_BBATT", 15, 4, 8, 1),
    ]:
        key = f"EL{nom:03}"
        r = rows[key]
        assert r["parameter"] == name and r["class"] == "RECOMMENDED"
        hv = nom == 12
        rtc = nom == 15
        data = dict(
            supply=name,
            contacts=n,
            applicability="OPTIONAL_INPUT_ONLY" if rtc else "MANDATORY",
            operating_id=key,
            minimum_V=r["minimum"],
            typical_V=r["typical"],
            maximum_V=r["maximum"],
            stress_V_id=f"EL{abs_v:03}",
            stress_A_id=f"EL{abs_i:03}",
        )
        for i, kind in [(abs_v, "voltage"), (abs_i, "current")]:
            row = rows[f"EL{i:03}"]
            assert row["class"] == "ABSOLUTE" and row["parameter"] == name
            data["stress_" + kind] = (
                f"{row['minimum'] or 'unspecified'} to {row['maximum']} {row['unit']} / {row['test_conditions']}"
            )
        for (
            field
        ) in "normal_A peak_A transient_s inrush_A ripple_V ramp_V_per_s rise_s fall_s overshoot_V undershoot_V required_F maximum_F source_ohm reverse_A".split():
            data[field] = "UNKNOWN"
        data.update(
            measurement="Module connector referenced to local return",
            startup=(
                "Independent backup if fitted"
                if rtc
                else (
                    "Begin ramp >=1 ms after MV stable"
                    if hv
                    else "Stabilize before HV. Hold L55 low"
                )
            ),
            shutdown=(
                "Retain RTC if implemented"
                if rtc
                else "HV first preferred, either order per DG"
            ),
            discharge=(
                "Do not charge backup source"
                if rtc
                else (
                    "Service below 0.6 V"
                    if hv
                    else "Below 100 mV for restart and below 0.6 V for service"
                )
            ),
            reverse=(
                "Input only. No recharge or supercap"
                if rtc
                else "No reverse-current limiting on module input eFuse per DG p24. Check energy path"
            ),
            fault=(
                "Leakage and switchover study"
                if rtc
                else "Monitor both rails. L55 sink and L54 low on fault"
            ),
            backfeed="No injection to disabled domains",
            source="NVIDIA DS-10662-001 v1.81 §3.1 pp17,48-49 Tables 7-1/2. DG-10653-001 v1.81 §5 pp16-30",
            verification="Scope both connector ends and return under worst load, loss and restart",
            sizing="DENIED",
        )
        result.append(data)
    return result


def private(o):
    policy = Path("/workspace/sv/policy/electrical_policy.csv")
    src = Path("/workspace/sv/history/review/independent.json")
    h = json.loads((o / "source-hashes.json").read_text())
    for p in [policy, src]:
        check(sha(p) == h[p.name], "stale contact artifact")
    independent = json.loads(src.read_text())
    rows = read(policy)
    contacts = {r["connector_position"]: r for r in rows}
    check(len(rows) == len(contacts) == len(independent) == 699, "inventory")
    counts = Counter(r["module_signal_name"] for r in rows)
    for n, v in {
        "SYS_VIN_HV": 39,
        "SYS_VIN_MV": 10,
        "PMIC_BBATT": 1,
        "GND": 245,
        "RSVD": 38,
        "SYS_VIN_SV": 0,
    }.items():
        check(counts[n] == v, n)
    check(
        sum(bool(r["isolation"]) for r in rows) == 279
        and sum(r["pinmux_status"] == "QUARANTINED" for r in rows) == 55,
        "review counts",
    )
    for pin, row in contacts.items():
        check(
            row["module_signal_name"] == independent[pin]["name"]
            and row["connection_eligibility"] == row["hardware_release"] == "DENIED",
            pin,
        )
    check(
        "MUST_CONNECT_THROUGH_COMPONENT" in contacts["J62"]["connection_policy"]
        and "MUST_REMAIN_UNCONNECTED" in contacts["L53"]["connection_policy"],
        "variant",
    )
    check(contacts["L55"]["output_topology"] == "CARRIER_LOW_OR_HIZ_ONLY", "L55")
    for p in "E26 E27 A61 J60 L52 L55".split():
        check("ELECTRICAL_BLOCKED" in contacts[p]["connection_policy"], p)
    # Direct workbook join for the power rows, never by legacy name.
    pinrows = {
        r[3]: (r[0], r[4])
        for r in csv.reader(
            (o.parent / "Pin1.tsv").read_text().splitlines(), delimiter="\t"
        )
        if len(r) > 4
    }
    picked = []
    for k, r in contacts.items():
        name = r["module_signal_name"]
        if name in ["SYS_VIN_HV", "SYS_VIN_MV", "PMIC_BBATT", "GND"]:
            check(pinrows[k][1] == name, k)
        picked.append(
            dict(
                position=k,
                commercial=name,
                pin_row=pinrows[k][0],
                policy=r["connection_policy"],
                release=r["hardware_release"],
                isolation=r["isolation"],
            )
        )
    write(o / "positions.csv", picked)
    print("699 joined, 279 isolated, 55 quarantined")


if __name__ == "__main__":
    check_evidence()
    check(
        read(A / "MODULE_POWER_REQUIREMENTS.csv")
        == [{k: str(v) for k, v in r.items()} for r in requirements()],
        "supply drift",
    )
    private(Path(os.environ["O"]))
