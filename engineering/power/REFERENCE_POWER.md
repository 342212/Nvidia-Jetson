# D01-A | What the A05 carrier actually does

**Reference only.** NVIDIA P3737-A05 Concept, K, 38 sheets, BOM 699-13737-0000-500 K Design, Allegro 2023-10-25, ODB++ and assembly 142-13737-1000-A05. The assembly drawing predates the layout export. These are design views, with no proof of a physical build. NVIDIA DG-10653-001 v1.81 §5.1.1 explicitly cautions that the developer kit's observed sequencing can differ from the current guide.

| Concept sheets | Reconstructed path and control | Implication for ORION |
|---|---|---|
| 28, 29, 31, 32 | Barrel clamp and opposed common-source FET pair, two reversible Type-C paths. Diode-combined bias and local regulator start PD logic ahead of source selection. Logic qualifies the consumer gates. Separate switched 5 V provider paths report overcurrent and have port bleeds. | Prevent cross-source drive, provider/sink overlap and negotiation deadlock. No proof of seamless transfer, calibrated OV cutoff, regulated inrush or a dedicated upstream fuse. |
| 32, 36, 34 | Selected bus feeds a standby buck before the HV gate. A standby linear regulator powers control. The button controller requests separate main HV and MV switches. | Preserve control through teardown. The Power checklist row 17 shorthand obscures the upstream tap. A supply derived entirely after its own gate would deadlock. |
| 3–6, 32 | A divider and open-drain supervisor detect source loss. Presence, shutdown and MCU paths converge on power control. The RTC feed uses diode steering between auxiliary and battery sources. | The drawing's falling estimate is already below the commercial HV floor. Verify earlier warning and hold-up independently. The reference SV link must be excluded. Keep J62 separate from plain returns. |
| 33–36 | Carrier authorization enables the 1.8 and 3.3 V paths. The latter uses MV controller bias. The PCIe buck-boost has separate input/output shunts, feedback, enable and a serial interface. A wake-qualified PG chain enables Ethernet converters and a local linear rail. | Local sensing provides no total input-current measurement. Verify bias sequencing. Do not copy the wake exception without a powered-off interface audit. |
| 11–27 | Slot, camera, USB hub, USB outputs, display and card power have local control. Audio bypass links, fan source straps, automation, RTC, debug sensing and level translation depend on population. | Treat port power, self-powered hosts, retention, optional pull-ups and cable returns separately. |
| 20, 29, 32, 34–36 | Inverted carrier enable requests discharge. The main 3.3 V bleed is BOM-listed. Several HV, MV, 1.8 V, 12 V and hub bleed options lack BOM entries. PD port discharge is separately controlled. | Checklist Power rows 31–35 do not establish fitted behavior or decay time. Verify each output under minimum load, maximal capacitance and input loss. |

## Evidence join

The private register contains 41 circuit groups and 226 device links. Each links Concept page and top-left PDF point coordinates, AML row/manufacturer/order-code alternatives, BOM values, layout location and ODB++ ownership. Pin-level comparison returned 5,253 exact net matches between Allegro and ODB++ for the extracted connected pin set. This checks common design data across export formats. It cannot validate schematic intent or unconnected positions.

Use the private component and pin tables for feedback and control networks. Same-sheet passive lists are search candidates, particularly on shared rails. Cross-check by net and drawing. BOM listing means design population only. Nearby NO STUFF text is a review cue. Unlisted parts remain unresolved unless the drawing, alternate path and BOM support an omission. Never infer a unique fitted manufacturer from multiple AML rows.

The controlled source manifest covers the DS/DG originals, all four DG attachments and retained supporting files. Workbooks remain private. PCN/errata screening and release-specific software profiles remain open under SRC-009 and SRC-024. The archived Jetson Linux r36.4.4 power-management page returned HTTP 403. No software profile supplies sizing evidence.

## Population and electrical cross-checks

For the 226 selected circuit links use the private population-review.csv in preference to component-level proximity flags. Review of the rendered symbols and K AML identified 25 distinct crossed-out or NO STUFF positions, including alternative input clamps, discharge devices, bias, inductor, bypass and fan options. Their visible part markings document alternatives only. Bare layout sites and assembly callouts alone give no population credit.

* Sheet 32 models the falling warning as 2.0 × (1 + 100/47) V. With opposing 5% divider tolerances and fixed detector threshold, the calculated range is **5.850…6.703 V**, nominal 6.255 V. Even the high corner is below the 7 V HV floor. This screen omits IC tolerances, divider loading and propagation delay. It cannot guarantee warning before loss of regulation. Measure minimum time to rail invalidity from a qualified earlier detector, including control response and discharge obligations.
* Sheet 34 shows a switched pair of parallel 10 Ω resistors. At 3.3 V and ideal closure the initial current is 0.66 A and each sees 1.089 W versus a 1/8 W steady rating. Verify pulse capability, actual C, repetition, FET drive and removal of the source. An ideal isolated exponential has time constant 5 Ω × C. A stuck switch or energized branch requires separate steady-fault protection. No conclusion about the actual pulse duration or failure is possible.

The reference-screens.json calculations use design values only. No input sense threshold or bleed circuit has been transferred to ORION.
