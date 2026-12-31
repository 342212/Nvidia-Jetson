# D01-B · Operating windows and compatibility

[Scenarios](OPERATING_SCENARIOS.csv) identify path context and one evaluated snapshot. [Participation](SIMULTANEITY_MATRIX.csv) joins every load to each snapshot. Relative timing and actual events remain governed by the [D01-A event contract](../SEQUENCING.md). All 19 original states occur on these paths. The 64 transitions are unchanged. No scenario establishes a measured duty cycle, timing permission, validated lane assignment or accepted device combination.

## Conditions

Each scenario ID plus load ID identifies a sensitivity case at the [load plane](LOAD_REGISTER.csv). The low, mid and high columns are simultaneous, ordered screen points. Use one column in one snapshot at a time. The 0 W allocation on OFF marks a disabled dynamic function. Off-state leakage is unknown. Structural stage and reserve rows have no additive consumer term. Independent BACKUP is excluded from the main path. For OFF with only D37 alive, no adapter energy is credited and retention time remains unknown. No zero indicates an absence of battery draw, residual leakage or stage loss.

| Mode or override | REV-A sensitivity in W or ratio | Intended challenge |
|---|---|---|
| PERFORMANCE | 30 / 50 / 60 W | Full-module screen before split |
| BOOT | 10 / 25 / 50 W | Initialization below and up to a heavy compute label, excluding capacitor charge |
| ACTIVE | 15 / 30 / 50 W | Lower through upper optimized labels |
| IDLE | 5 / 10 / 20 W | Fourfold spread with an inactive OS workload |
| SLEEP | 0.5 / 2 / 5 W | Retention sensitivity only |
| STOP | 3 / 10 / 30 W | Reduced activity with residual main-rail demand |
| LOW | 5 / 10 / 15 W | Lower profile screen |
| S05 idle IO | 0.25 times each active IO tier | Partial activity on attached functions |
| S14 and S22 | Both fans at high tier | Maximum proxy cooling demand |
| S15 and S25 | Each starting motor at twice its running tier or one stalled motor at three times and the other at high | Compare startup and failure separately. Demand replaces running power |

As in [the profile review](PROFILE_REVIEW.md), the 80/20 module split is hypothetical. The rows test order-of-magnitude sensitivities where the duty, speed curve and electrical data are missing. No motor model or upper bound is inferred. Measure peak, duration and repetition on actual hardware. S22 is targeted at 50 °C. Other temperatures for that row are comparison sweeps only.

The study durations are rectangular integration windows. One day represents 24 h duty, one hour a sustained exercise, ten minutes an activity run, one minute a stress interval, ten seconds an initialization or flush trial and one second a switching or motor trial. The 20 ms window tests G14 independently of software completion. Actual timing is unknown. Do not sum windows along a graph path. S21 is one attempted cycle. Assess repeated energy using actual retries, cooling intervals and limits on retrigger. S23 assumes a local software restart with rails present. S27 assumes a full safe teardown before cold re-entry. No autonomous restart permission follows.

S19 retains the last workload only for a conservative power interruption energy calculation. S20 contrasts prompt load shedding. Neither allows voltage collapse, continued IO after CPO withdrawal, or adapter contribution after removal. In S18 the storage loads precede CPO withdrawal. S29 isolates a possible flush while software still runs. Include worst-case write completion and file system timing, actual data integrity testing and sufficient independent energy before claiming shutdown autonomy. S26, S30 and S31 are separate reduced-demand sensitivities. They impose no new timers. Keep EL047–049 unresolved. Before reapplying main power after shutdown verify residual MV below 100 mV and the original latch policy.

## Independent resource challenge

The original NVIDIA Jetson AGX Orin Series Modules Design Guide DG-10653-001 v1.81 constrains these combinations. Resource exclusions were rechecked against the printed chapters, independently of the power sums.

| Class | Scope and disposition |
|---|---|
| A · supported | Individual capabilities and documented power states exist. No complete simultaneous carrier load vector has physical support evidence. |
| B · conditional | All rows except S13. S12 exercises two storage endpoints, both networks, four CSI cameras, one native display, field buses, a hub and six powered output ports. It omits radio and external PCIe. This removes a known root-count conflict. Platform support, clocks, signal integrity, power, firmware and pinmux remain open. |
| C · hypothetical | S13 adds a radio, external card, PCIe fanout allowance, audio and SD. Concurrent wattage is a stress case. Fanout and clock availability are unverified. |
| D · excluded | Simultaneous direct native DP and HDMI, six dedicated native SuperSpeed hosts, two simultaneous native device ports, a port sourcing and sinking at once, or UPHY2 C7 x8 and MGBE together. Do not calculate these as buildable configurations. |

* DG pp36–38 Tables 7-4 to 7-6 require one configuration per UPHY block. In a direct study using three SuperSpeed links (two Type-C plus hub uplink), the alternative PCIe C0 x1 is unavailable. MGBE also excludes C7 x8. The remaining C1, C4 and root-mode C5 cannot directly serve four independent endpoints if both drives, wireless PCIe and a slot demand separate roots. Test a qualified fanout device, alternative wireless transport, or sharing additional USB bandwidth. Do not assign any lane from the power model.
* DG §§7.3 and 8 pp55,61 distinguishes the multi-gigabit controller from the RGMII interface. Keep external PHYs and support loads separate. DG ch9 p65 permits one native display choice. S06 exercises HDMI and S12 exercises DP. DG ch10 p78 permits camera combinations including four quad-lane sensors, subject to throughput and memory bandwidth. Resolve CSI lane groups, camera clocks and simultaneous bandwidth.
* DG §7.1 p38 and §18.1 p108 constrain USB device and recovery roles. S17 assumes USB0 in device mode. SuperSpeed recovery, if used, requires port 1. SERVICE is a conditional local sensing allowance only. Neither VBUS nor ID detection is required for force recovery. Verify host isolation and strap sampling.
* Confirm bus multiplexing, system software, pinmux quarantine, conversion and auxiliary control costs, partner role contracts, display bridging and header voltage domains under each case. The independent review specifically raised the PCIe root conflict and the developer-only ID EEPROM exclusion. The inventory accounts for possible fanout and excludes the reference EEPROM per DG p15.
