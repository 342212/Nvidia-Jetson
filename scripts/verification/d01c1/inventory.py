"""D01-C1 independent sheet, branch, event graph and activation reconstruction."""

import csv
import hashlib
import json
from decimal import Decimal as D
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
E = ROOT / "engineering/power"
A = E / "budget"
REG = ROOT / "engineering/requirements/database/subsystem_registry.csv"
LEVELS = ("low_W", "mid_W", "high_W")


def read(p):
    with p.open() as f:
        return list(csv.DictReader(f))


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def emit(p, d):
    with p.open("x") as f:
        json.dump(d, f, indent=1, sort_keys=True)


def keyed(rows, *ks):
    m = {tuple(r[k] for k in ks): r for r in rows}
    assert len(m) == len(rows), "duplicate"
    return m


# Independent crosswalk from the subsystem registry, owner G13, P3737 functional blocks.
links = """HV_STAGE MV_STAGE SOCKET CPU_HV CPU_MV BACKUP
HV_STAGE MV_STAGE SOCKET CPU_HV CPU_MV
SEQ
RESET
STRAP
INLET
GUARD
PATH FUTURE
IO_STAGE
AO_STAGE
SEQ
METER
REFCLK
PCIE_SWITCH PCIE
SSD1 SSD2
RADIO
PHY_10G PHY_1G
LINK_10G LINK_1G
USB_CTL
PD_CTL SINK USB_C1 USB_C2
PD_CTL SINK USB_C1 USB_C2
USB_HUB
USB_A1 USB_A2 USB_A3 USB_A4
SERVICE
DP HDMI DISPLAY_AUX
CAM1 CAM2 CAM3 CAM4
CAM_CTL
CAN1 CAN2
RS4851 RS4852
UART
SPI
I2C
GPIO AUX
AUDIO
SD
BACKUP
DEBUG
PWM FAN1 FAN2
TEMP
STATUS
PROBE"""
by_sheet = {f"SUB-{j:02}": s.split() for j, s in enumerate(links.splitlines(), 1)}
domains = "MODULE HV CTRL RESET BOOT EXT PROTECT BUS IO AO CTRL MON SLOTCLK SLOT SSD WLAN LAN MDI USB TYPEC TYPEC HUB TYPEA REC DP CSI CAM CAN RS485 UART SPI I2C GPIO AUDIO SD RTC DEBUG FAN TEMP LED TEST".split()
special = dict(HV_STAGE="HV", MV_STAGE="MV", CPU_MV="MV", SINK="PDSTART")
stages = "INLET PATH AO_STAGE HV_STAGE MV_STAGE IO_STAGE SOCKET".split()
exported = "PCIE DISPLAY_AUX AUX USB_C1 USB_C2 USB_A1 USB_A2 USB_A3 USB_A4 CAM1 CAM2 CAM3 CAM4".split()
base = set("GUARD SEQ RESET STRAP METER TEMP PWM".split())
drives = {4, 5, 6, 8, 10, 12, 13, 18, 19, 22, 23, 24, 29}
concurrent = {12, 13, 19, 22}
mods = {
    "OFF": [0] * 3,
    "BOOT": [10, 25, 50],
    "IDLE": [5, 10, 20],
    "PERFORMANCE": [30, 50, 60],
    "ACTIVE": [15, 30, 50],
    "STOP": [3, 10, 30],
    "SLEEP": [0.5, 2, 5],
    "LOW": [5, 10, 15],
}
modes = "OFF BOOT BOOT BOOT IDLE PERFORMANCE PERFORMANCE PERFORMANCE PERFORMANCE PERFORMANCE ACTIVE PERFORMANCE PERFORMANCE PERFORMANCE PERFORMANCE SLEEP ACTIVE STOP PERFORMANCE STOP BOOT PERFORMANCE BOOT BOOT PERFORMANCE STOP BOOT LOW ACTIVE STOP STOP".split()
states = "STANDBY HV INIT ENABLE RUN RUN RUN RUN RUN RUN RUN RUN RUN RUN RUN SC7 RECOVERY SOFT LOSS BROWN INIT RUN RUN RUN RUN FAULT INIT RUN RUN BUTTON DRAIN".split()


def allocation(i):
    loads = base.copy()
    for enabled, items in (
        (i != 1, "CPU_HV CPU_MV"),
        (i not in (1, 16, 31), "FAN1 FAN2"),
        (states[i - 1] in {"RUN", "ENABLE", "SOFT", "LOSS"}, "STATUS"),
        (i in drives, "SSD1 SSD2 REFCLK"),
        (i in concurrent | {4, 5, 9}, "PHY_10G LINK_10G PHY_1G LINK_1G"),
        (i in concurrent | {4, 5, 11, 23, 24}, "USB_CTL USB_HUB PD_CTL"),
        (i in concurrent | {11}, "USB_C1 USB_C2 USB_A1 USB_A2 USB_A3 USB_A4"),
        (i in concurrent | {4, 5}, "DP DISPLAY_AUX"),
        (i == 6, "HDMI DISPLAY_AUX"),
        (i in concurrent | {10}, "CAM_CTL CAM1 CAM2 CAM3 CAM4"),
        (i in concurrent, "CAN1 CAN2 RS4851 RS4852 UART SPI I2C GPIO AUX"),
        (i == 13, "RADIO PCIE_SWITCH PCIE AUDIO SD"),
        (i == 17, "SERVICE DEBUG PROBE"),
    ):
        if enabled:
            loads.update(items.split())
    return loads


def specification(name):
    sheets = [k for k, v in by_sheet.items() if name in v]
    owner = {"CPU_HV": "SUB-02", "CPU_MV": "SUB-02", "BACKUP": "SUB-36"}.get(
        name, sheets[0]
    )
    domain = special.get(name, domains[int(owner[-2:]) - 1])
    role = (
        "STAGE"
        if name in stages
        else {"BACKUP": "INDEPENDENT", "FUTURE": "RESERVE"}.get(name, "LOAD")
    )
    location = (
        "external"
        if name in exported
        else "module" if name in ["CPU_HV", "CPU_MV", "BACKUP"] else "carrier"
    )
    rail = "IO"
    if name in base | {"FAN1", "FAN2", "AO_STAGE"}:
        rail = "AO"
    if name in {"GUARD", "INLET", "PATH", "FUTURE", "SINK"}:
        rail = "INPUT"
    if name in {"CPU_HV", "HV_STAGE", "SOCKET"}:
        rail = "HV"
    if name in {"CPU_MV", "MV_STAGE"}:
        rail = "MV"
    if name == "BACKUP":
        rail = "RTC"
    return dict(
        domain=domain,
        rail=rail,
        ownership=role,
        location=location,
        sheets=sheets,
        subsystem=owner,
        unit="W",
    )


def forecast(i, n, s, l):
    if n not in allocation(i):
        return ["0"] * 3
    data = [D(l[t]) for t in LEVELS]
    if n in ("CPU_HV", "CPU_MV"):
        data = [D(x) * D(".8" if n == "CPU_HV" else ".2") for x in mods[modes[i - 1]]]
    if i == 5 and s["rail"] == "IO":
        data = [x / 4 for x in data]
    if n in ("FAN1", "FAN2"):
        if i in (14, 22) or (i == 25 and n == "FAN2"):
            data = [data[2]] * 3
        elif i in (15, 25):
            data = [x * (2 if i == 15 else 3) for x in data]
    return list(map(str, data))


def freeze(folder):
    folder.mkdir()
    names = sorted({id for ids in by_sheet.values() for id in ids})
    reg = keyed(read(A / "LOAD_REGISTER.csv"), "id")
    assert len(names) == 63
    spec = {k: specification(k) for k in names}
    prediction = {
        f"S{i:02}": {n: forecast(i, n, spec[n], reg[n,]) for n in names}
        for i in range(1, 32)
    }
    emit(
        folder / "expected.json",
        dict(
            spec=spec,
            prediction=prediction,
            states=states,
            modes=modes,
            controls=[
                "missing load",
                "duplicate load",
                "wrong rail",
                "wrong activation",
                "standby export",
                "wrong location",
                "illegal edge",
                "no fanout",
                "wrong classifier",
            ],
            criteria="Exact keys, set equality for links, exact decimals in W, no stage watts or reserve load. Paths check adjacency only.",
        ),
    )
    files = [
        REG,
        E / "POWER_SEQUENCE_TRANSITIONS.csv",
        E / "POWER_SEQUENCE_STATES.csv",
        E / "POWER_DOMAIN_REGISTER.csv",
        A / "LOAD_REGISTER.csv",
        A / "OPERATING_SCENARIOS.csv",
        A / "SIMULTANEITY_MATRIX.csv",
        A / "LOAD_COVERAGE.csv",
        A / "SCENARIO_REVIEW.md",
        A / "OWNER_REQUIREMENTS.md",
        Path(__file__),
    ]
    emit(
        folder / "freeze.json",
        dict(
            inputs={str(p.relative_to(ROOT)): sha(p) for p in files},
            expected=sha(folder / "expected.json"),
        ),
    )


def validate(expected, loads, cases, records):
    register = keyed(loads, "id")
    spec = expected["spec"]
    assert {n for n, in register} == set(spec)
    for n, s in spec.items():
        r = register[n,]
        for k, v in s.items():
            assert (sorted(r[k].split()) if k == "sheets" else r[k]) == v, (
                n,
                k,
                v,
                r[k],
            )
        if s["ownership"] == "LOAD":
            low, mid, high = (D(r[t]) for t in LEVELS)
            assert 0 < low <= mid <= high and all(
                r[k] == "UNKNOWN"
                for k in ("peak_W", "continuous_W", "inrush_A", "startup_J")
            )
        else:
            assert all(r[t] == "UNKNOWN" for t in LEVELS)
    transitions = read(E / "POWER_SEQUENCE_TRANSITIONS.csv")
    assert (
        len(keyed(transitions, "id"))
        == len(keyed(transitions, "start", "end", "signal"))
        == 64
    )
    stateset = {r["id"] for r in read(E / "POWER_SEQUENCE_STATES.csv")}
    assert len(stateset) == 19
    matrix = keyed(records, "scenario", "id")
    assert len(matrix) == 1953 and len(keyed(cases, "id")) == 31
    witnesses = {r["id"]: [] for r in transitions}
    seen = set()
    actual = []
    for c in cases:
        cid = c["id"]
        i = int(cid[1:])
        path = c["path"].split()
        seen.update(path)
        assert (
            c["state"] == states[i - 1]
            and c["state"] in path
            and c["mode"] == modes[i - 1]
        )
        assert c["feed"] == ("STORAGE" if i in (19, 20) else "ADAPTER") and c[
            "class"
        ] == ("C" if i == 13 else "B")
        for src, dst in zip(path, path[1:]):
            edges = [r for r in transitions if (src, dst) == (r["start"], r["end"])]
            assert edges, (cid, src, dst)
            for r in edges:
                witnesses[r["id"]].append(cid)
        active = allocation(i)
        assert set(c["active"].split()) == active
        assert (
            set(c["disabled"].split())
            == {n for n, s in spec.items() if s["ownership"] == "LOAD"} - active
        )
        assert set(c["enabled_rails"].split()) == {spec[n]["rail"] for n in active}
        for n, values in expected["prediction"][cid].items():
            r = matrix[cid, n]
            assert all(
                r[k] == spec[n][k] for k in ("rail", "ownership", "location", "unit")
            )
            assert [D(r[t]) for t in LEVELS] == list(map(D, values)), (
                cid,
                n,
                values,
                r,
            )
            if r["ownership"] == "LOAD":
                expected_label = "ON"
                if n not in active:
                    expected_label = "OFF"
                elif n in ("CPU_HV", "CPU_MV") and c["mode"] != "PERFORMANCE":
                    expected_label = c["mode"]
                elif i == 5 and r["rail"] == "IO":
                    expected_label = "IDLE"
                elif n in ("FAN1", "FAN2"):
                    if i == 15:
                        expected_label = "START"
                    if i in (14, 22, 25):
                        expected_label = "STALL" if i == 25 and n == "FAN1" else "HIGH"
                assert r["activation"] == expected_label, (cid, n, r)
            else:
                assert r["activation"] == r["ownership"]
        actual.append(
            dict(
                id=cid,
                active=len(active),
                edges=len(path) - 1,
                high_consumer_proxy_W=str(
                    sum(D(v[-1]) for v in expected["prediction"][cid].values())
                ),
            )
        )
    assert seen == stateset
    return witnesses, actual


def check(folder):
    locked = json.loads((folder / "freeze.json").read_text())
    assert all(sha(ROOT / p) == v for p, v in locked["inputs"].items())
    assert sha(folder / "expected.json") == locked["expected"]
    expected = json.loads((folder / "expected.json").read_text())
    sheets = read(REG)
    covered = keyed(read(A / "LOAD_COVERAGE.csv"), "subsystem")
    assert len(sheets) == len(covered) == 41
    sheetsums = {}
    for r in sheets:
        k = r["subsystem_id"]
        p = ROOT / r["schematic_filename"]
        contents = p.read_text()
        assert (
            r["schematic_uuid"] in contents
            and "(wire" not in contents
            and "(symbol\n" not in contents
        )
        assert set(covered[k,]["linked"].split()) == set(by_sheet[k])
        sheetsums[k] = sha(p)
    assert {x["domain"] for x in expected["spec"].values()} == {
        r["id"] for r in read(E / "POWER_DOMAIN_REGISTER.csv")
    }
    loads, cases, records = (
        read(A / f)
        for f in [
            "LOAD_REGISTER.csv",
            "OPERATING_SCENARIOS.csv",
            "SIMULTANEITY_MATRIX.csv",
        ]
    )
    edges, observed = validate(expected, loads, cases, records)
    from copy import deepcopy

    rejected = []
    for label in expected["controls"]:
        l, c, m = deepcopy((loads, cases, records))
        if label == "missing load":
            l.pop(1)
        elif label == "duplicate load":
            l.append(l[1])
        elif label == "wrong rail":
            l[1]["rail"] = "IO"
        elif label == "wrong activation":
            next(r for r in m if r["scenario"] == "S12" and r["id"] == "FAN2")[
                "activation"
            ] = "OFF"
        elif label == "standby export":
            next(r for r in m if r["scenario"] == "S01" and r["id"] == "USB_A1")[
                "mid_W"
            ] = "2.5"
        elif label == "wrong location":
            next(r for r in l if r["id"] == "PCIE")["location"] = "carrier"
        elif label == "illegal edge":
            c[0]["path"] = "OFF STANDBY"
        elif label == "no fanout":
            next(r for r in m if r["scenario"] == "S13" and r["id"] == "PCIE_SWITCH")[
                "mid_W"
            ] = "0"
        elif label == "wrong classifier":
            c[12]["class"] = "B"
        try:
            validate(expected, l, c, m)
        except AssertionError:
            rejected.append(label)
    assert rejected == expected["controls"]
    result = dict(
        active=sum(i["active"] for i in observed),
        activation_rows=len(records),
        sheets=sheetsums,
        scenarios=observed,
        edge_candidates=edges,
        absent_edges=[k for k, v in edges.items() if not v],
        rejected=rejected,
    )
    emit(folder / "inventory.json", result)
    print(result["active"], result["absent_edges"], len(rejected))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    {"freeze": freeze, "check": check}[sys.argv[1]](Path(sys.argv[2]))
