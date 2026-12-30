# C04-B1 | Independent mechanical review · REV-A

Scope is P3701 SKU0 simplified STEP (2023-01-31) against P3737 A05. No claim of
as-built tolerances or applicability to the commercial production module.
See the private xcaf.json, fit.json and the verification scripts under
scripts/verification/c04b1. Run unoptimized Python with assertions enabled.

## Model integrity

OCCT STEPCAF/XCAF resolved 21 product uses from the free root, excluding
translator-created SOLID, SHELL and COMPOUND partitions. All local matrices
match the independent FreeCAD/STEP record by parent, child and transform,
including repeated parts (maximum element difference 0). These readers share
a kernel. XCAF gives a valid compound with 19 solids, 33 shells, 2,021 faces
and 3,540 vertices. Of 5,531 unique topological edges, 88 are degenerate,
leaving 5,443 in CadQuery's edge list. No geometry loss. Face inventory is
914 planar, 719 cylindrical, 98 conical, 34 spherical, 12 toroidal, 48
extruded and 196 B-spline. Both heatpipes have three shells each, accounting
for four extra closed shells. Ten free open shells comprise two four-face
envelopes and eight axial surface sets. Treat them as reference surfaces
of uncertain intent. Derived axes, pad disks and planes are construction aids.

The nominal PCB faces at M Z 0 and 1.57 mm establish the reference. From
the −4.11 cover face to the +11.18 thermal face is 15.29 mm. Closed solids
extend to about −4.776992 at the connector (15.956992 span). The open
connector wrapper reaches −5.11, giving 87 × 100 × 16.29 mm overall.
Thus the outer span includes 0.333008 mm beyond the modeled solid. Neither
that excess nor the simplified solid depth defines a seating allowance.
Sub-micron kernel bounding slack is retained in the machine record.

## Independent registration

Intersect vertical PCB and cover bore centers, excluding small arcs such as
corner fillets. Take the largest complete rectangle, order by increasing Y
then X and match to Allegro PACKAGE origins (cross-checked against ODB++
top CMP from the same design). The 79 × 92 mm pattern has rank two.
For all 24 permutations optimize centered dot and cross sums with atan2
in SO(2), then repeat after X reversal as a diagnostic. Four assignments
fit to numerical precision. Two are improper. An X reversal retains the
centerline witness and would require flipping Z for a physical rotation.
The presumed PCB faces and directed axes are essential constraints.

Holding out both end recesses (opposed planar flanks) and the STEP occurrence
selects 0° over 180° (51.125 mm origin error). The selected M → B translation
is (−1.500, +4.250, d) mm, with zero XY and yaw change vs C04-A. Each
MEC17/14/15/16 error, RMS, maximum and each leave-one-out error is zero
at 0.0000001 mm center resolution. S minus J3 is (0, −0.005) mm.
The flank estimate independently gives −0.004999993 mm Y. The solid box
center instead gives +0.945 mm. Including S without refitting gives
0.002236068 mm five-point RMS and 0.005 mm maximum. This is a datum
discrepancy with no supplier acceptance criterion. Z, actual tilt and
mating feature correspondence remain unobserved.

For 16 separate ±0.001 mm single carrier coordinate perturbations,
maximal changes were 0.000179233° yaw, 0.000401632 mm translation norm
and 0.000329957 mm recess prediction. These are numerical sensitivities
only. A common carrier shift transfers one for one without changing RMS.
