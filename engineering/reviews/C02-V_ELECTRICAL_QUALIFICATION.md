# C02-V · Electrical qualification

**REV-A · Jetson AGX Orin 64GB commercial production module · Verified review only**

The policy records one disposition per contact and denies electrical use of
all 699. It accepts 40 changes to proposed pin types for restricted representation.
Six critical classifications remain blocked. Neither a production component
nor a restricted native preview is released.

[Type decisions](C02-V_PIN_TYPE_DECISIONS.md) · [Connection rules](C02-V_CONNECTION_RESTRICTIONS.md) ·
[Readiness](C02-V_NATIVE_SYMBOL_READINESS.md) · [Reproduce](../../hardware/pinmux/electrical_policy/README.md)

## Scope and evidence

Started on work at `f8fc2ed3c808ab10c1b69c62b1ecfe1249e05839`. Checked
the existing A06-P and A06-C databases read-only, A06-V pinned records and
C02-A JSON, CSV and SQLite agreement. The targeted review used the
[NVIDIA catalog](../../documentation/nvidia/A05_SOURCE_CATALOG.csv) and
[hashes](../../validation/C02V_electrical_summary.json). No full A06-V
reaudit was needed. All page citations here and in the companion records
refer to printed pages. These keys identify the manufacturer documents.

| Key | NVIDIA document | Revision | Qualification evidence |
| --- | --- | --- | --- |
| DG | Jetson AGX Orin Series Modules Design Guide, DG-10653-001 | 1.81 | pp5–7 matrix, pp16–26 power and controls, pp45–50 clocks, pp55–57 management, pp99–100 SPI, pp112–117 straps and unused contacts |
| DS | NVIDIA Jetson AGX Orin Series Modules Data Sheet, DS-10662-001 | 1.81 | pp2, 15–18, 36, 48–50 including Tables 7-1 and 7-2 |
| PIN | Jetson AGX Orin Series Pin Descriptions, embedded in DG | 1.5 | Legend D31/C33, individual spreadsheet C:N records and matrix cells |
| SCH | Jetson AGX Orin Series Schematic Checklist, embedded in DG | 1.5 | Power rows 14, 23, 30 and USB_PEX_MGBE row 65 |
| MUX | Orin Jetson Series Pinmux Config Template | 2.2 | Jetson_AGX_Orin contact rows, E:J options, AS and reset fields |

The [generator](../../scripts/generation/build_electrical_policy.py) checks
original hashes, rereads PIN identities, compares individual exceptions to
the matrix and joins the existing independently reviewed fields. Each local
record retains its source coordinates and linked findings. A06-V remains the
historical authority. The [validator](../../scripts/verification/validate_electrical_policy.py)
independently checks type transitions, evidence, dispositions, domain,
visibility, quarantine and path obligations before comparing regenerated
tables. Verification of the overlay does not resolve a vendor disagreement.

## Preservation and accounting

- The architecture SHA-256 remains
  `5e5b964dcd4438a4fcd96d5a43767b01579a6c7cfa35370542d4fba761462b0a`.
  All 699 positions are unique in 30 functional units on 20 existing sheets.
  All 93 pairs retain their original owners, lane identities and adjacent
  polarities. Five banks retain 49 grounds each. The separate J62 obligation
  never contributes to the count of 245 direct returns.
- The historical sets contain 475 preliminary candidates, 40 changes,
  178 reviews and six blocks. The latter three sets contain 224 contacts.
  The 55 quarantined template positions lie entirely in the preliminary
  set. The intersection with the 224 is empty. Their union gives **279
  isolated positions**. The other 420 still lack connection permission.
- Kept all [22 original findings](../../validation/A06V_findings.csv).
  Findings can apply to several positions and overlap. No count of issue
  rows is used as a count of physical contacts.

## Association changes

A06V-012 is a project mapping defect. DG pp55–57 describes H51/GPIO26 as
MDC and K49/GPIO25 as MDIO in management mode. DS p36 and DG p55 describe
serial data rates separately. The prior `requirement_links` conditional
matched the MGBE group prefix and assigned both management positions a
direct `REQ-ETH-0202` association. The [corrected rule](../../scripts/generation/connector_rules.py)
keeps that requirement only in the physical UPHY alternative branch.
No RGMII rule was substituted. Both positions retain Ethernet context and
their applicable inventory and conditional GPIO links. Management timing
still needs qualification.

| Trace measure | A06-V snapshot | Rebuilt |
| --- | ---: | ---: |
| Inventory | 1,398 | 1,398 |
| Direct signal | 754 | 752 |
| Conditional | 1,267 | 1,267 |
| Total | 3,419 | 3,417 |
| Ethernet category links | 146 | 144 |
| Direct management rate links | 2 | 0 |
| Conditional rate links | 4 | 4 |
| Distinct requirements | 134 | 134 |
| Contacts with targeted links | 413 | 413 |

The rebuild compared every edge against the pinned historical graph. Only
the two named edges disappeared. The updated [coverage](../../validation/A06C_requirement_coverage.csv)
and public connector viewer digest reflect the corrected graph. Requirement
definitions and historical verdicts were preserved. The policy carries
forward conditional parent predicates and A06-V review filters, including
the four generic L55 DC exclusions.

A06V-021 concerns the source drawing. On DG p99 Table 14-1, SPI1/2/3 MISO
uses A56/D62/D56 and MOSI uses D55/F60/G56. PIN G and MUX direction
evidence support the table. At the same vertical positions on DG p100
Fig. 14-1 the SoC MOSI labels align with MISO module rows and vice versa
in all three groups. Preserve the tabular mapping and require clarification
before wiring. No signal swap, data-direction choice or vendor edit was made.

## Evidence of execution

All 128 baseline tests passed, then 146 repository tests passed with
controlled inputs enabled. The [91 actual ERC cases](../../validation/C02V_erc_experiments.json)
and [728 policy cases](../../validation/C02V_policy_tests.json) are separate
experiments, not additional unittest counts. The latter include 299 valid
synthetic results, 427 expected rejections and two evidence gaps. The
validator also rejected duplicate classifications, missing citations,
type promotion, direction/topology substitution, quarantine loss, incorrect
domain and unauthorized approval in temporary records.

The original project still passes the A07-P structural validator. Its
native files are unchanged. There is no production netlist for this module.
No production ERC, electrical integration, simulation, physical measurements,
footprint creation, procurement or manufacturing release took place.
