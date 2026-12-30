# C04-B1 | Mounting evidence and interference

## Correction 1 · A05 drill interpretation

**High severity.** C04-A Mechanical uncertainty correctly identifies the
MEC14–17 padstack but its plated-hole description alone is incomplete.
Retain that report, the original FCStd and axes. Supersede any finished
hole interpretation with **coincident conflicting drill records, unresolved**.
See drills.py and private drills.json. No diameter or fastener is released.

| Location or source | Independent evidence | Limit |
|---|---|---|
| M to B, mm | (1.5,−4.25) → MEC17 (0,0), (80.5,−4.25) → MEC14 (79,0), (1.5,87.75) → MEC15 (0,92), (80.5,87.75) → MEC16 (79,92) | Axis convention only |
| NVIDIA DS-10662-001 v1.81 pp54–56 Figs 7-2 to 7-5 | 4 × Ø3.50 ±0.20, 4 mm from nominal edges. Notch 39.50 across and 20.44 from upper row vs A05 20.435 | No installed seat tolerance inferred |
| P3701 SKU0 | All four axial lines have minimum radius 1.75 to closed bodies. Ø3.5 through bottom cover Z −4.11…−0.11 and PCB 0…1.57. Ø3.7 TTP Z 5.28…11.18 | No coaxial cones or thread proof here. Partial R3.125 faces on two lower stations do not establish repeated counterbores, head seats or countersinks |
| A05 Allegro + ODB++ drill + NC | Each MEC14–17 PTH_500C275P_005TOL has a coincident MEC25 NTH_600P. NC 1–10 T10 Ø2.75 ±0.05 plated AND T22 Ø6 ±0.08 non-plated at all four sites | A full Ø6 cut would remove the smaller barrel. Cannot infer effective operation, variant or final plating from tool order |
| Concept K sheet 37, assembly drawing and BOM | 155-1235-000 vs Allegro M2 155-1132-000. MEC25 references A02 mounting holes. Assembly locates MEC14–17. BOM confirms neither set, MEC21–23 M2.5 are separate | No as-built population or revision decision |
| NVIDIA DG-10653-001 v1.81 §3.4 p13 and TDG-10943-001 v1.3 §3.2.1 pp14–15 | Four top M3 positions, through cooling hardware, TTP and stiffener into supports bearing on stiffener | A top thread can differ from a carrier attachment. Even 2.80 cannot be assumed to clear nominal Ø3. No selected length, engagement, torque or preload |

Resolve with the released P3737 A05 606 fabrication drawing, hole table,
MEC25 applicability and NC disposition, 155-1132-000 and 155-1235-000
dimensioned assembly sections and populated BOM/ECO. Require commercial
64GB module mounting GD&T, hole sections, support bearing faces, thread
and attachment specification, cooling stack, tool access and load limits.

## Geometric scope

The fixed construction plane contains the whole module XY projection.
At d=7.85 all 19 solid boxes clear it. Exact BRep distances to the bounded
plane agree within 0.00001 mm. Minimum solid clearance is 3.073008 mm at
the connector and the bottom cover is 3.74 above the plane. The nearest
of ten open surfaces is 2.74 above it. Increasing d through 8.53 adds
0.68 to each distance, taking the thermal face from 19.03 to 19.71.
Only parallel translation is proven. No modeled carrier mate, supports,
cooler or opposing population. No usable component clearance follows.

Of 171 internal solid pairs, 58 required Boolean checks after optimal
box filtering at 0.000001 mm. Thirteen returned positive volume, including
2667.213085 mm³ shared by T234-LIDLESS and TA990SA-A1_1. Three plate to
155-0532-000 internal screw Booleans failed in FreeCAD and OCCT retries.
A fourth returned zero. Strict inside tests located points over 0.031 mm
from both boundaries on **all four** pairs. Count at least 17 geometric
overlaps. Four thread-region volumes are unreliable. These internal screws
are away from the mounting axes. The simplified solids cannot be used for
mass summation or physical clash signoff. No inference of as-built defects.

For a provisional 64.70 × 22.00 envelope centered at J3 (Molex
2034560003 PSD A7 sheets 1–2), nearest mounting-axis distances at
upper/lower corners are 11.838/32.238 mm. Two exceed the 30 mm guidance
in AS 2028280001 A3 §§2.6–2.8 pp8–9 by 2.238 mm. Confirm real corners,
support reactions on both sides, fixture, thermal loading and deflection.
No holes or keepouts generated.
