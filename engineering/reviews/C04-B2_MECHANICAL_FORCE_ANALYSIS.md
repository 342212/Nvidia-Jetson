# C04-B2 · Force, support and engagement

## What the product specification establishes

Molex Mirror Mezz PS A2 p4 §5.2. Assume 699 engaged positions and
that the full-connector measured force is normalized by pin count.
Confirm the manufacturer's averaging convention, engaged count and
applicability with the installed pair.

| Item | Controlled condition | Conditional result |
|---|---|---|
| 6, EIA-364-13 | 25 ±6 mm/min axial, average mating ≤0.35 N/pin | Average mating ≤244.650 N |
| 6, EIA-364-13 | Same speed, average unmating ≥0.045 N/pin | Average unmating ≥31.455 N |
| 10, EIA-364-04 | Nominal deflection, 25.4 ±0.20 mm/min | Contact normal force ≥0.2 N per pin only |

The withdrawal floor is no removal-force ceiling, retention-under-load
rating or latch specification. Neither average bounds the instantaneous
insertion peak. Local contact normals need directions and a contact model.
Do not add them as external axial load. No clamp force, continuous preload,
screw torque or travel follows. Keep the AS p16 placement nozzle guidance
separate from mating.

PS items 7–9 require change from initial ≤10 mΩ for durability (up to
100 cycles at ≤10/min), random vibration (20–500 Hz, 3.1 g, 15 min,
3 axes) and shock (30 g half sine, 11 ms, ±X/Y/Z, 18 total). Vibration
and shock each require interruptions <10 ns. The 115 °C precondition,
240 h life test, 500 thermal cycles and humidity exposures are separate
tests. See [the ledger](../../validation/C04B2_manufacturer_requirements.csv).

## Conditional fixture load distribution

Use a downward force F at (x,y) in carrier B with four ideal vertical
supports on the 79 × 92 rectangle. Ignoring all other loads, take
a=x/79, b=y/92. Force and moment equilibrium allow reactions in
MEC17,14,15,16 order of F × (1−a−b+q, a−q, b−q, q). Nonnegative
supports give max(0,a+b−1) ≤ q ≤ min(a,b). No stiffness data resolve q.
Use q=ab as one separable example and both extremes in the CSV. Removal
load magnitudes require reversed restraints. A loose lower support cannot
supply tension.

The native inspection copy yielded the J3 frame, support axes and 699
disk centers. The independently transformed KiCad coordinates agree on
their centroid. At the conditional mating ceiling the sensitivity is

| Assumed resultant, mm | Upper pair N | Lower pair N | Mx / My about rectangle center, N·m |
|---|---:|---:|---:|
| J3 (39.500, 71.565) | 190.308 | 54.342 | −6.25448 / 0 |
| Land limits midpoint (39.500, 71.365) | 189.777 | 54.873 | −6.20555 / 0 |
| Equal site load (39.825179, 71.365) | 189.777 | 54.873 | −6.20555 / +0.079555 |

At J3 each upper reaction could range from 67.983 to 122.325 N, with
the opposite corner reactions coupled. Equal division by four would
miss the eccentric moment. No actual pressure center has been measured.
The 100 and 200 N rows are independent linear sensitivity loads.

AS A3 §§2.6–2.8 pp8–9 advises supports within 30 mm of each corner,
including backing at mating. Two preliminary distances are 32.238 mm.
Assess local reinforcement and bottom tooling under the load instead of
relying on remote posts. Obtain laminate orthotropic stiffness, copper
distribution, span and boundary compliance, post heights, bearing areas,
warpage, material limits, joint stiffness, strain limits and the force
versus stroke curve before predicting bending or contact retention.
Validate with fixture displacement, load and strain measurements. This
is rigid statics only. The A05 coincident PTH/NTH conflict precludes
using the axes as proven physical constraints.

## Alignment and Z

AS A3 p24 Fig 16 shows X 1.0 (0.7 minimum), Y 1.2 (1.0 minimum) mm
capture details. Do not combine capture limits with installed offsets.
AS p25 Fig 17 specifies ±0.15 mm lateral rigid offset in X and Y.
The C04-B1 −0.005 mm Y residual compares provisional references. No
supplier terminal frame establishes a residual tolerance budget.
DG-10653-001 v1.81 §3.4 p13 calls for smooth parallel insertion and
fixture alignment within ±2° with freedom to converge. This is tighter
than AS p14 ±3°. Preserve grip access, remove the four screws first and
limit gradual removal rocking to ±3° under the DG procedure. No
installed tilt allowance inferred.

**The fixed-height screen still fails.** PS A2 supplies no limit that
changes [C04-B1](C04-B1_TOLERANCE_ANALYSIS.md). AS §2.7 concerns direct
supports. The conditional 8.00 class gives a 7.85–8.15 comparison.
DG Table 3-1 effective bottom stack plus example spacer spans
7.87–8.53 around 8.20. The margins are +0.02 and −0.38. Even a perfect
spacer requires ≥4.05 and ≤3.95. At ±0.13 it requires ≥4.18 and ≤3.82.
A centered stack needs total half-width ≤0.15, a reduction of ≥0.18
from the example before including additional error. The example 1.50
sweep minus 0.53 leaves 0.97 as arithmetic only. Guaranteed electrical
wipe, compression, axial overtravel, effective mated variation, loaded
deflection, coplanarity and solder collapse remain unbounded here.
Do not count any presumed elastic compensation.
