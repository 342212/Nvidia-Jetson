"""D01-B operating snapshots. Activation is conditional power draw, never port permission."""

from decimal import Decimal as D
from collections import Counter

if __package__:
    from .inventory import (
        A,
        WATTS,
        UNKNOWN,
        read,
        write,
        require,
        validate as check_inventory,
    )
else:
    from inventory import (
        A,
        WATTS,
        UNKNOWN,
        read,
        write,
        require,
        validate as check_inventory,
    )


# Ordered paths use the existing D01-A states. The indicated state is the evaluated snapshot.
def cases():
    normal = "FANS NORMAL"
    storage = "PCIE NVME"
    ports = "USB PORT_A PORT_C"
    max_set = f"{normal} {storage} NET {ports} CAMERAS DP FIELD"
    return [
        # Title, evaluated state, path, groups beyond always-on, module proxy, seconds, activation note.
        (
            "Adapter standby",
            "STANDBY",
            "OFF INPUT STANDBY",
            "",
            "OFF",
            86400,
            "Retained control only",
        ),
        (
            "Cold start",
            "HV",
            "STANDBY REQUEST MV HV VALID",
            "FANS",
            "BOOT",
            1,
            "Both rails charging after MV stable. No IO",
        ),
        (
            "Firmware initialization",
            "INIT",
            "VALID INIT",
            "FANS",
            "BOOT",
            10,
            "Module requested. Wait for CPO",
        ),
        (
            "Peripheral initialization",
            "ENABLE",
            "INIT ENABLE RUN",
            f"{normal} {storage} USB NET DP",
            "BOOT",
            1,
            "PG checks after CPO. No signal injection",
        ),
        (
            "Idle operating system",
            "RUN",
            "ENABLE RUN",
            f"{normal} {storage} USB NET DP",
            "IDLE",
            3600,
            "Attached electronics at reduced activity",
        ),
        (
            "Sustained computation",
            "RUN",
            "ENABLE RUN",
            f"{normal} {storage} HDMI",
            "PERFORMANCE",
            86400,
            "Compute with local storage and display support",
        ),
        (
            "Concurrent CPU and GPU",
            "RUN",
            "ENABLE RUN",
            normal,
            "PERFORMANCE",
            3600,
            "Whole module counted once",
        ),
        (
            "Dual NVMe traffic",
            "RUN",
            "ENABLE RUN",
            f"{normal} {storage}",
            "PERFORMANCE",
            600,
            "Both drives busy. No external slot",
        ),
        (
            "Dual network traffic",
            "RUN",
            "ENABLE RUN",
            f"{normal} NET",
            "PERFORMANCE",
            600,
            "MGBE and RGMII concurrent",
        ),
        (
            "Four camera workload",
            "RUN",
            "ENABLE RUN",
            f"{normal} CAMERAS {storage}",
            "PERFORMANCE",
            600,
            "Capture with local storage. CSI bandwidth open",
        ),
        (
            "USB export",
            "RUN",
            "ENABLE RUN",
            f"{normal} {ports}",
            "ACTIVE",
            600,
            "Four A and two C outputs with eligible partners",
        ),
        (
            "Concurrent operating candidate",
            "RUN",
            "ENABLE RUN",
            max_set,
            "PERFORMANCE",
            86400,
            "No slot or radio. Hub and negotiated source roles",
        ),
        (
            "Fully populated stress",
            "RUN",
            "ENABLE RUN",
            max_set + " BRIDGE SLOT WIRELESS EXTRA",
            "PERFORMANCE",
            60,
            "Hypothetical fanout and populated SD and audio",
        ),
        (
            "Full cooling request",
            "RUN",
            "ENABLE RUN",
            normal,
            "PERFORMANCE",
            3600,
            "Both fans at high proxy",
        ),
        (
            "Dual fan startup",
            "RUN",
            "ENABLE RUN",
            normal,
            "PERFORMANCE",
            1,
            "Motor start replaces steady draw. See S25 for stall",
        ),
        (
            "Deep sleep",
            "SC7",
            "RUN SC7",
            "",
            "SLEEP",
            3600,
            "DRAM retention. No carrier wake loads approved",
        ),
        (
            "USB recovery",
            "RECOVERY",
            "INIT ENABLE RECOVERY",
            "FANS RECOVERY SERVICE",
            "ACTIVE",
            600,
            "USB0 device path only. No port sourcing",
        ),
        (
            "Controlled shutdown",
            "SOFT",
            "RUN SOFT DRAIN RESTORE STANDBY",
            f"{normal} {storage}",
            "STOP",
            1,
            "Residual demand before CPO withdrawal. No flush credit",
        ),
        (
            "Input removal",
            "LOSS",
            "RUN LOSS FAULT DRAIN RESTORE OFF",
            max_set,
            "PERFORMANCE",
            ".020",
            "Energy screen on pre-loss demand. Isolate on fault",
        ),
        (
            "Brownout and rearm",
            "BROWN",
            "RUN BROWN FAULT DRAIN RESTORE STANDBY REQUEST",
            "FANS",
            "STOP",
            ".020",
            "Shed optional ports. Rearm only after MV decay",
        ),
        (
            "Repeated startup failure",
            "INIT",
            "REQUEST MV HV VALID INIT FAULT DRAIN RESTORE STANDBY REQUEST",
            "FANS",
            "BOOT",
            10,
            "One failed attempt. Repeat count and rest unknown",
        ),
        (
            "High ambient workload",
            "RUN",
            "ENABLE RUN",
            max_set,
            "PERFORMANCE",
            86400,
            "Continuous workload and high fan proxy at 50 degC",
        ),
        (
            "Warm reboot",
            "RUN",
            "ENABLE RUN",
            f"{normal} {storage} USB",
            "BOOT",
            10,
            "In-place restart with rails present. Firmware dependent",
        ),
        (
            "Wake",
            "RUN",
            "SC7 RUN",
            f"{normal} {storage} USB",
            "BOOT",
            1,
            "Wake sources and clocks revalidated before IO",
        ),
        (
            "Single fan locked",
            "RUN",
            "ENABLE RUN",
            normal,
            "PERFORMANCE",
            1,
            "First fan stalled. Second at high proxy. Trip pending",
        ),
        (
            "Emergency stop",
            "FAULT",
            "RUN FAULT DRAIN RESTORE STANDBY",
            "FANS",
            "STOP",
            ".020",
            "L52 or L55 request. Early shedding hypothesis",
        ),
        (
            "Watchdog restart",
            "INIT",
            "STANDBY REQUEST MV HV VALID INIT",
            "FANS",
            "BOOT",
            10,
            "Cold re-entry after a qualified full off event",
        ),
        (
            "Low power study",
            "RUN",
            "ENABLE RUN",
            normal,
            "LOW",
            3600,
            "15 W label screen with reduced module tier",
        ),
        (
            "Storage flush request",
            "RUN",
            "ENABLE RUN SOFT",
            f"{normal} {storage}",
            "ACTIVE",
            10,
            "Both drives active before shutdown. Completion unknown",
        ),
        (
            "Button shutdown",
            "BUTTON",
            "RUN BUTTON DRAIN RESTORE STANDBY",
            "FANS",
            "STOP",
            ".020",
            "Hardware teardown. No late IO credit",
        ),
        (
            "Carrier discharge",
            "DRAIN",
            "SOFT DRAIN RESTORE STANDBY",
            "",
            "STOP",
            ".020",
            "After CPO withdrawal with retained control and main loads pending decay",
        ),
    ]


# Synthetic whole-module W tiers per phase. Apply the same 80/20 split to every tier.
MODULE = {
    "BOOT": (10, 25, 50),
    "IDLE": (5, 10, 20),
    "ACTIVE": (15, 30, 50),
    "SLEEP": (".5", 2, 5),
    "STOP": (3, 10, 30),
    "LOW": (5, 10, 15),
}


def demand(r, n, enabled, mode):
    if r["ownership"] != "LOAD":
        return r["ownership"], ["0"] * 3
    if r["group"] not in enabled:
        return "OFF", ["0"] * 3
    base = [D(r[k]) for k in WATTS]
    if r["group"] == "MODULE" and mode in MODULE:
        split = D(".8") if r["rail"] == "HV" else D(".2")
        return mode, [str(D(q) * split) for q in MODULE[mode]]
    if r["group"] == "FANS":
        if n == 15:
            return "START", [str(p * 2) for p in base]
        if n == 25 and r["id"] == "FAN1":
            return "STALL", [str(p * 3) for p in base]
        if n in (14, 22, 25):
            return "HIGH", [str(base[-1])] * 3
    if n == 5 and r["rail"] == "IO":
        return "IDLE", [str(p * D(".25")) for p in base]
    return "ON", [str(x) for x in base]


def build(rows):
    check_inventory(rows)
    matrix = []
    scenarios = []
    for n, (title, state, path, groups, mode, duration, events) in enumerate(
        cases(), 1
    ):
        sid = f"S{n:02}"
        enabled = {"BASE", *groups.split()}
        if mode != "OFF":
            enabled.add("MODULE")
        if enabled & {"DP", "HDMI"}:
            enabled.add("DISPLAY")
        active, disabled = [], []
        rails = set()
        for r in rows:
            label, w = demand(r, n, enabled, mode)
            if r["ownership"] == "LOAD":
                if label == "OFF":
                    disabled.append(r["id"])
                else:
                    active.append(r["id"])
                    rails.add(r["rail"])
            matrix.append(
                dict(
                    scenario=sid,
                    id=r["id"],
                    rail=r["rail"],
                    location=r["location"],
                    ownership=r["ownership"],
                    activation=label,
                    **dict(zip(WATTS, w)),
                    unit="W",
                    classification=(
                        "SENSITIVITY_CASE" if r["ownership"] == "LOAD" else "UNKNOWN"
                    ),
                )
            )
        missing = "Actual demand pulses leakage and efficiency"
        if enabled & {"PCIE", "NET", "USB", "CAMERAS", "WIRELESS", "SLOT"}:
            missing += " / lane and pinmux allocation"
        if n in (19, 20, 26, 30, 31):
            missing += " / loss threshold hold energy and EL049 interpretation"
        feed = "STORAGE" if n in (19, 20) else "ADAPTER"
        scenarios.append(
            dict(
                id=sid,
                title=title,
                **{"class": "C" if n == 13 else "B"},
                state=state,
                path=path,
                mode=mode,
                duration_s=str(duration),
                actual_duration_s=UNKNOWN,
                temperature_C="50" if n == 22 else "0 to 50",
                feed=feed,
                input_V="19 24 28" if feed == "ADAPTER" else "UNKNOWN",
                enabled_rails=" ".join(sorted(rails)),
                active=" ".join(active),
                disabled=" ".join(disabled),
                events=events,
                dependencies="D01-A ordered edges of path with first event preserved. "
                + ("Require CPO and local PG" if "IO" in rails else "Retain isolation"),
                completeness="CONDITIONAL_ONLY",
                gaps=missing,
                source="ORION-X64 D01-B",
                revision="REV-A",
                section="SCENARIO_REVIEW.md / Conditions / " + sid,
                classification="SENSITIVITY_CASE",
                plane=(
                    "Consumer inputs to adapter terminals"
                    if feed == "ADAPTER"
                    else "Pre-loss demand at consumers. Stored energy needed"
                ),
                confidence="UNMEASURED",
                verification="REVIEW_REQUIRED",
            )
        )
    return scenarios, matrix


def validate(scenarios, matrix, rows):
    expected, ref = build(rows)
    transitions = {
        (t["start"], t["end"])
        for t in read(A.parent / "POWER_SEQUENCE_TRANSITIONS.csv")
    }
    names = {t["id"] for t in read(A.parent / "POWER_SEQUENCE_STATES.csv")}
    require(
        len(read(A.parent / "POWER_SEQUENCE_TRANSITIONS.csv")) == 64, "transition count"
    )
    require(len(names) == 19, "state count")
    require(
        len(scenarios) == 31
        and {s["id"] for s in scenarios} == {s["id"] for s in expected},
        "scenario count",
    )
    key = lambda r: (r["scenario"], r["id"])
    require(Counter(map(key, matrix)) == Counter(map(key, ref)), "matrix coverage")
    byid = {k["id"]: k for k in rows}
    for s in scenarios:
        path = s["path"].split()
        require(
            s["state"] in path and all(x in transitions for x in zip(path, path[1:])),
            "illegal path",
        )
        active = set(s["active"].split())
        require(
            not ({"DP", "HDMI"} <= active) and "SINK" not in active, "exclusive port"
        )
        require(
            not ({"CPU_HV", "CPU_MV"} & active) or {"CPU_HV", "CPU_MV"} <= active,
            "partial module",
        )
        if s["state"] not in {"RUN", "ENABLE", "RECOVERY", "SOFT", "LOSS"}:
            require(
                all(byid[x]["rail"] != "IO" for x in active), "IO outside permission"
            )
        if (
            "PCIE" in active
            and "PHY_10G" in active
            and {"RADIO", "SSD1", "SSD2"} <= active
        ):
            require(
                "PCIE_SWITCH" in active and s["class"] == "C", "unproven PCIe fanout"
            )
        for item, deps in {
            "SSD1": ["REFCLK"],
            "SSD2": ["REFCLK"],
            "RADIO": ["REFCLK"],
            "PCIE": ["REFCLK"],
            "LINK_10G": ["PHY_10G"],
            "LINK_1G": ["PHY_1G"],
            **{f"USB_C{i}": ["PD_CTL", "USB_CTL"] for i in "12"},
            **{f"USB_A{i}": ["USB_CTL", "USB_HUB"] for i in "1234"},
            **{f"CAM{i}": ["CAM_CTL"] for i in "1234"},
        }.items():
            require(item not in active or set(deps) <= active, "orphan " + item)
        for r in [q for q in matrix if q["scenario"] == s["id"]]:
            p = [D(r[x]) for x in WATTS]
            require(0 <= p[0] <= p[1] <= p[2], "bounds")
            require(
                (p[0] > 0) == (r["id"] in active) and (p[2] > 0) == (r["id"] in active),
                "ownership",
            )
    require(
        {r["id"]: r for r in scenarios} == {r["id"]: r for r in expected},
        "scenario drift",
    )
    require({key(r): r for r in matrix} == {key(r): r for r in ref}, "power drift")
    return True


if __name__ == "__main__":
    rows = read(A / "LOAD_REGISTER.csv")
    cases_out, cells = build(rows)
    validate(cases_out, cells, rows)
    write(A / "OPERATING_SCENARIOS.csv", cases_out)
    write(A / "SIMULTANEITY_MATRIX.csv", cells)
    validate(
        read(A / "OPERATING_SCENARIOS.csv"), read(A / "SIMULTANEITY_MATRIX.csv"), rows
    )
    print(len(cases_out), "cases", len(cells), "cells")
