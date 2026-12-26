# A06-V · Independent module connector review

**Verified for inventory and preliminary organization. Electrical release fails.**

ORION-X64 REV-A · commercial NVIDIA Jetson AGX Orin 64GB · KiCad 10.0.9 · work
at `df22b38e348ff58d966dc750900eae58bc82ffb4`. Independent EXTRA HIGH review.
The subject is the published module boundary. No sample, selected ordering code
or physical assembly was tested.

[Critical evidence](A06-V_CRITICAL_FINDINGS.md) · [Ten gates and symbol guidance](A06-V_SYMBOL_READINESS.md) ·
[22 findings](../../validation/A06V_findings.csv) · [Machine summary](../../validation/A06V_review_summary.json)

## Answers to the twelve objectives

| Objective | Independent conclusion |
| --- | --- |
| 1 · Population | 699 unique occupied locations and 16 voids. No omission, duplication or extra location. |
| 2 · Names | Zero wrong commercial mappings. Four matrix annotations and six historical labels reconciled. |
| 3 · Coordinates | Module IDs are distinct from package coordinates. MUX A and BK are separate keys. |
| 4 · Electrical properties | Literal evidence agrees. Module, configured function and reset state require separate treatment. Direction and topology holds remain. |
| 5 · Variants | Commercial exclusions preserved. No Industrial SV supply leaks into the commercial inventory. |
| 6 · Pairs | 93 unique physical pairs, zero membership or polarity errors. One direction hold. |
| 7 · Power | All main, backup and ordinary return memberships agree. J62 is a separate obligation. |
| 8 · Types | 475 acceptable for preliminary use, 40 changes, 178 reviews and 6 blocks. Current set fails release. |
| 9 · Reserved | No active selection. Keep 37 open and enforce the J62 exception. Downstream enforcement remains necessary. |
| 10 · Contradictions | The register separates source conflicts, scope errors, clarification, exclusions and evidence gaps. |
| 11 · Preliminary design | Planning and grouping may proceed with explicit holds under a separate assignment. |
| 12 · Implementation | No native generation, connections, footprint or manufacturing release. |

## Independent method and evidence

The initial tree was clean. Reviewed repository instructions, project state,
A05-R2/R3 source and identity reviews, A06-P requirements and A06-C schema,
importer, rule set, validators, tests, summaries and discrepancy register.
No reviewed source, rule, expected result or database was edited. A06-P and
A06-C remain verified within their original scopes. A05 and ordering applicability
remain open.

The [independent reader](../../scripts/verification/independent_connector_review.py)
uses catalog hashes for DG and DS 1.81, MUX 2.2, embedded PIN 1.5 and the
supplementary SCH 1.5. The two earlier TB and AN PDFs support citation checks
only. No Thor electrical data enters the model. The reader imports no project
extraction or classification code. It checks direct archive/XML literals
against openpyxl for all three working sheets, stores coordinates and formulas
separately, reads PDF positions by word centers under printed headers and uses
Poppler for rail, role and lane checks. It completes and writes the independent
model before opening the existing A06-C snapshot read-only.

[Coverage](../../validation/A06V_contact_coverage.csv) spans 699 × 29 = 20,271
comparisons. All 20,174 literal PIN/MUX cells and 1,534 function records reconcile.
The 3,152 source entries were checked by contact, role and document, including
sheet/coordinate/row for spreadsheet links and starting page for PDF locators.
Critical sections and diagrams were also inspected manually. This checks locator
integrity and selected engineering claims, not every sentence of every source.

Exact means literal equality or identical stored state. Semantic means normalized
agreement. Documented exceptions include a necessary policy override. Source
conflict records incompatible evidence. Insufficient evidence includes a missing
value for a relevant property. Not applicable includes absent slots, inapplicable
hardware roles and unavailable ancillary records such as package-ball entries.
Neither is a zero voltage or permission to connect. No unexpected implementation
mismatch occurred in the 29 fields. The link error below is outside those fields.
Candidate field evidence grades and the four [type decisions](../../validation/A06V_pin_type_review.csv)
are independent. Two blocked drive questions lack evidence even without a proven contradiction.

## Logical matrix and perspective

PIN C2:C700 is the official key. B is a padded sort aid. The matrix uses
A–H, J, K, L across B1:L1 and 1–65 down A2:A66. The baseline's connector_row
holds the letter and connector_column the number. These field names do not
describe spreadsheet axes. A/B/K/L at 1, 2, 64 and 65 are blank. DG pp5–7
independently confirms the population. There are 695 literal agreements.
A3 and L63 have loop annotations, J62 has a grounding instruction, and L53
splits by variant. Repeated raw names are GND, HV, MV and RSVD. The raw 37
RSVD become 38 commercial reserved positions including L53.

MUX covers 389 positions, with 383 exact and six historical labels. Absence
is not a reason to synthesize an entry. F51 has package ball H48 while module
H48 is separately reserved. All 163 populated GPIO identifiers are unique.
L48/L49 are UART4 RX/CTS, independent of older aliases and general pad direction.
No design selections or carrier nets were found.

- **Schematic numbering** is established for the logical module.
- **Mating orientation** is unresolved. DG pp8–9 Fig 3-2 shows corresponding
  A3/A63 and L3/L63 corners and warns of the mirrored carrier view relative
  to Molex. Preserve contact numbers. No unverified mirror is applied.
- **PCB coordinates** are not established. Obtain the supported component list,
  controlled mating and mounting drawings, stack and view definitions, and
  compare the keyed corners against the NVIDIA carrier reference layout.

## Power, grounding and controls

[Independent roster](../../validation/A06V_power_review.csv) uses DG pp16–18
Table 5-1 notes 1/2, the printed matrix, PIN K/L and DS p49 Table 7-2.
All 39 HV and 10 MV contacts are inputs in both families. Recommended connector
minimum / typical / maximum values are 7 / 12 / 20 V and 4.75 / 5 / 5.25 V
respectively. D37 adds one optional backup input. There are 245 literal GND
returns. The arithmetic supports 295 power_in candidates, with D37 on review.
No supply direction inversion or module power output was found. Preserve every
return. No current rating or current sharing per contact has been inferred.

J62 (PIN J395, matrix J63, DG pp7,112) is MOD_TEMP_SHDN_EN_N, also labeled
GND_009. Ground **through zero ohms** on both variants. Keep this path auditable.
L53 (PIN J406, DG p16) must remain open commercially. Only Industrial uses the
3.3 V SV input and its earlier startup sequence. A3/L63 are linked presence
contacts. H40 is internally grounded and K40 internally open for identification.
DG p116 allows unused MID positions to be open. None is an extra main return.

| Control group | Review boundary |
| --- | --- |
| L54, L55, L62 | Initial low then enable at L54, a 5 V CMOS input. L55 is the shared fault concern. L62 is a permission output with 10 kΩ pull to 3.3 V. See the [timing review](A06-V_CRITICAL_FINDINGS.md). |
| L60, L58 | Bidirectional open-drain system reset with 10 kΩ to 1.8 V, distinct from the 1.8 V peripheral reset input with 100 kΩ pull-up. Observe late-rail reset and back-drive rules. |
| L61, L11, J60 | Level-shifted 3.3 V button interface, separate 1.8 V sleep request and disputed acknowledge. No inferred bidirectional handshake. |
| A61, F61, L52, L56, B54 | Check alert inputs versus GPIO, thermal shutdown, sensor sink and watchdog role. DG pp17–18 direction is module-relative. Review pulls, reset and off behavior before use. |
| L10 and seven buffered UART straps | Observe DG pp102,112–113. Recovery is intentional. Protect NVIDIA strap states and preserve output-only restrictions where buffered. |
| F54/G55 | GPIO22/23 USB power-control capability is mode-dependent. These are not exported 5 V rails. |

DG pp116–117 permits specified unused MPIOs to remain open subject to stronger
strap or pin rules. Dedicated TX, USB2, CSI, display TX and unused PEX clocks
have open guidance. Unused UPHY RX and reference **inputs** allow open or a
10 kΩ ground option. Do not extend that input rule to REFCLK3, or decide E26/E27
termination from a suffix. Missing unused guidance remains unresolved.
Disconnect main supplies before insertion/removal. No hot-plug assumption.

## Differential evidence

[Pair checks](../../validation/A06V_differential_review.csv) compare polarity,
pins, controller, physical lane, role options and both member classes against
PIN D/J/K/L, DG tables and the MUX function slots. All 186 endpoints are unique.
92 pairs have compatible direction evidence. The held pair has matching
unspecified candidates but incompatible source directions.

- DG p37 Tables 7-4–6 establish 24 resources, each with RX into the module and
  TX out. The 48 pairs cover UPHY0 with USB3 and C0/C1/C4 options, UPHY1 C5,
  and UPHY2 C7 or MGBE. C0 competes with USB3 P0. UPHY2 lane 4's MGBE option
  excludes the C7 configuration. Per-pair alternatives do not establish block
  concurrency. No role, polarity reversal or lane reassignment was selected.
- DG pp45–50 distinguish twelve clocks. C5 and C7 endpoint inputs are distinct
  from their root outputs. PEX_CLK0 and PEX_C0 controls refer to controller 7.
  PEX_C7 controls refer to controller 1. REFCLK2 serves MGBE. PEX_CLK2/3
  and REFCLK3/4 are marked unused. REFCLK3 is an output despite its prefix.
- DG pp78–81 gives 24 CSI D-PHY input pairs. C-PHY trios reuse contacts.
  DG p65 gives four DP2 TX pairs with HDMI data 2/1/0 and clock alternatives.
  G53/G54 form one bidirectional AUX pair only in that mode. DDC/I²C6 is
  exclusive. DP0/1 AUX names are I²C here (p95). DG p38 gives four USB2
  bidirectional pairs. No template selection changes membership.

## Requirement links

The separate review joins the A06-P parent database, normalized CSVs and source
catalog. 3,419 distinct edges reference 134 commercial requirements and 180
evidence rows. No missing parent, missing source, duplicate edge or Industrial
parent was found. 1,398 inventory links cover orientation and population.
Only 413 contacts have targeted links. 286 have inventory checks alone.
The other 2,021 links comprise 754 SIGNAL and 1,267 CONDITIONAL.

| Independent disposition | Edges | Interpretation |
| --- | ---: | --- |
| Role relevant | 582 | Context or direct rule. Preserve parent status and operating conditions. |
| Conditional only | 567 | Includes protocol, USB loading, display and initiator/target timing. |
| Retain parent condition | 170 | SIGNAL on a conditional parent. For example L10 low applies to entering recovery. |
| Pad mode filter | 630 | Check actual pad, VDD, tolerance and selected drive before using generic DC limits. |
| Direction filter | 66 | Generic thresholds on the opposite side of a documented role. Re-evaluate only for a supported alternate. |
| Exclude generic DC | 4 | L55 requires dedicated limits. |
| Management rather than serial data | 2 | REQ-ETH-0202 should lose direct H51 and K49 rate links. Keep conditional serial-lane context. |

A06-C stores relevance, not enforcement. The two management links are a
confirmed over-association. A SIGNAL scope alone does not prove unconditional
application. Repeated numeric limits across operating modes and separate
absolute versus operating checks are not duplicate requirements. Verify
individual rail discharge, off-state and unused restrictions separately.
J62, L53, RTC, release, initial enable and isolation sentinel links are present.
Missing cross-signal checks include event response at L52/L55, protection of
each exposed I/O by L62 fall, restart inhibition and conditional supervisor
replication/firmware (REQ-MOD-0204/0205). A generic inventory edge cannot close those gaps.

## Reproduction and validation

Follow [preflight](../../VALIDATION.md) and [A06-C rebuild](../../hardware/pinmux/connector/README.md)
if necessary. The existing local snapshots were available here. Supply DG.pdf,
DS.pdf, MUX.xlsm, AN.pdf and TB.pdf from authorized storage. Python 3.12,
openpyxl, PyMuPDF and Poppler pdftotext are required. Run from repository root.

```bash
source /workspace/kicad10/activate
export A06C_FILES=/workspace/a06v/input
python3 scripts/verification/independent_connector_review.py --files "$A06C_FILES" --private /workspace/a06v/results
python3 scripts/verification/test_independent_connector_review.py --report validation/A06V_mutation_testing.json
python3 -m unittest discover -s scripts/verification
```

Local raw cells, matrix, both normalized views, pair membership, pinmux review,
per-field decisions and link verdicts remain outside Git. The generated public
files contain counts and review findings. Both SQLite snapshots passed integrity
and foreign-key checks. A06-C, A06-P and A07-P validator outputs reproduced
the committed reports. All 89 existing tests passed, then 91 with the new suite.
The clean synthetic control passed. All [25 mutations](../../validation/A06V_mutation_testing.json)
were detected, including mirrors, displacements, transpose and a rotated matrix.
These tests establish sensitivity to the injected changes, not source infallibility.
No physical tests, circuit changes or manufacturing decisions were made.
