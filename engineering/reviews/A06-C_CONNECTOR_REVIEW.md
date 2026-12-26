# A06-C · Commercial Orin connector review

2026-12-26 UTC · work · e326d3a10603e88b2be653f21da6ae00e327fd1c

**VERIFIED for contact data normalization. Ready for independent A06-V review.**
All candidate types and physical assignments require review. A05 remains
BLOCKED, A05-R3 REVIEW_REQUIRED, A06-P and A07-P VERIFIED. Full A06 remains
NOT_STARTED. No native design change, release, order or manufacturing approval.

[Regeneration](../../hardware/pinmux/connector/README.md) · [File-loading viewer](../../documentation/architecture/ORION_Connector.html) · [Validation results](../../validation/A06C_connector_validation.json)

## Source reconciliation

The uploaded guide and workbook matched the prior hashes. Extracted PIN
from DG and compared the authorized external copy by hash. Used both PIN
1.5 views and only Jetson_AGX_Orin for MUX 2.2 contact data. Checked the
revision in Customer-Readme. DS 1.81 limits use the verified A06-P extraction.
No migration or processor-package mapping supplied missing assignments.

| Check | Result |
| --- | --- |
| PIN descriptions C2:C700 vs populated matrix B2:L66 | 699 unique each, no missing, extra or duplicate contacts |
| Matrix annotations | 695 literal matches. A3 and L63 add loop labels, J62 adds grounding, L53 separates variants. All four reconciled. |
| MUX A vs PIN C | 389 positions, 383 literal labels and six legacy aliases. 310 positions absent as expected. |
| Regression set | H6 RGMII_RD2, L6 GPIO02, L48 UART4_RX, L49 UART4_CTS and H48 reserved. MUX BK115 is package H48 on module F51. |
| Functional inventory | 229 configurable, 135 fixed-function, two uncertain, 50 supplies, 245 grounds, 38 reserved. Zero unclassified. |
| Alternatives | 624 nonreserved MUX reference slots. Repeated options remain separate source slots. No selections. |

The [category and power summary](../../validation/A06C_contact_summary.csv)
counts every position once per dimension. The two uncertain clock contacts
have no populated MUX choices and belong to a pair marked unused in DG
Table 7-14. Neither that pair nor any other clock is allocated. L48 and
L49 are UART inputs in DG Table 15-1, while PIN records bidirectional pad
capability. Apply the mode-specific rule at review.

## Power and electrical evidence

DG Table 5-1 notes 1–2 on printed p18 independently match all 39 HV and
10 MV positions. Both carrier supplies are required under DS §3.1. At
the connector the recommended windows are 7–20 V and 4.75–5.25 V.
D37 is the sole optional backup input. No module-generated supply output
was identified. CARRIER_POWER_ON is a control output. None of the 245
literal GND contacts includes presence loops, MID1 or J62. The latter
requires a ground path through zero ohms per PIN J395 and DG §19 p112.
Commercial L53 remains reserved. Only Industrial has the SV role.
PIN legend D31 holds reserved contacts open unless explicitly overridden.
DG pp116–117 distinguish unused MPIOs, receiver and clock alternatives
and unused transmit pairs. Obtain mating drawings and contact ratings
before electrical implementation. No current division is assumed.

[Open findings](../../validation/A06C_discrepancies.csv) total **12**.

| Contacts | Disposition for review |
| --- | --- |
| L41, L42, L44, L45, L47, L59 | PIN E and MUX B aliases only. Preserve RSVD per PIN D and DG p7. C020 remains open. |
| E26 | PIN K differs from E27, MUX direction and DG Table 7-14 p45. Keep the physical pair, hold direction and both candidates. |
| J60 | PIN output versus DG Table 5-1 p17 bidirectional. Hold direction. |
| A61 | PIN bidirectional open-drain versus DG p17 CMOS input. Hold direction and drive type. |
| L52 | PIN open-drain versus DG p17 CMOS output. Hold drive type. |
| D37 | PIN lower endpoint 1.8 V versus DS Table 7-2 and DG p16 at 1.85 V. Retain C016 and keep contact limits unset. |
| L55 | C021 remains open. DG p16 requires open-drain release after both rails stabilize. Review timing before use. |

Separately, 55 template AS literals fall outside the same row's E:J choices
(48 CSI and seven USB 2.0). These are excluded template examples. They
grant no swaps or inversions. MUX has 59 broken defined names. Review the
workbook, BSP and assembly before configuration.

## Pairing, verification and coverage

[93 physical pair candidates](../../validation/A06C_pair_validation.csv)
cover 186 distinct contacts. UPHY contributes 48 pairs, reference clocks
12, CSI D-PHY 24, USB 2.0 four, display TX four and DP2 AUX one.
The UPHY options include 22 PCIe TX and 22 RX, three SuperSpeed TX and
three RX, and one MGBE TX and one RX. Four pairs have overlapping
protocol options. Validate each block using DG pp36–37. DP0/1 AUX labels
on I2C contacts confer no additional pairs. No reversal, inversion or
simultaneous configuration has been approved. 92 pairs match source-side
direction and one has a hold. No electrical pairing has been tested.

All 699 contacts have KiCad candidates. Counts are 295 power_in, 149
bidirectional, 119 input, 88 output, one open_collector and 47 unspecified.
No automatic passive or no_connect assignments. Missing fields include
290 directions, 478 nominal voltages, 650 minimum and 650 maximum voltages.
These counts include inapplicable fields such as ground direction.
No qualified default function or power-off state is asserted. Source
selection and reset fields remain separate.

[Requirement coverage](../../validation/A06C_requirement_coverage.csv)
includes 3,419 links to 134 existing commercial IDs. All 699 positions
have connector inventory and orientation checks. 413 have additional
signal or conditional links. The remaining 286 have inventory coverage
only, including grounds. These links do not close engineering gaps.

## Software checks and handoff

- Isolated KiCad CLI, pcbnew and libraries matched 10.0.9. Replayed the
  existing A05-R2, A06-P and A07-P checks. No native files changed.
- SQLite integrity passed and foreign key checks returned zero errors.
  Verified regeneration from both uploaded and archived sources. All 89
  tests passed with controlled inputs, including 27 new tests.
- Tested both HTML modes in headless Chromium with offline, in-memory
  page delivery. Verified digest rejection, 699 buttons, 65 rows and 11
  columns, contact and signal search, group and status filtering, pair
  highlighting, evidence, CSV counts, pan, zoom and mobile width.
- The [retention policy](../../documentation/nvidia/A05R2_EMBEDDED_FILES.md#retention)
  keeps detailed data and the populated viewer outside Git. Only code,
  schema, the unpopulated viewer, derived reports and tracking are published.

A06-V should independently compare the two PIN views, the unusual labels,
all 12 holds, pairing metadata, unknown fields and candidate types against
original sources. Obtain the controlled mating drawing, ordering crosswalk,
FAB/PCN applicability and BSP evidence before design acceptance. No ERC,
DRC, simulation or physical testing was performed for this database task.
