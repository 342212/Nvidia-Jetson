# C02-C · Independent inspection of the private Orin library

**ORION-X64 REV-A · commercial AGX Orin 64GB · KiCad 10.0.9**

Scope is the isolated U1 inspection project. This is an independent software
and engineering review by Codex. Personnel sign-off remains outstanding.

## Evidence and method

The original C02-B ZIP at baseline `37dafa75abb1548fc918a20933e2af495b3025dd`
matched the owner's SHA-256. ZIP CRC, inventory and all 62 listed member
digests passed. The archive was never edited. Separate copies served for
inspection, relocation and GUI saves. The [contact record](../../validation/C02C_contact_verification.json)
identifies the original, its native files and the source digests.

For each physical position, the reviewer performed these comparisons outside
Git, separately from the C02-B generation and containment checks.

1. Extract NVIDIA **Jetson AGX Orin Series Pin Descriptions** 1.5 directly
   from Design Guide DG-10653-001 v1.81. Index `Jetson_AGX_Orin_DG`
   rows 2–700 by C. Read D and K, keeping original spelling and direction.
   Independently construct matrix keys from letter headers B1:L1 and
   numeric headers A2:A66 on `Jetson_AGX_Orin_Pin_Matrix`. Exclude blanks.
   Require identical key sets and compare actual matrix coordinates and labels.
2. Join the A06-V independent records, pairs and pinmux findings, corrected
   registry and matrix, C02-A ownership and C02-V policy to the frozen
   manifest. Check variant, reserved status, side, row, type, direction,
   holds, prohibitions, release conditions and permissions per position.
   All 1,534 alternate-function references on 389 contacts matched the
   schedule. No alternate was selected or instantiated as another pin.
3. Parse library and sheet independently. Resolve unit numbers from each
   native child name, read contact numbers, names, types and endpoints
   from pin records and associate the displayed badge by actual side and Y.
   Compare both definitions to each other and to those joined rows. Check
   fitted unit, reference, project path, root UUID and active pin UUIDs.
   Reconcile the XML unit sets, component timestamps and individual nodes.
4. Preserve the populated comparisons privately. The digest covers a
   position-sorted CSV of ID, active UUID, coordinates, type, name, unit,
   annotation, expected rules and result. It matched for delivery, a fresh
   containment run, relocation and GUI round trip. **699 matches, zero
   unresolved mapping differences.** No inference from totals alone.

## Reconciled source differences

| Position | Source distinction and native treatment |
| --- | --- |
| A3, L63 | Matrix adds GND_LOOP_0/1 to the two PRSNT names. Separate passive LOOP pins. Neither a ground assignment nor a short exists. |
| J62 | Matrix qualifies RSVD with a mandatory series zero-ohm path to ground. Passive, boxed 0R TO GND. No resistor or bypass exists in this preview. |
| L53 | PIN D406/K406 describe a supply input. J406 and matrix L54 reserve it on commercial JAO. RSVD, JAO NC, visible no_connect. Industrial supply excluded. |
| E26, E27 | PIN K240/K241 disagree on direction. A06-V records the input evidence for E26. Matrix F27/F28 and DG Table 2-2 preserve minus/plus identity. Both adjacent, unspecified and BLOCK. No endpoint mode or termination inferred. |

The other 695 matrix names and 698 unqualified table names match directly.
See [A06-V](A06-V_CRITICAL_FINDINGS.md) for the conflicting evidence,
[C02-V](C02-V_PIN_TYPE_DECISIONS.md) for candidate rationale and
[C02-B](C02-B_ELECTRICAL_RESTRICTIONS.md) for preview restrictions.

## Contacts and gates

* One locked, single-style definition and matching embedded library.
  Unit indices 1–30 map to U1A–U1Z and U1AA–U1AD. The 30 placements
  share U1. All 740 original UUIDs are distinct, including the root,
  ten text objects, 30 placements and 699 pins. No repeated ownership,
  stacked endpoints, hidden supplies or missing returns. U1B–U1F each
  own 49 visible GND pins. J62 is separate.
* All 93 pairs agree by identifier, positive and negative member across
  A06-V, the corrected database, ownership, policy and manifest. Each
  native pair has the same base name, opposite suffixes, one unit, one
  side and 2.54 mm separation. No reversal, collision or split. This
  establishes logical identity only. Physical mating remains unverified.
* A61 (POR bias), J60 (sleep direction) and L52 (shutdown driver)
  remain unspecified and blocked. L55 keeps the historical input type
  and BLOCK. The private policy preserves active-low shared assertion,
  Hi-Z release by ceasing to sink after both rails stabilize, no active
  high and no additional pull-up. PIN J202 cannot authorize a high driver.
  See DG v1.81 Table 5-1 p16 and Fig 5-2 pp19–20. Sink limits are open.
  D37 retains the separate standby V LIMIT warning. H40 and K40 retain
  distinct internal ID holds.
* L41, L42, L44, L45, L47 and L59 each remain LEGACY NC. With L53 and
  30 other reserved opens they account for 37 intrinsic no_connect types.
  J62 is the 38th reserved name. All 279 extra restrictions match the
  policy, including 55 quarantines checked by position against A06-V
  (48 CSI and seven USB2). No connection permission changed.

## Isolation

Both the supplied evidence and a new capture passed the existing
containment audit. For the independent [ERC reconciliation](../../validation/C02C_erc_reconciliation.json),
use the open case for each actual type in the [C02-V experiments](../../validation/C02V_erc_experiments.json).
Compare multisets of rule, UUID and transformed sheet coordinate for every
pin, including those with no expected finding. All 662 non-NC pins reported
open. The 119 inputs and 295 power inputs also lacked drive. All 1,076
errors matched exactly once. No missing, extra, suppressed or excluded
finding. Four factory-ignored categories are listed in the record.
ERC exited 5. Strict source verification exited 1 with REVIEW_REQUIRED and
no other findings. Neither result is a clean electrical release.

There were 699 singleton nets and no shared nets, electrical connections,
footprints, BOM rows or unauthorized markers. Board and simulation
exclusions were present. No P0 or P1 **implementation** defect was found.
Existing electrical risks remain. The P2 layout correction
in C02-C.1 leaves every library pin unchanged.

## Final dispositions

| Scope | Result | Boundary |
| --- | --- | --- |
| A · Native structure | PASS | One locked logical component on one inspection sheet |
| B · Contact mapping | PASS | Commercial logical identities and held exceptions, no physical transform |
| C · Graphical quality | PASS_WITH_RESTRICTIONS | [Worksheet fixed](C02-C_GRAPHICAL_REVIEW.md). Use unit zoom, static headings and separate domain evidence |
| D · Native portability | PASS | [Linux KiCad 10.0.9 tests](C02-C_PORTABILITY_REVIEW.md) with disposable copies |
| E · Electrical isolation | PASS | All active contacts open, actual diagnostics retained |
| F · Restricted preview | PASS_WITH_RESTRICTIONS | C02-C.1 private inspection only |
| G · Production symbol | FAIL | Gates 5, 8 and 10 remain failed. No release, integration or wiring |
| H · Physical footprint evidence | INSUFFICIENT_EVIDENCE | Gate 9 awaits the [connector evidence](../architecture/C03_CONNECTOR_INTERFACE_CONTRACT.md) |

The [remaining blockers](../../validation/C02C_remaining_blockers.csv)
require source and engineering decisions. All 199 automated tests passed,
including the new default worksheet regression. The production check
reported 50 sheets, 804 distinct UUIDs and an empty board. No hardware
test was performed and no manufacturing or procurement is authorized.
