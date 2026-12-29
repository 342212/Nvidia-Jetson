# C03-A2 · Molex reconciliation and Gate 9 disposition

**P3737 A05 J3 is 203456-0003. The commercial module's installed
connector is still unidentified.** This supplement updates the
[C03-A candidate assessment](C03-A_CONNECTOR_IDENTIFICATION.md).
The [reference integration](C03-A2_REFERENCE_DESIGN_INTEGRATION.md)
establishes reference placement and connectivity only.

## Mating and part control

Both Molex product customer drawings are third-angle, mm, NTS. Use
2034560003 PSD 000 A7, approved 2024-08-13, and 2048430001 PSD 000
A4, approved 2021-05-19. A7's template revision B is not the part
revision. Each sheet 2 supplies the corresponding mating illustrations.

| Pair | Nominal board gap in mm | Scope |
| --- | ---: | --- |
| 204843-0001 with itself | 2.50 + 2.50 = 5.00 | A4 short example, C5 only if the module half is confirmed applicable |
| 204843-0001 with 203456-0003 | 2.50 + 5.50 = 8.00 | A4 and A7 mixed example, consistent with DG 1.81 p10 and the C8 reference |
| 203456-0003 with itself | 5.50 + 5.50 = 11.00 | A7 illustration, outside the DG target cases |

P3737's ASCII J3 MECH_DIMENSION graphic separately labels a **mating**
MPN 203456-0002 alongside an internal number also used on J3. Neither
provided drawing establishes that suffix as the fitted module part.
Do not substitute it for the J3 BOM item or silently translate it to
204843-0001. Obtain the module assembly/FAB BOM, the applicability of
that annotation and a controlled manufacturer mating cross-reference.
The drawings support nominal combinations independently of that question.

## Drawing controls vs layout

- Both sheets 1 show a 64.70 × 22.00 envelope, 20.10 feature dimension,
  pin A3 indicator and pickup pad. The side views dimension 4.65 and 4.91
  for C5, 7.65 and 7.91 for C8. The difference of 0.26 in each pair
  does not specify ball diameter or installed collapse. The two-decimal
  general tolerance is ±0.20 mm where applicable, A7 angular ±0.5°.
  Do not apply general tolerances to boxed basic or parenthesized reference
  dimensions. The 8.11 mm layout height property is consistent with
  7.91 + 0.20. It cannot establish seated clearance.
- Both sheets 2 show 699 NSMD lands, Ø0.50 ±0.05, position Ø0.05
  relative to C | B | A, and mask Ø0.60 ±0.05. The 56.80 span is
  ±0.05 on both, and A7 specifies 9.00 ±0.05 across the inner rows.
  J3 spans 56.80 between columns 3 and 63 on A, 9.00 from C to J,
  and 15.00 across all rows. Row pitch 1.50, 0.20 stagger and mixed
  0.90/1.30 intervals agree with Detail A and the [full comparison](../../mechanical/connector/C03A2_ORIENTATION_TRANSFORMATION.md).
  The supplier's 77-pair marking does not allocate module interfaces.
- The P3737 copper is nominal. Its 243 reduced mask openings sit at the
  lower drawing limit before any process variation. For Ø0.50 copper,
  concentric radial margins are 0.050 and 0.025. A Ø0.55 land under
  Ø0.55 mask has zero radial margin before misregistration. Minimum
  nominal same-row mask web for two Ø0.60 openings is 0.90 − 0.60 =
  0.30. Confirm etch, mask registration, web and ball assembly capability
  together. No production aperture choice follows. No stencil thickness
  or paste recommendation appears on these drawings. A05 uses Ø0.50 paste.
- The BGA uses lead-free SAC balls. The drawings refer to Molex
  2028280001 PS 000. Obtain this specification and the DG §3 application
  guide 2028280001-AS-000.pdf for assembly limits, coplanarity, contact
  travel, force and simultaneous-current derating. The layout property's
  current and voltage text cannot qualify the connector.

## Registration and remaining fit

Valor package 19, drill symbol r2750 and NC through tool T10 establish
four plated Ø2.750 ±0.050 reference holes at the support axes. The
layout center lies 39.500 and 20.435 from the left and upper axes,
respectively. DS v1.81 p55 Fig 7-4 shows 39.50 and 20.44 to the
module notch datum. The second offset differs by 0.005, consistent with
rounding. Coincident functional datums, as-assembled supports and
tolerances still require confirmation. The sheet 2 reference PCB section
(1.60) is within the A05 target range. It sets no allowable bow.

Retain [both DG bounds](../../mechanical/connector/C03A_STACKUP_CALCULATIONS.md).
The reference gaps do not resolve DG's ±0.15 vs ±0.20 examples.
The wider worst-case support mismatch interval remains −0.33 to +0.73.
No supplier travel, minimum overlap or allowable compression is established.
Check C5's under-module exclusion and separately qualify C8's actual
protrusions, hardware, service access, cooling and load path.

**Gate 9 held.** See the [18-point reassessment](../../validation/C03A2_dimension_reconciliation.csv)
and [decision record](../../validation/C03A2_footprint_readiness.json).
Recommended next assignment is controlled module-side identification and
mating/process review. No footprint, placement, physical testing,
manufacturing, ordering or purchasing is authorized.
