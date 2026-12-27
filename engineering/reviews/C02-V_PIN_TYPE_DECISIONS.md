# C02-V · Contact classification decisions

Use the [NVIDIA evidence key](C02-V_ELECTRICAL_QUALIFICATION.md#scope-and-evidence)
and [cross-tabulation](../../validation/C02V_pin_type_summary.csv) with the
controlled decision rows. Direction is relative to the module. The original
candidate remains immutable. The revised column is a recommendation for a
future review. Actual implementation remains denied.

| KiCad pin type | A06-C | Reviewed | Interpretation |
| --- | ---: | ---: | --- |
| power_in | 295 | 295 | 294 main terminals and returns plus optional D37 under review |
| input | 119 | 119 | Includes the held L55 historical candidate |
| output | 88 | 88 | Direction alone cannot define a driver |
| bidirectional | 149 | 149 | Eight USB2 preliminary positions, 141 still under review |
| open_collector | 1 | 1 | L56 sink analogue under review |
| unspecified | 47 | 7 | Five critical holds and two ID terminals |
| no_connect | 0 | 37 | Explicit commercial open positions only |
| passive | 0 | 3 | One component path and two internal continuity terminals |
| tri_state, open_emitter, power_out | 0 | 0 | No new verified enable, source-only stage or exported supply |
| **Total** | **699** | **699** | **40 changed candidates** |

## Change review

Each affected row in `pin_type_decisions` links to the prior candidate,
A06-V proposal, policy result, basis, ERC limitation and verification method.
Each PIN row was evaluated against its own connector position, description
and matrix annotation. This matters because J62 and L53 cannot be decided
from a generic reserved name.

| Prior unspecified group | Count | Reviewed type and reason | Required check |
| --- | ---: | --- | --- |
| Ordinary reserved | 30 | Visible `no_connect` under PIN D31, row J and matrix, DG p7 | Source inspection, ERC and no assigned net |
| Earlier aliases | 6 | Visible `no_connect`. PIN C400:E405 supersedes legacy MUX 1108–1113 roles | Reject restoration as a function, including aliases |
| Commercial L53 | 1 | Visible `no_connect`. PIN J406 and L54 matrix cell, DG pp7,16 distinguish JAO from JAOi | No net, supply, GPIO or variant mixing |
| J62 | 1 | Visible `passive` strap terminal. PIN J395 and matrix J63, DG pp7,112 | Dedicated fitted zero-ohm path to ground, no bypass |
| A3 and L63 | 2 | Separate visible `passive` terminals. PIN J178/J179 and DG pp17–18,26 document reciprocal continuity | Check both external nodes together for conflicts and unintended bypass |

All 40 proposals are accepted at the **restricted representation** level.
Zero proposals remain in CHANGE_REQUIRED. Changing a policy field does not
generate a library item, approve native release or remove isolation.
A passive pin cannot enforce an obligation. A no-connect type cannot prove
absence of a wire. See [measured ERC behavior](C02-V_CONNECTION_RESTRICTIONS.md#measured-erc-behavior).

## Disposition of the 178 unresolved classifications

All 178 remain REVIEW_REQUIRED. These are disjoint primary reasons from
the controlled architecture. Additional conditions and finding IDs may
overlap. The candidate type remains unchanged pending specific evidence.

| Reason | Count | Evidence needed before accepting the candidate |
| --- | ---: | --- |
| Mode-dependent pads | 153 | Exact MUX row, intended SFIO/GPIO role, configured buffer, supply, pulls, reset and powered-off behavior, BSP evidence |
| Straps | 8 | L10 recovery and seven UART strap positions. Verify strap loading, sampled state and post-reset direction, DG pp102,112–113 |
| Unused clocks | 8 | Four physical pairs carry unused options. Confirm actual mode and input versus output unused treatment, DG p117 |
| Control and reset | 4 | L54, L62, L58, L60 require sequencing, reset drive, pulls and back-drive review under DG pp16–25 |
| Display AUX | 2 | G53/G54, verify AUX versus DDC, direction and bias under DG pp65,95 |
| Identification | 2 | H40 MID1 internally grounded and K40 MID0 internally open. Verify sensing paths and idle treatment under DG pp17,116 |
| Backup | 1 | D37 remains optional and subject to the interval and source review below |

The 153 mode rows include GPIO 38, PCIe controls 19, Ethernet 18, I2S 16,
I2C 14, SPI 14, UART 9, SDMMC 6, CAN 4, power controls 4, thermal 3,
debug 2, display 2, PWM 2, reset 1 and auxiliary clock 1. These counts
organize review. Each row retains its own standard, evidence and predicates.
For example, DG p95 Table 13-2 differentiates I2C pulls. DG p99 describes
configured CMOS SPI behavior despite OD pad descriptions. K62 PWM has
multiple modes on p107. L56 needs a sink and pull check even though an
open-collector ERC type is available. A POR pull field alone cannot establish
an effective net voltage. A missing property remains unknown.

## Critical holds and release conditions

The [original detailed findings](A06-V_CRITICAL_FINDINGS.md) remain open.
In every case only visible, isolated planning representation is permitted.
These conditions are necessary for a future decision, never self-approval.

| Contact | Evidence and unresolved point | Prohibited use and condition for release |
| --- | --- | --- |
| E26 and E27 | PIN K240/K241 disagree on direction. DG pp45,47,49–50 supports C7 endpoint input. MUX 462/461 cannot settle the module boundary. | Retain adjacent E27 positive and E26 negative independent of direction. No driver, role, clock source or termination. Require an NVIDIA correction for both legs and FAB-specific root, endpoint, POR, off and unused states. |
| A61 | PIN J213:N213 describes bidirectional OD GPIO. DG pp17–18 describes a CMOS warning input. MUX 19 includes both GPIO and input choices. | No pull or drive assignment. Require POR-to-runtime buffer settings, bias, levels, off-state tolerance and verified use. Tolerance alone gives no drive permission. |
| J60 | PIN K209 and MUX 17 indicate output. DG p17 says bidirectional. Fig. 5-1 and SCH Power 30 support indication. | No active carrier drive. Require the module truth table for SC7 entry, exit, reset, turnaround and power loss. |
| L52 | Output direction agrees. PIN J214:N214 says OD, DG pp17–18 says CMOS output and documents a 10 kΩ pull to 1.8 V. DG pp20–26 separates thermal events from normal shutdown. | Preserve output direction separately from unresolved topology. No push-pull assumption, direct domain short or additional pull. Require sink/load limits, high-impedance behavior, timing and fault propagation evidence. |
| L55 | PIN J202 high-drive wording conflicts with DG 1.81 p16 Table 5-1 and pp19–25. The module can assert low and has a 10 kΩ pull to 5 V. | Forbid active high. Carrier assertion is low and release is high impedance only after stable HV/MV. Require specific sink, threshold and unpowered limits, timing and shared-fault validation. An input candidate cannot encode this contract. |

**D37 is an operating-limit review, separate from the six blocks.** SCH
Power 14 starts at 1.65 V and PIN L368 at 1.8 V. DS p2 records a change.
DS p49 Table 7-2 specifies 1.85 V minimum, 3.3 V typical, 5.5 V maximum,
input only. DG p16 agrees. For preliminary screening require
`1.85 ≤ Vmin_loaded ≤ Vmax_loaded ≤ 5.5 V` at the connector over loss and
tolerance. The 5.5 V endpoint has no margin to the p48 absolute limit.
No rechargeable cell or supercapacitor. Hold implementation for applicable
FAB evidence, leakage, transients, temperature and unused treatment.
