# D01-C1 · Concurrency at the controller boundary

**CONFIRMED_RESOURCE_AVAILABILITY** describes documented resources only. The C1 assignment remains [UNRESOLVED_MAPPING](D01-C1_C1_LANE_CONFLICT.md). All example combinations are capacity checks. No PCIe endpoint, switch or production lane is selected.

## Count independently of the port names

NVIDIA Jetson AGX Orin Series Modules Data Sheet DS-10662-001 v1.81 pp13, 36, 40 and Design Guide DG-10653-001 v1.81 pp36–38 Tables 7-4 through 7-6 and §7.2 pp45–49 are the basis. One option per block, independently selected. A controller configured as an endpoint cannot serve as a root.

| Block | One documented option | Alternative | Consequence |
|---|---|---|---|
| UPHY0 | #1 USB P0/P1/P2, C1 x1 and C4 up to x4 | #2 P1/P2, C0 x1, C1 x1 and C4 up to x4 | Trading P0 adds a root. C1 is held in both. |
| UPHY1 | #1 C5 up to x8 RP | #2 C5 EP | Count C5 only as RP. |
| UPHY2 | #1 MGBE for 10GbE | #2 C7 up to x8 RP or #3 C7 EP | MGBE and a C7 root are mutually exclusive here. The separate RGMII GbE path does not add a root. |

In the D01-B three-SuperSpeed-link plan, C1, C4 and C5 offer **three logical roots** with up to 13 PCIe lanes. Four separate direct endpoints cannot occupy three roots. Two M-key NVMe endpoints assumed x4 each can consume two wider roots, leaving one x1 for either wireless or expansion. A reduced-width link does not free another root and no bifurcation into additional controllers is documented. Excluding the disputed C1 leaves two undisputed root identities in this count. There is no production allocation.

**Correction to any blanket three-root interpretation.** The owner asks for six USB connectors, not six independent host links. With two SuperSpeed uplinks and hub sharing, option #2 can expose C0, C1, C4 and C5 as four logical roots with up to 14 lanes. For two x4 SSDs, this leaves two x1 controllers. The direct comparison therefore requires x1-capable wireless and x1-compatible expansion. A requirement for three simultaneous x4 links would invalidate it. Without resolving C1 only three of the four identities are undisputed. Neither case proves operation.

## Alternatives with the same owner objectives

Bandwidth figures use the Gen4 ceiling of 16 GT/s × 128/130 ÷ 8 per lane, per direction. Approximate encoded-data ceilings are x1 1.97, x4 7.88 and x8 15.75 GB/s before packets and contention. These are upper comparisons. Lower negotiation, device limits and sharing reduce throughput. A hub shares its uplink, at most 10 Gbit/s raw per Gen2x1 SuperSpeed link in this comparison (DG p41). USB2 companion topology is separate.

| Alternative and class | Controllers, links and simultaneous reach | Clocks, reset and software | Power, heat and qualification cost |
|---|---|---|---|
| A · Direct, INCOMPATIBLE_CONFIGURATION under #1 | Two SSD links up to x4 each, one x1 client. Fourth direct device has no root. Three USB links still need a hub. | Separate RP reference, request and reset per active client. Confirm RP mode and BSP enable. | No switch overhead. S12 excludes wireless and slot. Include both SSD startup peaks and hub draw. |
| B · Switch, HYPOTHETICAL_ARCHITECTURE | Example with C4 x4 direct SSD and C5 x4 or x8 upstream to three downstream ports for SSD x4, radio x1 and expansion x1 or wider. Does not rely on C1. Three ports share 7.88 or 15.75 GB/s upstream at best. | Qualify switch upstream and downstream clocking, buffers, reset order, wake, enumeration, BAR space, boot storage and error handling. | Switch core, IO, auxiliary supply, reference distribution and losses add local heat. S13 2/5/10 W is an unverified proxy. Verify port count, simultaneous rates and thermal limits. |
| C · Other wireless transport, CONDITIONAL_ARCHITECTURE | Keep C4/C5 for SSDs, C1 x1 for expansion under #1. A compatible USB or SDIO radio avoids one PCIe root but consumes a USB branch or a supported SDIO instance. | Verify E-key pin support, host availability, SD card conflict, Bluetooth companion, reset, wake and radio driver. Never infer support from socket keying. | Retain radio TX and standby. Add bridge or level shifting and rail losses if needed. Test coexistence and throughput. |
| D · Exclusive expansion, CONDITIONAL_ARCHITECTURE | Two x4 SSDs and one x1 path shared by radio or expansion. Both services cannot run at once. | Gate clock and power, isolate inactive links, verify reset and boot policy. No assumed hot swap. | Budget isolation, switching and off leakage. A fault must not enable both. No owner waiver assumed. |
| E · Hub consolidation, CONDITIONAL_ARCHITECTURE | Two uplinks could serve one direct multifunction port and a hub supplying four A and the other C for host use. Another topology may be necessary for role swapping. Enables F. | Check hub fanout, USB2 companions, Type-C orientation, data-role mux, wake and recovery bypass. Clock and reset the hub independently. | Controller, PHY, mux, PD, VCONN, port switches and exported power remain. Shared bandwidth provides no VBUS reduction. |
| F · Alternate documented options, CONDITIONAL_ARCHITECTURE | UPHY0 #2 plus C5 RP and MGBE yields the two x4 plus two x1 paper case. C7 RP would displace native MGBE and require a different 10GbE path with its own resources. | Verify all four clocks, CLKREQ and resets, C1 correction, BSP combination and simultaneous training. | Retain both new endpoints and USB hub costs. S13 includes a switch, so it cannot represent this alternative unchanged. Measure peak and steady draw. |

## Other simultaneous restrictions

* Preserve four SuperSpeed A, two multifunction C and the desired 10GbE plus GbE. Four USB2 ports and three or two SuperSpeed roots cannot provide six independent links. Plan host fanout for both generations. At most one device-role port at once (DG §7.1 p38). Keep same-port power source and sink exclusive. USB recovery uses USB0 and optionally P1 (p108). A downstream host port cannot simply become a recovery device.
* Native DP and HDMI share pins (DG p65). Preserve selectable capability. Concurrent native outputs are unsupported. DP MST does not prove simultaneous HDMI. Type-C alternate mode may consume SuperSpeed pairs.
* Four CSI cameras remain conditional on lane/trio grouping, sensor modes, virtual channels, capture bandwidth, control buses, clocks and power (DS §5.15 p40). RGMII and MGBE require distinct PHY support, clocks and supplies. Check CAN ×2, RS-485 ×2, UART, SPI, I²C, GPIO expansion and both PWM fans for simultaneous pinmux, voltage, boot strap, translator and safe-state conflicts. Keep monitoring, autonomous thermal protection and recovery available.
* Before declaring a configuration viable, freeze endpoint minimum widths and concurrent throughput, port role combinations, supported production BSP and per-rail limits. Verify simultaneous traffic, resets, wake and fault behavior on authorized hardware. No capacity count grants physical release.
