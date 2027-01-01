"""Resource count only. Acceptance here never releases a physical lane."""

import hashlib
from pathlib import Path

HERE = Path(__file__).parent
TRACE = "d9294f49e93011e2bdf8e0bd17e0ddad21490c99c7171f5cd13ac1e9f3d44c70"
HOLD = "UNRESOLVED_MAPPING"
CONDITIONAL = "CONDITIONAL_ARCHITECTURE"
HYPOTHETICAL = "HYPOTHETICAL_ARCHITECTURE"


def screen(
    *,
    config,
    roots,
    devices,
    usb,
    ss_ports,
    hub,
    mgbe=True,
    c5="RP",
    fanout=0,
    classification=CONDITIONAL,
    c1=HOLD,
    evidence=TRACE,
    labels=(3, 3, 1)
):
    def require(condition, reason):
        if not condition:
            raise ValueError(reason)

    require(
        evidence
        == TRACE
        == hashlib.sha256((HERE / "c1_lock.json").read_bytes()).hexdigest(),
        "stale",
    )
    require(c1 == HOLD and labels == (3, 3, 1), "C1 quarantine")
    require(config in (1, 2) and c5 in ("RP", "EP"), "mode")
    resources = {"C1": 1, "C4": 4}
    if config == 2:
        resources["C0"] = 1
    if c5 == "RP":
        resources["C5"] = 8
    if not mgbe:
        resources["C7"] = 8
    available = {0, 1, 2} if config == 1 else {1, 2}
    require(len(usb) == len(set(usb)) and set(usb) <= available, "USB lanes")
    require(
        ss_ports >= len(usb) and (ss_ports == len(usb) or hub and usb), "hub required"
    )
    require(len(roots) == len({name for name, _ in roots}), "repeated root")
    for name, width in roots:
        require(
            name in resources and width in (1, 2, 4, 8) and width <= resources[name],
            "root or width",
        )
    require(fanout == 0 or (fanout >= 2 and roots), "downstream ports")
    require(devices == len(roots) + max(0, fanout - 1), "endpoint count")
    require(classification == (HYPOTHETICAL if fanout else CONDITIONAL), "overclaim")
    return {"count": len(resources), "mapping": HOLD, "hardware": "DENIED"}
