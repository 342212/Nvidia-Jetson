# C03-A · Mechanical evidence and Gate 9 decision

**Footprint generation is blocked.** The [candidate review](C03-A_CONNECTOR_IDENTIFICATION.md)
establishes a two-part carrier shortlist. No specific mate, layout,
stack or procurement choice is approved. The [ten dispositions](../../validation/C03A_footprint_readiness.csv)
separate a positive series listing from actual pair compatibility. The
readiness test fails because mandatory evidence is missing. No
physical failure was observed.

## Geometry inspection

Reopened the supplied ZIP and verified both entries by CRC. The STEP
SHA-256 is `eda6573c8bf8d5ee32414e16eee6e923c0a20848174a1fa7307e52e2aaf756ba`.
This matches the [prior model](../../mechanical/A05R2_MODULE_MODEL_INSPECTION.md).
FreeCAD 1.0.0 with Open CASCADE 7.8.1 read a valid compound of 19
solids and 33 shells. Measurements below use optimalBoundingBox(False)
and vertex coordinates in the original model frame, in mm.

* Overall X −2.50…84.50, Y −8.25…91.75, Z −5.11…11.18.
  Four vertical cylindrical axes at X 1.50/80.50 and Y −4.25/87.75
  have radius 1.75. The 79 × 92 spacing agrees with DS Fig 7-2.
  These are module holes. Carrier hole geometry is unresolved.
* The PCB-like body spans Z 0…1.57. The lower cover extends to −4.11.
  The TTP-to-cover distance 15.29 agrees with DS Fig 7-3 and TDG
  Fig 3-6. Overall model height 16.29 includes an open four-face shell.
  DS §7.3.1 states 16.0. The included features differ. Do not certify
  fit from either number alone or equate the shell with installed travel.
* Connector solid X 8.65…73.35, Y 58.21…78.31, Z −4.777…0. Its center
  (41.00, 68.26) is 19.49 from the upper mounting-axis row. At both
  ends the recessed side faces have vertex pairs at Y 66.56 and 68.06,
  with X steps 8.65→9.25 and 73.35→72.75. Thus the two notch centers
  define a midpoint at (41.00, 67.31). Relative to (1.50, 87.75)
  the distances are 39.50 and 20.44. This explains the earlier 0.95
  difference with DS Fig 7-4 on the simplified geometry. Supplier
  terminal datums and the commercial assembly are still unverified.
* The 20.10 solid width and 20.30 shell width differ from DG Fig 3-1's
  22.00 illustration. DG also shows 4.65/7.65 side profiles and a
  separate 7.91 elevation dimension. Keep these independent of the
  2.50/5.50 contributions to the mating plane. No assumption about
  ball projection, unfolded travel, variant or supplier envelope follows.

## Evidence boundaries

[D01–D38](../../mechanical/connector/C03A_DIMENSION_REGISTER.csv)
separate reference, nominal, toleranced and measured values. Unknown
basic dimensions and recommended land pattern entries are requests for
supplier evidence. No basic pitch, mask opening, copper profile or paste
aperture is certified. The DG illustration does not supply a production
land pattern. [M01–M18](../../validation/C03A_missing_dimensions.csv)
give the missing limits and required comparisons.

The [orientation experiment](../../mechanical/connector/C03A_ORIENTATION_ANALYSIS.md)
confirms the DG view relationship. The off-center notch is a useful
independent mechanical feature, with no terminal registration in this
model. The [stack calculations](../../mechanical/connector/C03A_STACKUP_CALCULATIONS.md)
show sensitivity to spacer and plate variation and retain the support
and cooling requirements. Both configurations await engagement limits,
as-built evidence and application-specific load and clearance review.

## Reproduction and handoff

* Visually reviewed the available NVIDIA figures, compared printed
  occupancy with PIN and the corrected registry, replayed all eight
  transforms, recalculated both tolerance chains and checked the SVGs.
  No manufacturer drawing sheet or P3737 package member was accessible.
* Ran 55 targeted tests with the controlled source set. All passed with
  no skips. Suites were test_a05r2, test_a05r3, test_connector_db,
  test_independent_connector_review and test_kicad_structure. KiCad
  10.0.9 structure and production guards passed on 50 sheets and an
  empty board. Both private archive hashes remained intact.
* The [input contract](../architecture/connector/C03B_FOOTPRINT_INPUT_CONTRACT.md)
  remains incomplete. Obtain the exact module BOM, applicable Molex
  drawings and specifications, P3737 copper and assembly evidence,
  and target constraints before further engineering. No physical,
  electrical, manufacturing or human approval. Stop at C03-A.
