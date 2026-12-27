"""A06-C interpretation rules for the hash-locked Orin sources. No selected modes."""
import re

PIN = "Jetson_AGX_Orin_DG"
GRID = "Jetson_AGX_Orin_Pin_Matrix"
MUX = "Jetson_AGX_Orin"
LEGEND = "Readme_Legend_Revision_History"
LEGACY = {"L41", "L42", "L44", "L45", "L47", "L59"}
EXCEPTIONS = {
    "A3": "PRSNT0/GND_LOOP_0", "L63": "PRSNT1/GND_LOOP_1",
    "J62": "RSVD Connect to GND through 0Ω resistor",
    "L53": "JAO: RSVD\nJAOi: SYS_VIN_SV",
}
CRITICAL = {"H6": "RGMII_RD2", "L6": "GPIO02", "L48": "UART4_RX",
            "L49": "UART4_CTS", "H48": "RSVD", "L53": "SYS_VIN_SV",
            "J62": "RSVD", **dict.fromkeys(LEGACY, "RSVD")}
# PIN K/L versus the specific commercial function in DG 5-1. Never resolve by vote.
HOLDS = {
    "E26": "PIN Output vs E27 Input and DG 7-14 input clock pair",
    "J60": "PIN Output vs DG Bidir",
    "A61": "PIN Bidir open-drain vs DG Input CMOS",
    "L52": "PIN open-drain vs DG CMOS",
    "D37": "PIN lower endpoint 1.8 V vs DG and DS 1.85 V (C016)",
}
SYSTEM = {
    "SYS_RESET_N": "RESET", "PERIPHERAL_RESET_N": "RESET", "WDT_RESET_OUT_N": "RESET",
    "FORCE_RECOVERY_N": "RECOVERY", "THERM_ALERT_N": "THERMAL",
    "VCOMP_ALERT_N": "THERMAL",
}
FAMILY = {
    "HDMI/DP": "DISPLAY", "GbE": "ETHERNET", "CSI": "MIPI_CSI",
    "USB 2.0": "USB_2", "USB 20": "USB_2", "PCIe": "PCIE", "Fan Tach": "THERMAL",
    "UPHY": "MULTIFUNCTION", "USB_PWR": "POWER_CONTROL", "CLK": "REFERENCE_CLOCK",
    "V10_GP1": "GPIO", **{k: k for k in ("GPIO", "I2C", "UART", "SPI", "CAN", "PWM",
                                            "I2S", "SDMMC", "JTAG")},
}
POWER = {"SYS_VIN_HV", "SYS_VIN_MV", "PMIC_BBATT"}
TYPES = {"Input": "input", "Output": "output", "Bidir": "bidirectional"}
# DG Table 21-1. Only covered names and groups, subject to specific overrides.
MPIO = re.compile(r"(?:I2S|CAN|FAN|RGMII|ENET|GPIO|DP2|I2C|DP\d_AUX|MID|PEX_C\d_|"
                  r"PEX_WAKE_N|PWM|SDCARD|SPI|SYSTEM_OC_N|WDT_RESET_OUT_N|VCOMP_ALERT_N|"
                  r"MODULE_SLEEP_N|FORCE_RECOVERY_N|SLEEP_REQ_N|MODULE_SHDN_N|THERM_ALERT_N|"
                  r"POWER_BTN_N|NVJTAG_SEL|NVDBG_SEL|JTAG|UART|UFS)")


def clean(value):
    return None if value in ("", None, "−", "na") else value


def classify(pin, mux, name):
    pos, function = pin["C"], pin["H"]
    if name == "RSVD":
        return "RESERVED", "RESERVED"
    if name == "GND":
        return "GROUND", "GROUND"
    if name in POWER:
        return ("RTC" if name == "PMIC_BBATT" else "POWER_INPUT"), "SUPPLY"
    if name in ("MID0", "MID1", "PRSNT0", "PRSNT1"):
        return "MODULE_ID" if name.startswith("MID") else "PRESENCE", "FIXED_FUNCTION"
    category = FAMILY.get(function, "UNCLASSIFIED")
    if function == "SYSTEM":
        category = SYSTEM.get(name, "POWER_CONTROL")
    if pin["L"] == "PCIe Diff pair":
        category = "REFERENCE_CLOCK"
    if pin["A"].startswith("UART_"):
        category = "DEBUG" if name.endswith("_DEBUG") else "UART"
    if pin["A"].startswith("MGBE_"):
        category = "ETHERNET"
    choices = {mux.get(c) for c in "FGHIJ"} - {"", None}
    if mux.get("F") or len(choices) > 1:
        status = "CONFIGURABLE"
    elif len(choices) == 1 and not clean(pin.get("I")):
        status = "FIXED_FUNCTION"
    else:
        status = "UNCERTAIN"
    return category, status


def unused(pos, name, pin):
    if pos == "J62":
        return "PIN J395 and DG p112: ground via zero-ohm path."
    if name == "RSVD":
        return "PIN legend D31: leave open unless explicitly directed otherwise."
    if name in POWER or name == "GND":
        return None
    if pin["L"] in ("UPHY Diff Pair", "PCIe Diff pair", "USB2 Diff pair",
                    "HDMI/DP Diff pair", "MIPI D-PHY/C-PHY"):
        if pos in ("E26", "E27"):
            return None
        if name.startswith("UPHY_RX") or (name.startswith("UPHY_REFCLK") and pin["K"] == "Input"):
            return "DG 21-2: unused input may be open or pulled to ground through 10 kΩ."
        if name.startswith("UPHY_REFCLK"):  # REFCLK3 is documented as an output
            return None
        return "DG 21-2: leave open when unused in this role."
    if MPIO.match(name):
        return "DG 21-1: may be open if unused, subject to strap and specific pin rules."
    return None


def electrical(pin, mux, name):
    pos = pin["C"]
    if name == "RSVD":
        return (None, "MODULE", *([None] * 10), unused(pos, name, pin), *([None] * 6))
    direction, kind = clean(pin["K"]), clean(pin["L"])
    low = high = nominal = basis = standard = domain = None
    if kind and kind.startswith("Power:"):
        domain = name
        if pos != "D37":
            low, nominal, high = {"SYS_VIN_HV": ("7", "12", "20"),
                                  "SYS_VIN_MV": ("4.75", "5", "5.25")}[name]
            basis = "DS 7-2 p49 recommended operating at connector"
        else:
            basis = "C016 hold. Retain DS 7-2 in REQ-PWR-0015 only."
    elif kind and kind != "GND":
        standard = "OPEN_DRAIN" if kind.lower().startswith("open") else kind.split(" ")[0]
        if standard not in ("OPEN_DRAIN", "CMOS"):
            standard = kind
        else:
            domain = kind.split(" (")[0]
            values = re.findall(r"(\d+\.\d+)V", domain)
            if len(values) == 1:
                nominal = values[0]
            basis = "PIN L domain only. Tolerance is not an operating maximum."
    if pos == "L62":
        domain, nominal, basis = "Pull-up", "3.3", "DG 5-1 p17 pull-up only"
    if pos in ("J60", "A61", "E26"):
        direction = None
    if pos in ("A61", "L52"):
        standard, domain, nominal, basis = None, "1.8V", "1.8", "DG 5-1 p17 and PIN L. Drive type disputed."
    # Explicit signal meanings only, never an inferred suffix convention.
    active = {"L10": "LOW", "L55": "LOW", "L54": "HIGH", "L62": "HIGH", "L58": "LOW"}.get(pos)
    por = clean(pin["N"])
    pull = {"pu": "PULL_UP", "pd": "PULL_DOWN"}.get(por)
    return (direction, "MODULE", domain, nominal, high, low, standard, active, None, pull, por,
            None, unused(pos, name, pin), basis, clean(pin["M"]), clean(mux.get("AE")),
            clean(mux.get("X")), None, None)


def candidate(pos, category, direction, standard):
    if category in ("POWER_INPUT", "RTC", "GROUND"):
        return "power_in", "MEDIUM", "Module supply input or ground reference. Check power flags and optionality."
    if pos in HOLDS or pos == "E27" or not direction:
        return "unspecified", "LOW", "Explicit termination, ambiguous drive or no direction. Resolve before ERC."
    if standard == "OPEN_DRAIN" and direction == "Output":
        return "open_collector", "MEDIUM", "KiCad sink-only candidate for documented open-drain output."
    return TYPES[direction], "MEDIUM", "PIN K module direction only. Review selected mode, buffers and drive."


def requirement_links(pin, mux, name, category, options):
    """Review relevance, never mode selection or approval. Separate universal inventory checks."""
    links = {"REQ-CON-0201": "INVENTORY", "REQ-CON-0202": "INVENTORY"}

    def add(prefix, *ids, scope="SIGNAL"):
        for i in ids:
            links[f"REQ-{prefix}-{i:04d}"] = scope

    pos = pin["C"]
    for n, k in enumerate(("H6", "L6", "L48", "L49", "H48", "L41", "L42", "L44", "L45", "L47", "L59"), 210):
        if pos == k:
            add("CON", n)
    if pos in ("L53", "J62"):
        add("MOD", 201 if pos == "L53" else 202)
    if category in ("RESERVED", "GROUND"):
        return links
    if name in POWER:
        add("PWR", *{"SYS_VIN_HV": (1, 5, 12, 201), "SYS_VIN_MV": (2, 6, 13, 202),
                     "PMIC_BBATT": (4, 8, 15, 203, 204)}[name])
        if name != "PMIC_BBATT":
            add("MOD", 37)
            add("PWR", 205)
            add("SEQ", 34, 52, 201)
            add("SEQ", 36 if name == "SYS_VIN_MV" else 46)
    seq = {"L60": (31, 48, 49, 206), "L55": (32, 201, 202, 204),
           "L62": (33, 47, 48, 50, 51, 205, 207), "L54": (38, 46, 203, 204),
           "L58": (39, 206), "L10": (40,), "L61": (41,)}
    add("SEQ", *seq.get(pos, ()))
    if pos == "L10":
        add("MOD", 206)
    elif mux.get("X"):
        add("MOD", 203)
    if category == "CAN":
        add("CAN", {"CAN0_DIN": 45, "CAN0_DOUT": 145, "CAN1_DOUT": 201, "CAN1_DIN": 202}[name])
    if category == "MIPI_CSI":
        add("CAM", 203, 204, 205, scope="CONDITIONAL")
    if category == "DISPLAY":
        add("DSP", 201, 203, scope="CONDITIONAL")
    if name.startswith("DP2_AUX"):
        add("I2C", 201)
    if category == "I2C" or name.startswith("DP2_AUX"):
        add("I2C", 23, scope="CONDITIONAL")
        if name.startswith("I2C1_"):
            add("I2C", 202, 205)
        if name.startswith("I2C2_"):
            add("I2C", 203, 204)
    # DG 55–57. MGBE MDC/MDIO are management signals. Only the UPHY
    # alternative below carries a conditional serial line-rate constraint.
    if category == "ETHERNET" and not pin["A"].startswith("MGBE"):
        add("ETH", 203)
    if pos == "H6":
        add("ETH", 42)
    if pos == "L6":
        add("GPIO", 43, 201)
    if pos in ("L48", "L49"):
        add("UART", 44 if pos == "L48" else 144)
    if name.startswith("UART") and mux.get("X"):
        add("UART", 201, scope="CONDITIONAL")
    if category == "DEBUG":
        add("UART", 202)
    if name.startswith("PEX_CLK"):
        add("CLK", 201)
    if pin["H"] == "UPHY":
        add("SYS", 205)
        for family, controller, lane, _ in options:
            if controller in ("C5", "C7"):
                add("PCIE", 201, scope="CONDITIONAL")
            if controller == "C0":
                add("PCIE", 202)
            if controller == "C7":
                add("ETH", 201)
            if family == "MGBE":
                add("ETH", 202, scope="CONDITIONAL")
            if family == "USB_SUPERSPEED":
                if controller == "P1":
                    add("USB", 202, scope="CONDITIONAL")
                if pin["K"] == "Output":
                    add("TEST", 201, scope="CONDITIONAL")
    if category == "USB_2":
        add("USB", 203, 204, 205, 206, 207, 209, scope="CONDITIONAL")
        add("PCB", 202)
        if name.startswith("USB0_"):
            add("USB", 201)
    if category == "SPI":
        if name.endswith("_CLK"):
            add("SPI", 53, 55, 56, 57, 61, 63, 64, 65, 69, 70, scope="CONDITIONAL")
            if name == "SPI1_CLK":
                add("SPI", 201)
        elif "_CS" in name:
            add("SPI", 58, 59, 60, 66, 67, 68, scope="CONDITIONAL")
        elif name.endswith("_MISO"):
            add("SPI", 71, 72, 76, 77, scope="CONDITIONAL")
        elif name.endswith("_MOSI"):
            add("SPI", 73, 74, 75, scope="CONDITIONAL")
    if MPIO.match(name):
        add("GPIO", 203, scope="CONDITIONAL")
    if pin["M"] == "CZ":
        add("GPIO", 202)
    if pin["L"].startswith("CMOS"):
        add("GPIO", 16, 17, 18, 19, scope="CONDITIONAL")
    elif pin["L"].lower().startswith("open") and pos not in HOLDS:
        add("GPIO", 20, 21, 22, 24, scope="CONDITIONAL")
    if pos in ("L15", "G7"):
        add("AUD", 201 if pos == "L15" else 202, scope="CONDITIONAL")
    if name in ("NVJTAG_SEL", "JTAG_TRST_N"):
        add("TEST", 202 if name == "NVJTAG_SEL" else 203)
    if name in ("FAN_PWM", "FAN_TACH"):
        add("THM", 201 if name == "FAN_PWM" else 202)
    return links


def require(condition, context):
    if not condition:
        raise ValueError(context)


def pair_member(pin, mux):
    """Identify a pair only with PIN electrical/usage evidence, never by suffix alone."""
    name, kind, desc = pin["D"], pin["L"], pin["J"]
    if kind not in ("UPHY Diff Pair", "PCIe Diff pair", "MIPI D-PHY/C-PHY",
                    "HDMI/DP Diff pair", "USB2 Diff pair") and pin["M"] != "DP_AUX":
        return None
    key, polarity = name.rsplit("_", 1)
    require(polarity in ("P", "N"), name + " polarity")
    sign = re.search(r"[+–−-]", desc)
    require(sign and (sign[0] == "+") == (polarity == "P"), name + " PIN polarity")
    options = set()
    if kind == "UPHY Diff Pair":
        family = "UPHY"
        block, direction, lane = re.match(r"UPHY block (\d+), (Receive|Transmit) Lane (\d+)", desc).groups()
        controller = "UPHY" + block
        side = {"Receive": "RX", "Transmit": "TX"}[direction]
        require(key.startswith("UPHY_"+side) and pin["K"] == {"RX":"Input", "TX":"Output"}[side],
                name + " direction")
        # MUX slots can repeat a capability. Validate each side against DG p37 independently.
        for col in "GHIJ":
            if not mux.get(col):
                continue
            match = re.fullmatch(r"(PEX|USB3|XFI)(\d*)_(TX|RX)(\d*)([PN])", mux[col])
            require(match and match[3] == side and match[5] == polarity, name + " option polarity")
            role, index = match[1], match[2]
            label = {"PEX": "PCIE", "USB3": "USB_SUPERSPEED", "XFI": "MGBE"}[role]
            prefix = {"PEX": "C", "USB3": "P", "XFI": "MGBE"}[role]
            if role == "USB3":
                index = match[4]
            options.add((label, prefix+index, match[4] or None, "MUX G:J / DG p37"))
        require(options, name + " no documented option")
    elif kind == "PCIe Diff pair":
        family = "REFERENCE_CLOCK"
        block = re.match(r"UPHY block (\d+) Reference Clock (\d+)", desc)
        if block:
            controller, lane = "UPHY"+block[1], block[2]
            ref = {"UPHY_REFCLK1":"C7", "UPHY_REFCLK2":"MGBE", "UPHY_REFCLK0":"C5",
                   "UPHY_REFCLK4":"UNUSED"}[key]
        else:
            # The printed controller number differs from the module clock suffix.
            controller = "PIN controller #" + re.search(r"controller #(\d+)", desc)[1]
            lane = None
            ref = "UNUSED" if key in ("PEX_CLK2","PEX_CLK3","UPHY_REFCLK3") else "PCIe output"
        options.add(("REFERENCE_CLOCK", ref, None, "DG p45 Table 7-14"))
    elif kind == "MIPI D-PHY/C-PHY":
        family = "CSI_DPHY"
        group, role = re.match(r"Camera, CSI (\d+): DPHY (Clock|Data \d+)", desc).groups()
        controller = "CSI" + group
        lane = None if role == "Clock" else role.split()[1]
        require(key == controller + ("_CLK" if lane is None else "_D"+lane), name + " CSI lane")
    elif kind == "HDMI/DP Diff pair":
        family, controller = "DISPLAY_TX", "DP2"
        lane = re.search(r"DisplayPort 2 Lane (\d+)", desc)[1]
        require(key == "HDMI_DP2_TX"+lane, name + " display lane")
        hdmi = re.search(r"HDMI (?:Lane (\d+)|Clk Lane)", desc)[1]
        options.add(("HDMI", "HDMI", hdmi, "PIN J (null lane denotes clock)"))
    elif kind == "USB2 Diff pair":
        family, controller, lane = "USB_2", "USB"+re.search(r"Port (\d+)", desc)[1], None
        require(key == controller, name + " port")
    else:
        family, controller, lane = "DISPLAY_AUX", "DP2", None
        require(key == "DP2_AUX_CH" and "Aux" in desc, name + " AUX")
    return key, polarity, (family, controller, lane, pin["K"]), sorted(options)
