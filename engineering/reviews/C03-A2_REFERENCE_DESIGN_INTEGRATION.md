# C03-A2 · P3737 A05 reference integration

## Identification

**J3 is C8, Molex 203456-0003.** The P3737 A05 design BOM
(699-13737-0000-500, K Design, effective 2023-10-11, exported 2023-10-23)
has one J3 occurrence across 2,908 rows of NvidiaMultiLevelBOMWithAML.
Row 1463 gives “Interconnect (SMD)  MIRROR MEZZ 7PX11R 5.5mm HEIGHT”,
quantity 1, Molex-Japan Co., Ltd. No alternate J3 AML entry is listed.
The abbreviated title cannot establish array size. The layout uses
65 × 11 less 16. The BOM height describes the connector half, not the stack.

Valor CAD comp_+_top/components CMP 0 and its properties tie J3 to NVIDIA
080-1489-000, CVM_CONNECTOR, fixed placement, parent CON_B2B_699_CVM_65X11_MIRROR.
The ASCII package is CON_MIRMEZ_699_BGA_ST_P009_P013_P015_REVERSE.
Assembly 142-13737-1000-A05 sheet 1 and Concept P3737-A05 sheets 3–5
support populated design intent. No specific assembled unit was inspected.
C5 (204843-0001) is the other candidate, absent from this J3 BOM entry.
ORION-X64 selection remains open.

## Evidence custody

[Ten original file fingerprints](../../validation/C03A2_sources.json)
bind filenames to SHA-256 and byte counts. Private copies matched uploads
byte for byte. Five PDFs parsed without repair. All ZIP and XLSX members
passed CRC checks, including a separate gzip test on the inner Valor
616-13737-1000-A05.tgz. The A05 layout binary has an Allegro database
signature. Native Cadence reopening and equivalence to the supplied ASCII
export remain untested. Revision keys are P3737 A05, Molex 2034560003
PSD 000 A7 (2024-08-13) and 2048430001 PSD 000 A4 (2021-05-19).
The later A7 issue supports comparison today, without establishing the
issue used for the historical layout. File integrity does not certify provenance.

## Physical extraction

The October 25, 2023 Allegro ASCII export uses millimetres on a 0.001 mm
grid. J3 SYM and Valor CMP 0 agree on a top-side, unmirrored, 0° placement
at the body center. Private pads.csv retains absolute coordinates to three
places. Package 0 PIN + CMP translation, component TOP records and all
three Allegro PIN layers agree at 699 unique centers. The 2022-03-21 Valor
data use mm. Integer 0.00001 mm comparisons preserve RS-274X FSLAX45Y45
MOMM precision, taking the artwork header over the log's generic 4.4.
Compare modal D13 circular flashes on l1_top and closed G02 regions on
masktop against top r500, smt circular regions and spt r500. No matching
land features occur at the 16 logical omissions. The exports share design
ancestry. This tests design data, without measuring manufactured boards.

| Definition | Result in mm |
| --- | --- |
| PSM_BGA_050C_060SM_050PM, TOP | 699 round Ø0.500, confirmed in package, copper layer and Gerber |
| PASTEMASK_TOP | 699 round Ø0.500, confirmed in spt. No paste Gerber or stencil thickness |
| SOLDERMASK_TOP | Generic Ø0.600 on every site |
| NV_SOLDERMASK_TOP | 456 × Ø0.600 and 243 × Ø0.550, exact center and diameter agreement with both manufacturing exports |
| Reduced openings | 194 ground and 49 supply net sites. Cause and process margin unverified |

The 64.90 × 22.20 mm placement and assembly extents exceed nominal body
size by 0.20 mm per axis. Private outlines.csv retains 161 lines and
22 arcs for assembly, both placement boundaries, silk and mating graphics.
No separate J3 locating drill appears in the pin set. The four MEC14–17
supports are separate parts on a 79 × 92 mm rectangle consistent with
DS v1.81 Fig 7-2. Their center falls 25.565 mm below the package origin.
This supports reference registration only. Do not infer module hardware
engagement or final board mounting from the layout.

## Stack evidence

NVIDIA 607-13737-1000-A05 (2022-03-20), sheets 1–2, compared with Allegro
LAYER records, describes ten copper layers, six signal and four plane.
The private stack.csv preserves all 21 material entries, foil/plating,
individual dielectric grades, effective Dk and mil values (×0.0254).
All thicknesses agree to 0.001 mm. The sum excluding masks is 1.577 mm
against a 1.57 ±0.15 mm target. With both masks it is 1.613 mm, matching
the ASCII header. Check the regional applicability and mask exclusion in
sheet 1 note 1 against the controlling fabrication drawing.

The private impedance.csv retains 5 single-ended and 13 edge-coupled
cases with reference planes, widths and gaps. Sheet 2 gives no separate
L6 recipe. Do not mirror L5 automatically. Fabrication controls include
halogen-free material, Dk verification at 1 GHz and conditional width
compensation. No ORION-X64 stack, routing rule or fab process is selected.

## Electrical correspondence

The [transform](../../mechanical/connector/C03A2_ORIENTATION_TRANSFORMATION.md)
and [aggregate checks](../../validation/C03A2_contact_comparison.csv) cover
each occupied identifier. The private C03A2_contact_comparison.csv joins
nominal artwork, actual apertures, names, nets, commercial classification
and Molex carrier labels. Concept 600-13737-0000-500 sheets 3/4/5 yield
300/131/268 pin rows. Pairing the ID and adjacent inward symbol text
gives 683 exact names plus four GPIO zero-padding differences and twelve
PEX L versus C prefix differences. Retain both names. Outward individual
labels match 405 board nets. PDF line groups corroborate another 293
connections (244 common grounds, 39 high and 10 medium rail sites).
Sheet 5 shows the remaining A3 ground directly. Inspect junctions visually,
especially J62 crossing the ground bus. This is a graphic reconciliation,
without native Concept netlist signoff.

The read-only corrected SQLite contact_registry and DG 1.81 embedded
Pin Descriptions 1.5 matrix and DG columns C–E have identical occupied
keys. Matrix annotations differ from DG column D at the two presence
loops, J62 and L53. The commercial database resolves the variant on L53.
Use its 38 reserved holds even where historical functions exist. In
particular SAFE_3V3 at L53 contradicts commercial use. For J62 the
symbol's GND_009 name masks a distinct net. Sheet 3, Allegro R324 ends
and BOM row 1477 corroborate a series zero-ohm part to ground. Do not
short that site directly. No reference circuit or electrical permission
transfers to ORION-X64.
