# C02-A · One installed module, 30 proposed units

**Preliminary organization only.** [A06-V Gate 7](../../reviews/A06-V_SYMBOL_READINESS.md)
permits this plan. Gate 8 remains failed. All proposed units require review.
The [comparison](C02A_ARCHITECTURE_COMPARISON.md) explains the grouping.

Use the existing project nickname `ORION-X64` and proposed item
`Jetson_AGX_Orin_64GB`. The underscore spelling for the library would
introduce an unregistered alias. Reserve prefix `U` and proposed reference
`U1` for the complete commercial 64GB production module. Unit indices 1–30
are fixed and non-interchangeable. KiCad CLI 10.0.9 SVG export of the installed
`FPGA_Xilinx_Virtex5:XC5VTX240T-FF1759` example displayed `U?A`, `U?Z` and
`U?AA` at 1, 26 and 27. Apply that suffix sequence through U1AD. Future
annotation across sheets and the single footprint association require separate
verification. A second connector symbol would double the physical inventory.

## Ownership

[Unit registry](unit_registry.csv) · [Interfaces](unit_interfaces.csv) ·
[Review counts](unit_review_status.csv) · [Placement](unit_sheet_mapping.csv)

| Unit | Owner scope | Contacts | Pairs | Isolated |
| --- | --- | ---: | ---: | ---: |
| U1A | Main power, 39 SYS_VIN_HV and 10 SYS_VIN_MV | 49 | 0 | 0 |
| U1B–F | Ground banks 1–5, 49 each | 245 | 0 | 0 |
| U1G | Standby, sleep, button and RTC including D37 | 4 | 0 | 4 |
| U1H | Enable, shutdown, sequencing and supervision | 5 | 0 | 5 |
| U1I | Reset, watchdog and recovery | 4 | 0 | 4 |
| U1J | Two ID contacts, two presence contacts and J62 | 5 | 0 | 5 |
| U1K | Commercial reserved and historical exclusions | 37 | 0 | 37 |
| U1L/M/N | UPHY 0/1/2, each 32 contacts and 16 pairs | 96 | 48 | 0 |
| U1O | Reference clocks | 24 | 12 | 10 |
| U1P | PCIe sidebands | 19 | 0 | 19 |
| U1Q/R | CSI 0–3 and 4–7, each 24 contacts and 12 pairs | 48 | 24 | 48 |
| U1S | Display, four TX pairs and one AUX pair plus controls | 12 | 5 | 4 |
| U1T | USB 2.0 and two applicable controls | 10 | 4 | 9 |
| U1U | Dedicated Ethernet and management | 18 | 0 | 18 |
| U1V | UART | 16 | 0 | 16 |
| U1W | SPI | 14 | 0 | 14 |
| U1X | I2C | 14 | 0 | 14 |
| U1Y | CAN | 4 | 0 | 4 |
| U1Z | GPIO, PWM and auxiliary clock | 40 | 0 | 40 |
| U1AA | Audio and I2S | 16 | 0 | 16 |
| U1AB | SDMMC | 6 | 0 | 6 |
| U1AC | JTAG and debug | 9 | 0 | 2 |
| U1AD | Fan and thermal alerts | 4 | 0 | 4 |
| **Total** | **30 units** | **699** | **93** | **279** |

The immutable key is `ORIN-PIN-` plus the official position. Each appears
once. Secondary uses reference the same key. DMIC options on GPIO and
storage-related controls stay with their original owners. UART strap
conditions remain review flags. Do not convert a CSI alternative into
additional contacts or duplicate UPHY in PCIe, USB or Ethernet. Annotate
the existing pair with its controller, physical lane, polarity, directional
evidence and possible roles. No lane, mode or firmware function is selected.

## Return bank sizing

Sort the 245 individual GND contacts by connector letter then numeric
position, skipping holes. For zero-based ordinal `j` and `n` banks assign
`1 + floor(j × n / 245)`. These consecutive regions aid matrix lookup
without implying electrical partitions. Each bank is 35.56 mm wide.

| Banks | Members per bank | Tallest body, mm | Width including main power and side clearances, mm |
| ---: | --- | ---: | ---: |
| 4 | 62, 61, 61, 61 | 104.14 | 314.96 |
| 5 | 49 each | 88.90 | 375.92 |
| 6 | Five of 41 and one of 40 | 76.20 | 436.88 |
| 7 | 35 each | 68.58 | 497.84 |

Five is the smallest equal partition among these options. Its bodies match
U1A in height and fit with it in one 378.46 mm row. Four raises the maximum
height and creates unequal check totals. Six or seven require another row
or sheet. Keep the two supply groups visually distinct. D37 is the sole
PMIC_BBATT contact in U1G. J62 is outside the 245 returns. No net, power
flag, stacked terminal or hidden contact was introduced.

## Hold schedule

The [A06-V findings](../../../validation/A06V_findings.csv) retain the original
citations and required evidence. The controlled `unit_exceptions` table joins
each isolated position to its owner, finding IDs, unchanged disposition and
denied connection permission. Candidate type and proposed change are separate
fields. A proposal never replaces a candidate during planning.

| Group | Positions | Treatment |
| --- | ---: | --- |
| A06V-001 and 004 | 3 | Keep E27 positive adjacent to E26 negative. Hold both directions and terminations. Hold J60 drive pending sleep-state evidence. |
| A06V-002, 005, 006, 013, 017 | 3 | A61, L52 and L55 drive or sequence unresolved. No inferred topology or active-high drive. |
| A06V-003 | 1 | D37 voltage range conflict stays open. |
| A06V-007 | 1 | J62 has a mandatory future zero-ohm ground path check. No connection made. |
| A06V-008, 009, 018 | 37 | Keep L53 open on commercial parts, exclude Industrial supply. Keep L41/L42/L44/L45/L47/L59 legacy-only and 30 other reserved positions open. |
| Presence and identification | 4 | A3 and L63 are distinct ends of one internal loop. K40 internally open and H40 internally grounded remain distinct. |
| Unused clocks | 8 | Retain visible positions and unused status. |
| Configurable roles | 167 | 153 mode, eight strap and six interface reviews require configured behavior, firmware or topology evidence. |
| A06V-010 and 022 | 55 | Quarantine 48 CSI and seven USB2 template defaults independently of physical pair validity. |

The first eight rows cover 224 non-accepted positions. The 55 additional
quarantines fall within the 475 preliminary candidates. All 699 permissions
remain denied, including the 420 without an isolation marker. Global source,
variant, pull, timing, diagram and link findings still apply. Use the
[review](../../reviews/C02-A_SYMBOL_ARCHITECTURE_REVIEW.md) for release gates.
