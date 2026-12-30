# C04-A · Provisional reference registration

[Frame matrices](../../validation/C04A_coordinate_frames.json) use millimeters,
column vectors and right-handed 3D axes. View from +Z toward the XY plane,
+X right, +Y up. In a mating-face view of S, look from local +Z toward
the module PCB. This document reserves **M** for the source STEP. The
proposed local M of the earlier [handoff](../architecture/connector/C04_MECHANICAL_INTERFACE_CONTRACT.md)
is named F here.

| Frame | Origin and axes | Relationship and evidence required |
| --- | --- | --- |
| M | STEP root. PCB underside at Z0. +X across width, +Y toward connector, +Z toward thermal face. | Simplified model only. Need production revision. |
| H | KiCad front view at J3, X right and Y down. | 2D only. Lift to F with (x,−y,0). No reflection of a solid. |
| F | J3 pivot on the carrier facing surface, axes parallel to B. | C03-D. Bounds midpoint is at (0,−0.200,0). Retain pivot. |
| B | P3737 MEC17 at Z0. X to MEC14, Y to MEC15, Z toward module. | Proposed finished board plane. Confirm surface stack. |
| C | Engineering proxy at F with identical axes. | Require Molex installed datum and ball collapse. No supplier transform. |
| S | Projected notch on the PCB underside, model occurrence axes +X,−Y,−Z relative to M. | Need true terminal map, mate and seating limits. |
| T | Hole rectangle center projected to upper face, axes parallel to M. | Z 11.18, model only. Need controlled thermal drawing and load. |
| A | Adopt B for the inspection scene. | Enclosure and production mounting datum unassigned. |

## Fit and independent checks

Re-read the top component positions from the hash-checked A05 ODB++.
In ascending STEP X then Y the holes correspond to MEC17, 15, 14, 16.
2D orthogonal Procrustes with a determinant-corrected Kabsch SVD solves
for yaw and lateral shift. A separate first-three-axis fit predicts
the fourth within 1.5 × 10⁻¹⁴ mm. The four-axis max and RMS are zero
at source precision. The normal of the module underside is −Z. Oppose
it to carrier +Z without flipping the part. Parallel faces constrain
roll and pitch by convention only. No axial landmark pair exists.

For T(destination ← source), use last row [0 0 0 1]. The following
translations have identity rotation except the S occurrence, whose
rotation is diag(1,−1,−1), a proper half turn about X.

| Destination ← source | Translation mm |
| --- | --- |
| B ← M | (−1.500, +4.250, d) |
| F ← M | (−41.000, −67.315, d) |
| B ← F | (39.500, 71.565, 0) |
| M ← S | (41.000, 67.310, 0) |
| M ← T | (41.000, 41.750, 11.180) |

The projection of S misses J3 by **(0, −0.005) mm**. This held-out
point gives five-landmark max 0.005 and RMS 0.002236 mm without refitting.
The two end recesses independently establish the centerline direction
within the same STEP. The occurrence placement and recess midpoint
agree within 0.000001 mm (model extraction resolution). Drawing
reference offsets 39.50 and 20.44 in DS v1.81 Fig 7-4 agree at their
printed precision. No applied correction or physical uncertainty bound
follows. Treat terminal-to-notch error, true position, assembly variation
and model revision as unbounded until controlled.

A half turn also fits the unlabeled axes but misses J3 by 51.125 mm.
Quarter turns miss the axes by 9.192388 mm RMS. The unequal axis spans
limit a proper in-plane symmetry to 0° or 180°. The connector side
selects **0° uniquely for this reference**. Keep the
[carrier orientation](C03-D_ORIENTATION_PROOF.md) and DG v1.81 Fig 3-2
view distinction. Module terminal identities cannot be recovered from
the simplified solid. Never use the 12 carrier checks to assert a
supplier terminal mapping.

Each matrix and its inverse are tested for proper rotation, identity,
length invariance and point round trips. The absolute numerical threshold
10⁻¹⁰ accommodates double precision operations on roughly 100 mm inputs
with ample headroom over observed roundoff. It is unrelated to mechanical
tolerances. See [results](../../validation/C04A_registration_results.json).
X, Y and yaw are provisional, tilt remains unmeasured and **d** is free.
