# C03-B · Mathematical connector geometry

**REFERENCE GEOMETRY · NOT PRODUCTION QUALIFIED · NOT FOR MANUFACTURING**

Scope is NVIDIA P3737 A05 J3, Molex 203456-0003, C8. No native footprint,
nets, symbol association or PCB edits. Preserve the [C03-A3 disposition](C03-A3_C03B_READINESS.md).
[Geometry interface and replay](../../mechanical/connector/geometry/README.md).

## Construction

Read the frozen A2 contact ledger only after checking the file hashes.
For each of two adjacent complete rows (C, D), take all 64 successive
differences in ascending column order. Every interval is 0.90 or 1.30 mm.
The wider intervals occur seven times on each witness row, with a
two-column phase change. Their first centers differ by 0.20 mm.
The signed same-column stagger is not constant around the wider intervals.
Derive row pitch from B3 minus A3 (1.50 mm). Repeat the two measured
interval sequences by row parity, without fitting a uniform grid.
Compare every resulting center with its labeled reference. Sheet 2 of
Molex A7 and A4 supplies the pitch, stagger and span checks. Exact
sequence indices are in the private parameters.

The 11 × 65 logical grid has 715 slots. Exclude columns 1, 2, 64, 65
on A, B, K, L. Their extrapolated positions are indexing probes only.
Retain 699 distinct lands, including 38 commercial reserved holds.
No contact has connection permission. Each center is an integer nm pair.
Preserve 0.001 mm ASCII grid and use six fractional places for display
in mm. Derived lengths and areas may require noninteger representations.

## Registration choices

| Origin | Placement and rotation | Datum and assembly implications |
| --- | --- | --- |
| Manufacturer pick origin | No certified placement point identified | Pickup tape and A3 indicator do not define a model transform |
| Nominal body center | Symmetric envelope, stable at zero rotation | Reference body center agrees with SYM center. Drawing tolerance remains |
| Mechanical A/B/C datums | Control the feature positions | No released pick or STEP origin conversion. Use the actual drawings |
| Allegro placement | **Selected provisionally**. Exact reversible translation, same pivot as Valor | Best trace to reference assembly coordinates. Recheck placement-machine zero |
| Center of extreme contacts U | Balanced pad extents, 0.200 mm below placement | Changes the pivot. Preserve explicit conversion and avoid rotation offset |
| Molex A3 center C | Convenient labeled registration, far from body center | Analysis origin only. No certification implied |

Define H with origin at J3 SYM, positive X right and Y down on front
copper, rotation zero. For absolute reference E and placement O in nm,
H = (Ex − Ox, Oy − Ey) and E = (Ox + Hx, Oy − Hy). R = diag(1,−1),
RᵀR = I, determinant −1. D and F_local are Y-up offsets from O. F_board
and G coincide with E after explicit unit conversion. U shares X with D
and its ordinate is Dy + 200000. The private homogeneous matrices give
both directions for every physical pair, including analytical C.
A and B use zero-based indices (j,i) → (j,10−i) per DG v1.81 Fig 3-2.
This index transform ends at the identifier lookup. A transformed logical
index does not locate a physical land without the nonuniform row rule.
The H sign change handles screen axes, never a second renumbering.
No supplier CAD placement, machine angle or seated datum is inferred.

The validator tests 699 points in both directions across 29 frame pairs,
unit determinant magnitude, orthogonality, exact inverse and closure,
layer polarity and margins, schema and frozen coordinate correspondence.
Only numerical and software checks are represented.

## Private visual validation

The self-contained HTML displays the carrier from H. Frame selection changes
the readout, signed displacements and search coordinates, while the front
view remains fixed. Region and full-artwork overlays stay independent.
Chromium offline checks compared the 699 IDs, circles and two mask sets
with the private CSV, toggled 15 controls and exercised eight frames,
three modes, search, zoom, pan, reset and seven pair calculations.
The measurement label was moved off the contacts. Screenshots cover
desktop and phone. No JavaScript errors or external requests observed.
Managed Chromium disallows file URL navigation. The test injects the
standalone file contents directly in an offline browser context.

Inspected all ten A3 landscape sheets in order. Moved the sheet 01
identifiers below the disks for legibility and checked the enlarged
labels. No clipping or dimension collisions observed. IDs are best
read at full size or enlarged. Verified 7,693 plotted site instances
against the local ledger, including both views on 03 and 07 and the four
detail sites on 08. SVG centers and radii match at six decimal drawing
units. PDF paths remain vector. Maximum center-component and diameter
errors on paper were 0.002258 and 0.004120 pt or less respectively from
export quantization. Checked both axes, A3 dimensions and scale bars.
These drawing checks have no effect on the exact source comparisons.
Sheet 09 uses one zero bin per source and a separate mask-difference map.
