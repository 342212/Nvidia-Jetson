# C02-SV · Defect disposition

The [baseline findings](C02-SV_ORIGINAL_RESULTS.md) and first-run
measurements were frozen before corrections. The [defect register](../../validation/C02SV_defects.csv)
maps ten root causes to fixtures, changed modules, outcomes and permanent
[regression tests](../../scripts/verification/test_independent_qualification.py).
The implementation is under [kicad_source](../../scripts/verification/kicad_source/).
Checkpoint c9cb0a6 contains the corrections. The severity scale uses P0
for a false strict acceptance of a challenged case. Even a successful
checker invocation has no authority to release hardware.

## Three P0 defects, four false strict successes

- **SV01** counted passive endpoints marked do-not-populate as fitted
  destinations. This affected both mandatory loads and the return side
  of a required link. The new eligibility check requires an external,
  populated, nonvirtual terminal with a usable electrical type. Source
  attachments to unpopulated parts still count for isolation prohibitions.
  Topology cannot prove assembly or supply adequacy.
- **SV02** compared reference, library and pin inventories while overlooking
  the XML value. E_value changes that field and deliberately updates the
  derivative digest. The checker now compares the instance Value property
  with the XML value. This is a content consistency test. Independent
  trust in the capture process remains necessary.
- **SV03** lost conductor multiplicity when joining endpoints. The graph
  now indexes unordered endpoint pairs by sheet occurrence. Reversing
  a segment cannot conceal duplication. The checker withholds qualification
  until the ambiguity is removed.

All four grid cases passed ERC and the original strict checker. All four
now stop. Compare [before](../../validation/C02SV_grid_before.txt) and
[after](../../validation/C02SV_grid_after.txt).

## One P1 defect

**SV04** counted only terminal peers on a dedicated series path. A wire
stub adds no electrical peer. Counting segment incidence and endpoint
terminations now detects an extra tap or open tail on the protected side.
The valid direct strap still passes. Do not extrapolate to arbitrary
analog networks or treat a logical destination name as physical evidence.

## Six P2 defects

- **SV05** checked placement against allowed units in one direction.
  An explicit units list now requires the complete scheduled set.
- **SV06** joined a bare interior pin to a through segment. Native export
  kept it separate. The source reader now holds this geometry for review.
- **SV07** retained competing labels without a warning. Conflicting local
  or global labels on one sheet now block qualification. Names across
  legitimate hierarchy boundaries remain separately scoped.
- **SV08** skipped unknown fields under wires and embedded definitions.
  The tested nested extensions now stop source verification even when
  native execution is unavailable.
- **SV09** used an unresolved power expression as a global net key.
  Interpolated or missing power values now produce an explicit limitation.
- **SV10** treated partial component UUID coverage as foreign identity.
  When an exported identity exactly matches the recorded occurrences on
  one sheet of a distributed component, omitted UUIDs are reported with
  missing evidence. Strict mode still stops. H_common retains a separate
  partition discrepancy. An unknown UUID still fails identity comparison.

No P3-only finding required a patch. The native near-contact discrepancy
and unresolved scope boundaries remain in the [acceptance matrix](../../validation/C02SV_acceptance_matrix.csv).
Neither the original results nor the frozen generator were edited to remove
failures.
