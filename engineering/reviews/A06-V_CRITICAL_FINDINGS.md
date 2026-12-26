# A06-V · Critical findings and source reconciliation

Commercial Jetson AGX Orin 64GB · REV-A · Independent review, no wiring authorization

Use the [register](../../validation/A06V_findings.csv) for severity, action, evidence and downstream scope.
P0 denotes potential damage if mishandled. It does not assert an observed failure.
Page numbers below are printed. DG and DS denote NVIDIA DG-10653-001 and DS-10662-001
v1.81. PIN 1.5 and SCH 1.5 are embedded in DG. MUX is the supplied 2.2 workbook.
[Catalog](../../documentation/nvidia/A05_SOURCE_CATALOG.csv) identifiers also index the local raw data.

## A06V-001 · E26 and E27

**Hold both members.** There is strong support for a C7 endpoint clock input, but
no evidence authorizing an output on E26 in this use. Evidence from the same release
disagrees at the module boundary.

| Evidence | Observation and weight |
| --- | --- |
| DG p5 Table 2-2, PIN matrix F27/F28 | E26 is UPHY_REFCLK1_N and E27 is UPHY_REFCLK1_P. The grid confirms identity and polarity only. |
| PIN C240:N241, legend C33 | J describes block 2 clock 1, minus then plus. L is differential PCIe. K240 says Output and K241 Input. K is module direction. G is the SoC name. |
| MUX A/B/G/L/BK rows 462 and 461 | N and P map to SoC L20 and K20 respectively. Both SFIO slots are inputs. AS marks both unused in the template. This supports but cannot settle module direction. |
| DG p45 Table 7-14 | The shared description and Input cell cover the N/P rows for C7 endpoint operation. The footnote explicitly distinguishes module direction from SoC programming. |
| DG p47 Figs 7-3/4, pp49–50 Tables 7-16/17, SCH USB_PEX_MGBE row 65 | C7 root uses PEX_CLK0 out and leaves this input unused. C7 endpoint takes a differential 100 MHz source from the carrier side or connector. The endpoint row describes source-side series and endpoint-side shunt termination and conditional AC coupling. It does not authorize a reverse drive. |
| DG p50 Fig 7-5 and note | Both endpoints in the example use controller 5. Its SRNS discussion and REFCLK0 wiring cannot override the explicit C7 table. |

The XML and displayed column positions rule out a parser shift. Neither a perspective
flip nor a common bidirectional alternate explains the one-leg mismatch. The older
embedded list could contain a transcription or revision error. No supplied correction
identifies K240 as such. Obtain an NVIDIA erratum or signed pin table for the exact
commercial assembly/FAB, specifying both polarities, buffer state in root, endpoint,
reset and off modes, unused treatment, clock source and termination. Until then
neither the single Input value nor DG p117's generic input rule enables a connection.

## A06V-002 · A61 SYSTEM_OC_N

PIN J213:N213 describes warning/GPIO, Bidir, open-drain 1.8 V, DD and reset
pull-down. DG pp17–18 Table 5-1 and Fig 5-1 show an optional warning **into**
the module, CMOS 1.8 V. Note 3 specifies 3.3 V tolerance and back-drive capability
to 1.8 V. Neither is the normal supply voltage. MUX row 19 has a bidirectional
GPIO slot, an input SOC_THERM_OC2 slot and AE pull-down. The customer choice
and tolerance control are template values. There is no X strap entry.

A receiving function and a GPIO with sink capability can coexist. These descriptions
do not establish when the buffer changes mode, its boot-time bias, a required
external resistor or permission to drive high. DG p116 permits an unused pin
to be open. Do not treat that as bias guidance when used. Keep the alert input
as a functional hypothesis only. Require POR-to-runtime configuration, valid
levels, source topology and power-off limits before interfacing.

## A06V-003 · D37 PMIC_BBATT

| Source | Meaning |
| --- | --- |
| SCH Power row 14 and PIN J/L368 | The checklist starts at 1.65 V and the pin description at 1.8 V. Both are presented as ranges to 5.5 V. Neither lower number is labeled a typical value or logic threshold. |
| DS p2 history v1.1, pp15–17, DG p16 Table 5-1 | DS explicitly records a range change. Both current narratives specify a 1.85–5.5 V RTC backup input. The differing attachment values persist within the distribution. |
| DS pp48–49 Tables 7-1/2 | Stress voltage −0.3 to 5.5 V and the distinct −0.3 to 50 µA current entry are absolute ratings. The operating table gives minimum 1.85 V, typical 3.3 V and maximum 5.5 V, input only. |

For preliminary screening only, require the entire loaded connector voltage interval
including losses and tolerances to lie within 1.85–5.5 V. This follows the explicitly
qualified recommended operating table. There is no upper stress margin at its upper
endpoint. No threshold, reference voltage, measured current, contact rating or
guaranteed source lifetime follows. Confirm target FAB, leakage, temperature,
transients and unused treatment before approval. Backup is optional. DG excludes
rechargeable cells and supercapacitors. Do not turn the legacy name into a lane.

## A06V-004 · J60 MODULE_SLEEP_N

PIN J209:N209 gives a CMOS 1.8 V output, ST pad, reset 1 and former standby
acknowledge name. MUX row 17 gives SOC_PWR_REQ, output, AE 1 and no GPIO slot.
SCH Power 30, DG p18 Fig 5-1 and the p72 HDMI example support a module
indication to a carrier load. L11 is a separate request. DG p17 explicitly says
Bidir at the same module boundary. No documented open-drain mode, variant,
startup inversion, firmware turnaround or carrier-drive interval reconciles this.
An output is defensible for a monitor-only planning diagram. Keep native typing
blocked pending NVIDIA's SC7 entry, exit, POR and power-off direction table.

## A06V-005 · L52 MODULE_SHDN_N

PIN J214:N214 says output, open-drain 1.8 V, DD, reset pull-down and 10 kΩ
on-module pull-up to 1.8 V. DG pp17–18 describes CMOS output with that pull
and note 3 tolerance. CMOS does not establish push-pull drive. MUX row 99 shows
GPIO capability and a template input with internal pull-up. Neither the SoC
template nor the supervisor's OD/HiZ **input** on p25 defines the module driver.
Fig 5-7 p26 shows conditioning before the supervisor. Do not infer another pull.

PIN includes software shutdown. DG p v records corrections in 1.8, and §§5.1.2–4
separate normal shutdown from the thermal event indication. Use the current
event description for review. The shared event behavior does not instruct a
direct short between domains. Obtain the output stage, release, sink/load limits,
unpowered behavior and fault propagation timing. Direction out is supported,
topology is unresolved.

## A06V-006, 013 and 017 · L55 VDDIN_PWR_BAD_N

PIN J202's drive-high wording and DS p18's high power-good description are unsafe
as driver specifications. PIN K/L202 and MUX 1103 indicate an input role.
DG p v records an explicit 1.81 revision to Table 5-1 and Fig 5-2. DG p16
allows module assertion too. **Assert low. Release by ceasing to sink.**
High impedance on the carrier lets the module's 10 kΩ pull-up to MV raise the
line only if no other sink holds it. No additional pull or active high is authorized.

| Phase | Documented interpretation | DG evidence |
| --- | --- | --- |
| Initial | Start MODULE_POWER_ON low. L55 remains active through invalid MV. | pp19–20 §5.1.1 and Fig 5-2 note 2 |
| Rail ramp | Wait at least 1 ms from stable MV to start HV. The SV timing belongs to Industrial. | pp20, 27–28 |
| Release | Both HV and MV must be stable at required levels. The MV-only statement is insufficient on its own. L55 rises via the module pull to MV. | pp16, 19–20 note 3, 25 |
| Enable | L55 must be inactive. Fig 5-2 shows at least 50 ms from the HV plateau to MODULE_POWER_ON. No separate 50 ms L55 timer is specified. | pp19–20 |
| Downstream | Fig 5-2 shows ≤5 ms from module power to CARRIER_POWER_ON and 17–50 ms from there to SYS_RESET_N release. Hold L58 low if peripheral power is late. | p20 and note 1 |
| Software or button shutdown | L55 and L52 do not initiate this sequence. L55 falls with MV. Observe the separate enable and reset sequence. | pp20–22 Figs 5-3/4 |
| Fault | A monitor can assert L55 low. The module can also assert. Event handling takes MODULE_POWER_ON low before CARRIER_POWER_ON falls. Remove back-drive by that fall. | pp16, 22–23 Fig 5-5, p25 |
| Fault timing | The reset annotation reads “≤0 to 25us”. Do not derive a minimum. Fig 5-5 shows ≤760 µs to carrier enable falling, ≤1.4 ms carrier rail discharge and ≥10 ms to main rail fall. | p23 Fig 5-5 |
| Restart | MV must fall below 100 mV before restart. Retained main power can permit automatic recovery when the fault clears. | pp21–23 notes |

Supervisor examples on pp25–30 have separate triggers and timing. The p19
developer-kit caveat explicitly favors current guide requirements. No L55-specific
threshold, allowed rise time or sink rating was established. DS pp49–50 Table 7-5
gives generic VIH minimum 0.75 × VDD and maximum 3.63 V. Substituting 5 V would
give 3.75 V minimum above that maximum. This diagnostic rejects the substitution.
It does not set a pin threshold. Exclude all four generic links from qualification.

## A06V-007 to 011 and 022 · Commercial exclusions

PIN D is current and E historical. DG p7 Table 2-3 confirms RSVD in column L
at every row below. PIN legend D31 governs unless specifically overridden.
MUX A/B identifies the historical mapping. G and AS do not restore a function.

| JAO contact | PIN current / previous cells | Previous designation | Matrix cell | MUX row | DG p7 row | Treatment |
| --- | --- | --- | --- | --- | --- | --- |
| L41 | D400/E400 | VM_EN1_N | L42 | 1109 | 41 | RSVD, open |
| L42 | D401/E401 | VM_EN0_N | L43 | 1108 | 42 | RSVD, open |
| L44 | D402/E402 | VM_I2C_SCK | L45 | 1110 | 44 | RSVD, open |
| L45 | D403/E403 | VM_I2C_DAT | L46 | 1111 | 45 | RSVD, open |
| L47 | D404/E404 | VM_INT_N | L48 | 1112 | 47 | RSVD, open |
| L59 | D405/E405 | SAFETY_PROCESSOR_GPIO | L60 | 1113 | 59 | RSVD, open |

The first two even change VM to VN in G/AS. History is demonstrated, physical
removal or a supported alternate is not. Changing any exclusion needs a current
NVIDIA definition. L53 is separately reserved for JAO. J62 alone overrides the
open rule with the mandatory zero-ohm ground path.

All 389 module rows are in the AS list validation. The direct formula
`$E10:$J10` anchors columns and leaves rows relative. The minimum row is 10
although the serialized first area starts at 84. Treat same-row E:J as the
structural choices, including E unused. Do not claim identical dropdown execution
across spreadsheet clients. No formula or named range supplies these selected cells.
All 55 nonmembers are commercial contacts and unique literal matches elsewhere.

- AS309–356 span 48 CSI positions. Each six-row group exchanges D0 and clock
  labels with polarity changes, then exchanges D1 polarity.
- AS370–376 span seven USB2 positions. USB0_N repeats USB0_P and ports 1–3
  exchange P/N. AS369 itself agrees. Across both groups, matching source offsets
  −3, −1, +1, +3 occur 8, 20, 19, 8 times.
- Of 197 names, 49 global and 10 local to sheet index 2 contain broken references.
  Historical names include Galen and P2888_CVM_A00. None is referenced by
  the direct AS rule. The pattern suggests template displacement. It does not
  identify a pinout error or establish intended assignments. No VBA or cached
  results were used. Retain quarantine even where the function table says
  TEMPLATE_ONLY. A consumer must also inspect the discrepancy table.

## Other role and source findings

- **012, 016** — DG pp55–57 distinguishes H51 MDC and K49 MDIO from the
  serial path. The rate links are overly broad. See the [link review](A06-V_INDEPENDENT_REVIEW.md).
- **014, 021** — DG p99 Table 14-1 notes 1–3 gives configured SPI CMOS and
  initiator/target directions. PIN L describes open-drain-capable pads. Fig 14-1
  on p100 aligns the wrong SoC data labels with A56/D55, D62/F60 and D56/G56.
  PIN G, Table 14-1 and MUX data-in/out support the tabular mapping. Hold the
  alternate interpretation for clarification. Likewise review HPD K50 (p65),
  debug H62/K60 (p102) and Fan PWM K62 (p107 explicitly permits two modes).
- **015** — A8, L11 and L52 have POR pull-down entries alongside module
  pull-ups. Separate programmable pull, fixed resistance and effective net level.
  DG p95 Table 13-2 distinguishes populated I²C pulls from DP2/I²C6 with none.
- **018–020** — Exclusion checks, internal links, mating evidence and exact module
  applicability remain prerequisites as detailed in [symbol readiness](A06-V_SYMBOL_READINESS.md).
