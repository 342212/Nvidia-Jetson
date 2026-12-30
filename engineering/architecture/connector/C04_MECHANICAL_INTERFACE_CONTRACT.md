# C04 mechanical interface contract · C03-D handoff

**The carrier XY reference is established. STEP registration is on hold.**
All lengths below are in mm. These are inputs for a future assignment.
No model has been attached, no mechanical solution selected and no C04
registration performed.

## Frames and registration features

| Frame | Evidence and convention | Status |
| --- | --- | --- |
| E · A05 carrier | P3737 A05 Allegro J3 SYM and ODB++ top CMP and toeprints, +X right, +Y up. Pivot O = (39.500, 71.565), front, 0°, unmirrored. | Established for this reference |
| H · KiCad footprint | Front view, +X right, +Y down. xH = xE − 39.500 and yH = 71.565 − yE. O = (0, 0). Array bounding midpoint (0, +0.200). The inspection board's (100, 75) translation is disposable. | Established at all 699 sites |
| M · proposed mechanical frame | Right-handed at O on the carrier's finished module-facing PCB surface, Z = 0. +Z points toward the module. In the front view X = xH, Y = −yH. | Convention only, pending a specified physical surface and thickness stack |
| Molex PCB pattern | 2034560003 PSD 000 A7 sheet 2 Detail A, land position Ø0.05 to C / B / A. C is the board face, B relates to 9.00 ±0.05 across C–J, A to 56.80 ±0.05 between columns 3 and 63. | PCB datum scheme established. Component CAD origin, axes and installed seating offsets missing |
| Module drawing | NVIDIA DS-10662-001 v1.81 pp53–55 Figs 7-2 through 7-4. Ø3.50 ±0.20 module holes on 79 × 92 centers. Notch reference 39.50 right, 20.44 down from upper left axis. Apply .XX ±0.10 only where applicable. | Nominal mechanical reference. Confirm assembly and terminal datum |

Preserve the [view and numbering proof](../../reviews/C03-D_ORIENTATION_PROOF.md).
NVIDIA DG-10653-001 v1.81 Fig 3-2 shows A3 above L3 on the module
view and L3 above A3 on the carrier. Convert the Molex row convention
once. Retain the 12 asymmetric landmarks as orientation tests. A front
view Y conversion is separate from physically mating the two boards.

A05 MEC14–17 are plated Ø2.750 ±0.050 carrier holes on 79 × 92 axes.
Relative to O in M, the candidate axes lie at X = ±39.500 and
Y = +20.435 or −71.565. See the [drill and datum evidence](../../reviews/C03-A2_MOLEX_RECONCILIATION.md).
They establish neither the thread nor the ORION mounting design.

## Supplied module STEP · provisional reference only

The [simplified SKU0 model](../../../mechanical/A05R2_MODULE_MODEL_INSPECTION.md)
is 245-13701-0000-000_ASM, exported 2023-01-31, SHA-256
`eda6573c8bf8d5ee32414e16eee6e923c0a20848174a1fa7307e52e2aaf756ba`.
Keep its original millimeter coordinates. Vertical hole axes intersect
X = 1.50 or 80.50 and Y = −4.25 or 87.75. The PCB-like body spans
Z = 0 to 1.57 and the connector solid spans −4.777 to 0. Its XY center
(41.00, 68.26) differs from the notch midpoint (41.00, 67.31) by 0.95.
Use the [measured recesses](../../reviews/C03-A_MECHANICAL_EVIDENCE.md)
as cross-checks. The notch offset and A05 pivot differ by 0.005 in Y,
consistent with drawing rounding. Neither a corrective shift nor a fit
can be justified from that agreement. The supplier-to-land, supplier-to-
module and module-to-carrier 3D transforms remain unsolved.

## Seating and stack limits

P3737 A05 BOM K Design row 1463 establishes J3 as Molex 203456-0003.
For the conditional C8 case only, the 5.50 carrier and 2.50 module
(204843-0001) contributions give 8.00 between opposing PCB faces.
See Molex A7 and 2048430001 PSD 000 A4 sheet 2 mating views,
2028280001-AS A3 §4 Fig 15 p23 and NVIDIA DG v1.81 §3.2.
The 5.00 short/short case changes J3. The 11.00 tall/tall case falls
outside those DG options. Free heights, ball tips, mating centerlines
and the simplified solid cannot establish finished seating planes.

* DS Fig 7-3 cover 4.00 ±0.10 with DG attachment variation ±0.10
  gives 3.80–4.20. With the DG example spacer 4.20 ±0.13 the
  effective support spans **7.87–8.53**. AS §2.7 p9 and DG §3.3
  pp11–12 give a recommended comparison band of 7.85–8.15. The
  upper extreme exceeds it by 0.38, or 0.33 against the distinct
  ±0.20 illustration in DG §3.2. This screen cannot predict a contact
  failure. Changing nominal spacer height alone cannot cover the spread.
* Keep AS Fig 17 p25 rigid ±0.15 per lateral axis separate from axial
  travel. The two lower envelope corners lie 32.238 from their nearest
  candidate support, beyond the AS §2.6 recommendation of 30. Confirm
  support and underside fixture locations under load. Resolve the M2
  annotations and DG §3.4 M3 instructions using actual hardware records.
  See the [stack calculation](../../../mechanical/connector/C03A3_C8_TOLERANCE_ANALYSIS.md).

## Evidence required before registration and qualification

1. Obtain assembly and FAB applicability for the 64GB commercial module,
   an installed mate BOM/AML or NVIDIA confirmation, and an authoritative
   [203456-0002 mating annotation disposition](../../reviews/C03-A3_MATING_QUALIFICATION.md).
2. Obtain revision-matched Molex STEP files and controlled drawings for
   both exact halves. Require units, handedness, indicator, terminal and
   mounting datums, installed ball collapse, seating offsets to finished
   boards and the nominal mated transform. Obtain a matching module model
   or controlled equivalence. Hash and record every model revision.
3. Before accepting any future transform, verify three noncollinear
   terminal references and the complete contact map, all four support
   axes, the notch, board normals and facing planes. Report residuals
   against source tolerances. Reject reflected solids and automatic
   centering. Do not infer an origin from an envelope.
4. For fit, obtain Molex 2028280001 PS 000, mated height tolerances,
   compression, engagement, wipe, force, coplanarity, XY and angular
   limits, actual board stack, bow, fasteners, preload, tooling and
   thermal loads. Check insertion, removal, loaded deflection, cooler,
   stiffener, keepouts and enclosure clearance at tolerance extremes.
   Require independent human review and physical validation. Gate 9
   remains held.
