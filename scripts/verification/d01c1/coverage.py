"""D01-C1-R1 supplemental policy and coverage checks. Run with assertions enabled."""

import csv, json
from pathlib import Path
from collections import Counter
from decimal import Decimal
from . import inventory as inv

if not __debug__:
    raise RuntimeError("Run with assertions enabled")

HERE = Path(__file__).parent
LOCK = json.loads((HERE / "inventory_lock.json").read_text())
TARGET = inv.ROOT / "validation/D01C1_inventory_coverage.csv"


def verify_lock(lock):
    assert lock == LOCK
    for file, digest in lock.items():
        assert inv.sha(inv.ROOT / file) == digest, file


def inputs():
    return [
        inv.read(p)
        for p in [
            inv.A / "LOAD_REGISTER.csv",
            inv.A / "OPERATING_SCENARIOS.csv",
            inv.A / "SIMULTANEITY_MATRIX.csv",
            inv.E / "MODULE_POWER_REQUIREMENTS.csv",
            inv.A / "ENGINEERING_ASSUMPTIONS.csv",
        ]
    ]


def qualify(expected, loads, cases, rows, supplies, assumptions):
    assert all(
        len(c[k].split()) == len(set(c[k].split()))
        for c in cases
        for k in ["active", "disabled", "enabled_rails"]
    )
    ids = inv.keyed(supplies, "supply")
    assert set(ids) == {("SYS_VIN_HV",), ("SYS_VIN_MV",), ("PMIC_BBATT",)}
    for supply, count, ref in [
        ("SYS_VIN_HV", "39", "EL012"),
        ("SYS_VIN_MV", "10", "EL013"),
        ("PMIC_BBATT", "1", "EL015"),
    ]:
        s = ids[supply,]
        assert (s["contacts"], s["operating_id"], s["normal_A"], s["sizing"]) == (
            count,
            ref,
            "UNKNOWN",
            "DENIED",
        )
    reserve = inv.keyed(assumptions, "id")["G13a",]
    assert (
        reserve["plane"] == "terminals"
        and reserve["unit"] == "ratio"
        and all(
            Decimal(reserve[k]) == Decimal(".25") for k in ["min", "nominal", "max"]
        )
    )
    for r in loads:
        if r["ownership"] == "LOAD":
            assert (
                r["classification"] == "SENSITIVITY_CASE"
                and r["confidence"] == "UNMEASURED"
            )
        rail = expected["spec"].get(r["id"], {}).get("rail")
        assert r["required_voltage"] == {
            "HV": "EL012",
            "MV": "EL013",
            "RTC": "EL015",
        }.get(rail, "UNKNOWN")
    for r in rows:
        if r["ownership"] == "LOAD" and r["activation"] != "OFF":
            assert r["classification"] == "SENSITIVITY_CASE"
    return inv.validate(expected, loads, cases, rows)


def coverage(expected, *args):
    edges, states = qualify(expected, *args)
    loads, cases, rows, _, _ = args
    assert (
        len([s for s in edges.values() if s]) == 28
        and len({c["state"] for c in cases}) == 13
    )
    result = []
    for r in loads:
        n = r["id"]
        s = expected["spec"][n]
        active = [
            x
            for x in rows
            if x["id"] == n and x["ownership"] == "LOAD" and x["activation"] != "OFF"
        ]
        assert len(active) == sum(n in inv.allocation(j) for j in range(1, 32))
        levels = (
            " / ".join(r[t] for t in inv.LEVELS) if s["ownership"] == "LOAD" else "NA"
        )
        result.append(
            dict(
                id=n,
                owner=s["subsystem"],
                linked=" ".join(s["sheets"]),
                domain=s["domain"],
                accounting_group=s["rail"],
                role=s["ownership"],
                location=s["location"],
                base_low_mid_high_W=levels,
                active_count=len(active),
                active_snapshots=" ".join(x["scenario"] for x in active) or "NONE",
                overrides=" ".join(sorted({x["activation"] for x in active} - {"ON"}))
                or "NONE",
                authority=r["scope_trace"],
                qualification=(
                    "UNVERIFIED_WATTS"
                    if active
                    else ("FUTURE_ONLY" if n == "SINK" else "NON_ADDITIVE")
                ),
                evidence_needed=r["missing"],
            )
        )
    assert Counter(r["role"] for r in result) == dict(
        LOAD=54, STAGE=7, RESERVE=1, INDEPENDENT=1
    )
    assert sum(r["active_count"] for r in result) == 560
    return [{k: str(v) for k, v in r.items()} for r in result]


def witness(folder):
    verify_lock(LOCK)
    inv.freeze(folder)
    assert (
        inv.sha(folder / "expected.json")
        == "44f7754c86b097387bbb6ccd149cb364b3d46c52b0507f309e9f042782182fe0"
    )
    return json.loads((folder / "expected.json").read_text())


if __name__ == "__main__":
    import sys

    rows = coverage(witness(Path(sys.argv[1])), *inputs())
    with TARGET.open("x", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
