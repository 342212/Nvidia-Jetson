# C03-A3 · C03-B readiness by operation

**Reference calculations can proceed under a separate assignment.
Gate 9 remains held for production.** This review made no native model.

| Operation | Evidence decision | Boundary |
| --- | --- | --- |
| A. Mathematical reconstruction | READY for P3737 A05 | Use the retained C03-A2 ledger and transform. Verify coordinates, spacing, counts, omissions and aperture sets. No dependency on contact current, target stack choice or final thermal design. |
| B. Private KiCad 10 inspection model | READY WITH RESTRICTIONS for reference geometry only | Requires separate assignment and isolation outside production libraries. Include the two mask sets explicitly. Compare flashes and mark areas where board copper changes the result. No populated nets, assembly clearance guarantee, production courtyard, inferred pegs or model registration. |
| C. Production-qualified footprint | HOLD | Require approved suffix pair and orientation, copper and mask disposition, verified via and stencil process, seated tolerances, datum and clearance checks, ratings and independent review. |
| D. Manufacturing and physical assembly | HOLD | Additionally require approved assembly data, hardware and cooling stack, supplier and assembler qualification, test and inspection plans, physical verification and explicit owner release. No ordering or manufacturing authorized. |

## What a future inspection can establish

1. Preserve the [C03-A2 coordinate conventions](../../mechanical/connector/C03A2_ORIENTATION_TRANSFORMATION.md).
   Compare all 699 identifiers and centers at the 0.001 mm source grid
   and verify all 16 voids. Check the eight landmarks and asymmetric
   functions. Keep the supplier row reversal separate from the plotting
   Y-axis change. Preserve commercial restrictions on all contacts.
2. Compare source padstack and output layers separately. Expect 699 round
   Ø0.500 copper flashes and matching paste apertures. Require 456 mask
   apertures at Ø0.600 and 243 at Ø0.550 at the exact retained sites.
   Do not infer a mask population from net type or position.
3. A geometry-only native inspection would need isolation, unique
   preview identity, a visible non-production notice, native load and
   independent coordinate and aperture verification. Keep original
   artwork as an external comparator. No production table registration,
   placement, footprint assignment or board-level copper reconstruction.
4. Compare body and assembly extents as distinct reference layers.
   [Mechanical fit](../../mechanical/connector/C03A3_C8_TOLERANCE_ANALYSIS.md)
   and [wettable area](../../mechanical/connector/C03A3_MASK_AND_PASTE_ANALYSIS.md)
   are separate engineering questions. Neither is proven by matching
   a geometric inspection model.

## Release evidence

The [18-item reassessment](../../validation/C03A3_remaining_evidence.csv)
retains three resolved reference inputs, twelve partial and three open.
M03 is limited to the copper flash. M04 includes the merged copper issue.
M15 gains guide and hardware evidence but conflicting identifiers remain.
No row represents a production approval. See the [mating record](C03-A3_MATING_QUALIFICATION.md),
[process and electrical review](C03-A3_MECHANICAL_REVIEW.md) and
[updated contract](../architecture/connector/C03B_FOOTPRINT_INPUT_CONTRACT.md).

Prioritize the installed commercial assembly/FAB BOM, applicability of
203456-0002, Molex 2028280001 PS 000, axial travel and loading evidence.
Request the matching routing guide and qualified models, support hardware
crosswalk and assembler process data. These can progress independently
of future reference-only math. Preserve C8 as the comparison baseline,
C5 as a separate constrained alternative and all existing electrical holds.

## Verification and private handoff

The 59 targeted software tests include four new arithmetic checks.
The recorded stack JSON reproduced exactly. KiCad 10.0.9 preflight,
structure validation and production guard passed. No physical measurement,
fabrication trial or new native design was performed. Originals and
populated neighborhood data remain outside Git. The private archive
includes the four SVG sheets, PDF, comparison scripts and per-site
results. It requires the retained A05 inputs for replay.

| Private file | SHA-256 |
| --- | --- |
| ORION-X64-C03-A3.pdf | `f31ca78fd08f03dc575e75fffb27da7869b95fa485c6c58f4f5cf65a3a7dc35f` |
| ORION-X64-C03-A3-private.zip | `27bf086c20020418d12e67472510b6150e1a19ae2f4892cba5c5d8eda66f03d3` |

C03-A3 ends at this review. No C03-B assignment has begun.
