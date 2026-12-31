"""D01-B functional ownership and explicit sensitivity envelopes. No real device ratings."""

from pathlib import Path
from decimal import Decimal as D
from collections import Counter
import csv

ROOT = Path(__file__).resolve().parents[3]
A = ROOT / "engineering/power/budget"
REG = ROOT / "engineering/requirements/database/subsystem_registry.csv"
UNKNOWN = "UNKNOWN"
WATTS = ("low_W", "mid_W", "high_W")
RAILS = ("INPUT", "AO", "HV", "MV", "IO", "RTC")


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def write(path, rows):
    with path.open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def require(test, text):
    if not test:
        raise ValueError(text)


def build_loads():
    domains = {r["id"]: r for r in read(A.parent / "POWER_DOMAIN_REGISTER.csv")}
    rows = []

    def add(
        id,
        name,
        domain,
        rail,
        values=None,
        location="carrier",
        owner="LOAD",
        group="BASE",
        gap="Active bias and shutdown leakage",
        gate="No additional coupling",
        sheets=None,
    ):
        d = domains[domain]
        links = sheets or d["sheets"]
        if owner == "LOAD":
            require(values is not None and len(values.split()) == 3, id)
        else:
            require(values is None, id)
        limit = {"HV": "EL012", "MV": "EL013", "RTC": "EL015"}.get(rail)
        plane = {
            "HV": "Module HV lands to local return",
            "MV": "Module MV lands to local return",
            "RTC": "D37 to local return",
            "INPUT": "Protected distribution tap",
        }.get(
            rail, "Port delivery" if location == "external" else "Local consumer input"
        )
        profile = values.split() if values else [UNKNOWN] * 3
        rows.append(
            dict(
                id=id,
                consumer=name,
                domain=domain,
                rail=rail,
                location=location,
                ownership=owner,
                subsystem=links.split()[0],
                sheets=links,
                group=group,
                required_voltage=limit or UNKNOWN,
                unit="W",
                **dict(zip(WATTS, profile)),
                continuous_W=UNKNOWN,
                peak_W=UNKNOWN,
                peak_s=UNKNOWN,
                repetition_Hz=UNKNOWN,
                inrush_A=UNKNOWN,
                startup_J=UNKNOWN,
                standby_W=UNKNOWN,
                shutdown_W=UNKNOWN,
                condition=(
                    "Concurrent functional sensitivity if active"
                    if values
                    else "Separate accounting only"
                ),
                duration_s=UNKNOWN,
                simultaneity=gate,
                ambient_min_C=0,
                ambient_max_C=50,
                component_limit_C=UNKNOWN,
                plane=plane,
                source="ORION-X64 D01-B",
                revision="REV-A",
                section="PROFILE_REVIEW.md / Envelopes / " + id,
                scope_trace="D01-A " + domain + " / " + d["trace"],
                applicability="Commercial 64GB study only",
                classification="SENSITIVITY_CASE" if values else "UNKNOWN",
                confidence="UNMEASURED",
                verification="REVIEW_REQUIRED",
                missing=gap
            )
        )

    add(
        "INLET",
        "Adapter inlet and return",
        "EXT",
        "INPUT",
        owner="STAGE",
        gap="Cable and inlet resistance",
    )
    add(
        "GUARD",
        "Input protection bias and detection",
        "PROTECT",
        "INPUT",
        ".05 .2 .5",
        gap="Supervisor and gate drive current excluding conduction",
    )
    add(
        "PATH",
        "Protection and common distribution path",
        "BUS",
        "INPUT",
        owner="STAGE",
        gap="Resistance at temperature",
    )
    for id, domain in [("AO", "AO"), ("HV", "HV"), ("MV", "MV"), ("IO", "IO")]:
        add(
            id + "_STAGE",
            id + " conversion bias and losses",
            domain,
            id,
            owner="STAGE",
            gap="Efficiency curve and controller bias",
        )
    add(
        "SOCKET",
        "Module delivery and return losses",
        "MODULE",
        "HV",
        owner="STAGE",
        gap="Both main supply and return contacts",
        sheets="SUB-01 SUB-02",
    )
    for rail, v in [("HV", "24 40 48"), ("MV", "6 10 12")]:
        add(
            "CPU_" + rail,
            "Complete module via " + rail,
            rail,
            rail,
            v,
            "module",
            group="MODULE",
            gap="Simultaneous rail split by mode and pulse duration",
            gate="One module split across both inputs",
            sheets="SUB-02 SUB-01",
        )
    add(
        "BACKUP",
        "Optional RTC source",
        "RTC",
        "RTC",
        location="module",
        owner="INDEPENDENT",
        group="CELL",
        gap="D37 leakage and retention lifetime",
        gate="Separate noncharging source",
    )
    add("SEQ", "Always-on sequencer and presence", "CTRL", "AO", ".05 .2 .5")
    add("RESET", "Reset and recovery interlock", "RESET", "AO", ".01 .05 .1")
    add("STRAP", "Boot resistor network", "BOOT", "AO", ".001 .01 .05")
    add("METER", "Voltage and current telemetry", "MON", "AO", ".05 .15 .4")
    add("TEMP", "Temperature monitoring", "TEMP", "AO", ".02 .05 .15")
    add("PWM", "PWM control and stall sensing", "FAN", "AO", ".02 .1 .2")
    for i in "12":
        add(
            "FAN" + i,
            "Cooling fan " + i,
            "FAN",
            "AO",
            "1 3 6",
            group="FANS",
            gap="PWM curve spin-up stall and locked-rotor protection",
            gate="Spin and stall replace run demand",
        )
    add(
        "REFCLK",
        "PCIe reference clock support",
        "SLOTCLK",
        "IO",
        ".1 .35 1",
        group="PCIE",
        gap="Clock tree fanout and E26/E27 hold",
    )
    add(
        "PCIE_SWITCH",
        "Conditional PCIe fanout logic",
        "SLOT",
        "IO",
        "2 5 10",
        group="BRIDGE",
        gap="Switch topology and width",
        gate="Hypothetical path only",
    )
    add(
        "PCIE",
        "External PCIe device allocation",
        "SLOT",
        "IO",
        "5 25 50",
        "external",
        group="SLOT",
        gap="Width source rails card limits and remote power",
        gate="Requires REFCLK and root resources",
    )
    for i in "12":
        add(
            "SSD" + i,
            "M-Key NVMe " + i,
            "SSD",
            "IO",
            "3 7 12",
            group="NVME",
            gap="Read write burst cache flush and power-state limits",
            gate="Requires REFCLK and independent root path",
        )
    add(
        "RADIO",
        "E-Key WLAN and Bluetooth",
        "WLAN",
        "IO",
        "1 3 6",
        group="WIRELESS",
        gap="Radio duty bands and host interfaces",
        gate="Requires qualified PCIe and USB paths",
    )
    for id, name, v in [("10G", "10 GbE", "3 6 10"), ("1G", "1 GbE", ".4 1 2")]:
        add(
            "PHY_" + id,
            name + " PHY",
            "LAN",
            "IO",
            v,
            group="NET",
            gap="PHY modes line rate and thermal corners",
        )
        add(
            "LINK_" + id,
            name + " bias clock and link indicators",
            "MDI",
            "IO",
            ".05 .2 .6",
            group="NET",
            gap="External termination bias and active link",
            gate="Requires PHY_" + id,
        )
    add(
        "USB_CTL",
        "USB switch control bias",
        "USB",
        "IO",
        ".05 .15 .5",
        group="USB",
        gap="Port switches and fault monitor bias",
    )
    add(
        "USB_HUB",
        "USB hub logic and link support",
        "HUB",
        "IO",
        ".5 1.5 3",
        group="USB",
        gap="Hub count mode and clocking",
    )
    add(
        "PD_CTL",
        "CC PD and high speed mux control",
        "TYPEC",
        "IO",
        ".2 .7 2",
        group="USB",
        gap="Policy controller VCONN and retimer requirements",
    )
    add(
        "SINK",
        "Future Type-C sink negotiation",
        "PDSTART",
        "INPUT",
        ".1 .3 .8",
        group="FUTURE",
        gap="Unapproved sink policy and bias",
        gate="Never combine with provider or count as power credit",
    )
    for i in "1234":
        add(
            "USB_A" + i,
            "USB-A output " + i,
            "TYPEA",
            "IO",
            "1 2.5 4.5",
            "external",
            group="PORT_A",
            gap="Per-port current and ganged limits",
            gate="Requires hub and source switch",
        )
    for i in "12":
        add(
            "USB_C" + i,
            "USB-C output " + i,
            "TYPEC",
            "IO",
            "2.5 7.5 15",
            "external",
            group="PORT_C",
            gap="Cable role contracts and negotiated power",
            gate="Source only with PD_CTL and USB_CTL",
        )
    add(
        "SERVICE",
        "Recovery USB detection",
        "REC",
        "IO",
        ".02 .1 .3",
        group="RECOVERY",
        gate="Host sense only in recovery",
    )
    for name in ("DP", "HDMI"):
        add(
            name,
            name + " interface support",
            "DP",
            "IO",
            ".25 1 3",
            group=name,
            gap="Bridge level interface and permitted auxiliary draw",
            gate="Exclusive native DP or HDMI",
        )
    add(
        "DISPLAY_AUX",
        "Display auxiliary delivery",
        "DP",
        "IO",
        ".05 .2 .5",
        "external",
        group="DISPLAY",
        gap="Native output or bridge power contract",
        gate="One of DP and HDMI",
    )
    add(
        "CAM_CTL",
        "Camera control and sequencing",
        "CAM",
        "IO",
        ".1 .4 1",
        group="CAMERAS",
        gap="Switch and translator control bias",
    )
    for i in "1234":
        add(
            "CAM" + i,
            "CSI camera " + i,
            "CSI",
            "IO",
            "1 3 6",
            "external",
            group="CAMERAS",
            gap="Sensor resolution lanes and illumination",
            gate="Requires CAM_CTL and CSI mapping",
        )
    for bus in ["CAN", "RS485"]:
        for i in "12":
            add(
                bus + i,
                bus + " channel " + i,
                bus,
                "IO",
                ".05 .25 .6",
                group="FIELD",
                gap="Isolation termination and bus duty",
            )
    for bus in ["UART", "SPI", "I2C", "GPIO"]:
        add(
            bus,
            bus + " translators and local logic",
            bus,
            "IO",
            ".02 .1 .3",
            group="FIELD",
            gap="Pulls level conversion and activity",
        )
    add(
        "AUX",
        "Header allocation",
        "GPIO",
        "IO",
        ".1 .5 2",
        "external",
        group="FIELD",
        gap="Aggregate header load and fault protection",
    )
    for id, name, dom, v, group in [
        ("AUDIO", "Optional audio electronics", "AUDIO", ".1 .5 1.5", "EXTRA"),
        ("SD", "Optional SD media", "SD", ".2 .8 2", "EXTRA"),
        ("DEBUG", "Debug interface logic", "DEBUG", ".05 .25 .6", "SERVICE"),
        (
            "STATUS",
            "Local indicators excluding link lamps",
            "LED",
            ".02 .1 .25",
            "NORMAL",
        ),
        ("PROBE", "Test fixture sense burden", "TEST", ".001 .01 .1", "SERVICE"),
    ]:
        add(id, name, dom, "IO", v, group=group)
    add(
        "FUTURE",
        "Expansion allowance",
        "BUS",
        "INPUT",
        owner="RESERVE",
        gap="Unallocated reserve applied once at adapter",
        gate="No additive load",
    )
    return rows


def coverage(rows):
    out = []
    for sheet in read(REG):
        code = sheet["subsystem_id"]
        hits = [r for r in rows if code in r["sheets"].split()]
        require(hits and (ROOT / sheet["schematic_filename"]).is_file(), code)
        out.append(
            dict(
                subsystem=code,
                name=sheet["subsystem_name"],
                status=sheet["implementation_status"],
                owned=" ".join(r["id"] for r in hits if r["subsystem"] == code)
                or "SHARED",
                linked=" ".join(r["id"] for r in hits),
                open_items=" | ".join(r["id"] + " " + r["missing"] for r in hits),
            )
        )
    require(len(out) == 41, "sheet count")
    return out


def validate(rows):
    expected = {r["id"]: r for r in build_loads()}
    require(Counter(r["id"] for r in rows) == Counter(expected.keys()), "inventory IDs")
    require(len(set(r["consumer"] for r in rows)) == len(rows), "duplicate consumer")
    for r in rows:
        require(r["rail"] in RAILS and r["unit"] == "W", "units")
        require(
            {k: str(v) for k, v in r.items()}
            == {k: str(v) for k, v in expected[r["id"]].items()},
            r["id"] + " source mismatch",
        )
        if r["ownership"] == "LOAD":
            a, b, c = [D(r[k]) for k in WATTS]
            require(0 < a <= b <= c, "envelope")
    coverage(rows)
    return True


def generate():
    rows = build_loads()
    validate(rows)
    write(A / "LOAD_REGISTER.csv", rows)
    write(A / "LOAD_COVERAGE.csv", coverage(rows))
    validate(read(A / "LOAD_REGISTER.csv"))
    print(len(rows), "records", Counter(r["ownership"] for r in rows), "41 sheets")


if __name__ == "__main__":
    generate()
