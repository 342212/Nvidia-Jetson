# C03-B · Independent readback of P3737 A05 J3

**REFERENCE GEOMETRY ONLY · NOT PRODUCTION QUALIFIED · NOT FOR FABRICATION**

The generator takes pitch breaks from the A2 ledger. The comparator
reopens the original exports, independently decodes their geometry and
uses the fixed J3 origin. The exports represent the same reference design.
Agreement checks reconstruction and translation between formats, without
establishing as-built tolerances or independent vendor certification.

| Evidence | Registration and test | Result |
| --- | --- | --- |
| Allegro ASCII | PACKAGE J3 front, zero angle. TOP PIN circles, NV_SOLDERMASK_TOP arcs, PASTEMASK_TOP circles | 699 labeled matches for every tested layer. The generic SOLDERMASK_TOP field alone gives 699 large openings and misses the 243 exceptions. |
| Valor ODB++ | CAD step, PKG 0 PIN and CR plus CMP and TOP pin indices, top, smt, spt features | 699 local-to-absolute and labeled matches, including per-site mask and paste |
| Gerber | l1_top.art positive Ø0.500 flashes and masktop.art circular regions, modal X/Y and I offsets | 699 exact matches each, no corresponding J3 features at 16 void probes. Spatial association only, no terminal IDs in these images |
| Gerber paste | RS274X_out.log lists pastetop and pastebot, no corresponding image in G.zip | **GERBER_PASTE_ARTWORK_UNAVAILABLE**. No residual or count asserted |
| NVIDIA DG v1.81 | Embedded pin descriptions, Jetson_AGX_Orin_Pin_Matrix and Fig 3-2 | 715 logical positions, 699 IDs and 16 omissions. No metric residual from the logical grid |
| Molex 2034560003 A7 and 2048430001 A4 | Sheet 2 recommended layouts and [prior callout review](C03-A2_MOLEX_RECONCILIATION.md) | Each vector array has 699 circles. Compared row populations, ordering of all narrow versus wide gaps and stagger direction in the registered view. No PDF scale used for lengths |

## Numerical interpretation

Model minus reference in integer nm, with exact decimal parsing. Retain
ASCII 1,000 nm positions, Valor decimal mm as recorded and Gerber 4.5
metric ticks of 10 nm. Require exact integer equality after conversion.
For all four comparable sets the maximum, mean absolute and RMS radial
errors are zero at source resolution. The Gerber test requires a feature
at the exact point before recording equality. No nearest-feature snapping,
best-fit rotation, free offset, display rounding or fabrication tolerance
enters acceptance. Diameter differences are zero for supported A05 layers.
See [aggregates](../../validation/C03B_coordinate_results.csv). Private
analysis/contact_errors.csv retains each signed component and evidence
type, with NA for unsupported observations.

At the fixed placement only the Y-axis convention change with zero
rotation matches 699 IDs across the [eight cases](../../validation/C03B_orientation_results.json).
NVIDIA L3 maps to Molex A3 and NVIDIA A3 to L3. Column order is unchanged.
No physical mirror of an already numbered carrier is warranted.

The Molex nominal Ø0.500 land matches all 699. Against nominal Ø0.600
mask, 456 are identical and 243 differ by −0.050 mm. Maximum absolute
difference is 0.050 mm, mean absolute 0.017382 mm and RMS 0.029480 mm.
The smaller opening is at the lower drawing limit. The land and opening
diameter tolerances of ±0.050 mm and land position control of Ø0.050 mm
do not constitute an assembly process allowance. A minimum opening with
a maximum land leaves zero radial registration budget. Preserve the two
populations for comparison. No substitution of a single nominal size,
release of merged copper or qualified stencil follows from these results.
