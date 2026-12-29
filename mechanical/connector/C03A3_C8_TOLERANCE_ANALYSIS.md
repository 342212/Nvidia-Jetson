# C03-A3 · C8 support and mating analysis

**8.53 mm is outside the documented support recommendation.** The supplied
evidence cannot confirm electrical contact, permissible compression or
absolute separation limits at this point. C8 remains the preferred *study*
case because P3737 uses the tall carrier half and provides 3 mm more
nominal separation. No configuration is selected.

## Dimensional chain

All values in mm. Datum zero is the facing surface of the carrier PCB.
D is the height of the opposing module PCB surface. The sales drawings
A4/A7 sheet 2 and Molex 2028280001-AS A3 p23 Fig 15 establish nominal
classes. For the conditional 2.50 module contribution, D₀ = 2.50 + Hcarrier.
The free component profile includes features that interpenetrate on
mating. Summing free heights would overstate D₀.

AS §2.7 p9 recommends direct board standoff length D₀ ±0.15. Orin's
standoff stops at the stiffener. Compare the *effective* rigid height
B + S to that band as an engineering screen. Do not compare S alone.
NVIDIA DG-10653-001 v1.81 §3.3 pp11–12 also uses ±0.15 in its examples.
DG §3.2 p10 Figs 3-3/4 illustrate ±0.20. Keep those interpretations
separate. Neither supplies an absolute electrical travel limit.

- B = 4.00 ±0.20, installed bottom stack using the DG example. Count
  the ±0.10 cover (DS-10662-001 v1.81 p54 Fig 7-3) and ±0.10 DG
  attachment variation once. This does not bound J3 joint collapse.
- S = nominal spacer or washer stack ±0.13 (DG Tables 3-1/2).
  Facing-surface separation excludes board thickness. P3737 stack
  607-13737-1000-A05 sheet 1 gives carrier 1.57 ±0.15 (1.42–1.72)
  under its drawing conditions. Include actual local board thickness
  in rear-datum restraints, fastener and tooling chains as applicable.
  AS §2.9 Fig 6 gives mating board thickness + 4 for a projecting guide
  thread. Its 4 mm pre-mate illustration is unrelated to wipe. The
  through-module fastener stack needs its own drawing.
- Actual local demand = B + S + δmount + δclamp + δbow(x,y) +
  δtilt(x,y) + δthermal. Connector closure error is this demand minus
  (D₀ + δpart + δseat,module + δseat,carrier). Bound only independent
  contributions, excluding terms already included in a vendor stack
  tolerance. Part variation, coplanarity, solder collapse, support
  tilt, loaded deflection and expansion have no verified joint bounds.
  For each additional signed interval add its lower and upper endpoints
  respectively, reversing endpoints for subtractions. No distributions
  justify statistical cancellation.

## Arithmetic endpoints

| Quantity | C8 | C5 |
| --- | ---: | ---: |
| Carrier half and conditional mate | 203456-0003 + 204843-0001 | 204843-0001 twice |
| D₀ | 8.00 | 5.00 |
| Recommended equivalent support band | 7.85–8.15 | 4.85–5.15 |
| DG illustration | 7.80–8.20 | 4.80–5.20 |
| S | 4.07–4.33 | 1.07–1.33 |
| Nominal B + S | 8.20 | 5.20 |
| B low, S low / high | 7.87 / 8.13 | 4.87 / 5.13 |
| B high, S low / high | 8.27 / 8.53 | 5.27 / 5.53 |
| Signed margins to recommended lower / upper limits | +0.02 / −0.38 | +0.02 / −0.38 |
| Margins to illustrated limits | +0.07 / −0.33 | +0.07 / −0.33 |
| Bare plate gap at D₀ | 3.80–4.20 | 0.80–1.20 |
| Bare gap with ±0.15 spacing | 3.65–4.35 | 0.65–1.35 |
| Bare gap with ±0.20 spacing | 3.60–4.40 | 0.60–1.40 |

A spacer nominal s would need s ≥ D₀ − 0.15 − 4.00 + 0.20 + 0.13
and s ≤ D₀ + 0.15 − 4.00 − 0.20 − 0.13. C8 requires both ≥4.18
and ≤3.82. C5 requires both ≥1.18 and ≤0.82. No fixed nominal works
over the stated independent tolerances. Even the bottom stack alone
has a wider spread than the recommended band. Investigate a controlled
tighter stack or measured matching, with separate load and strain review.
A nominal spacer shift alone cannot guarantee fit.

## Engagement and clearance

DG's offsets from ideal are −0.13, +0.13, +0.27, +0.53 for each case.
Its nominal 1.50 sweep less 0.53 gives 0.97 remaining in the example.
This is an overlap proxy. No guaranteed wipe, contact force, minimum
electrical engagement, end stop or overtravel allowance is given.
Against an independently varied connector height the two sensitivity
intervals for B + S − Dconnector are −0.28…+0.68 and −0.33…+0.73.
A short support can bend a board and an excessive gap can interrupt
contact. Their actual response needs stiffness and travel information.
Never use the AS p25 X/Y rigid offset as axial compliance.

For each position the residual gap is Dlocal minus the opposing projection,
installed feature height and required clearance. Check the minimum over
the swept insertion and service envelope under load. C8's larger nominal
gap cannot authorize any component height. DG p10 forbids components
under the module for C5. C5 would replace the reference carrier half
and require a separate support and enclosure study. Common land geometry
does not make it a drop-in replacement.

## Support locations and hardware

A05 MEC14–17 give a candidate 79 × 92 axis rectangle. J3 is centered
laterally and 25.565 above the rectangle center (C03-A2). With the
64.70 × 22.00 nominal envelope, lateral corner offset is 7.15. The
nearest vertical offsets are 9.435 and 31.435. Euclidean nearest-axis
distances are 11.838 at both upper corners and 32.238 at both lower
corners. The latter exceed the AS §2.6 recommendation by 2.238.
This is a rectangular-envelope check on those four axes only.
The stabilizing role of nearby hardware cannot be assumed. Independently
verify the underside fixture under §2.8, including mating force.

Concept 600-13737-0000-500 K sheet 37 shows 155-1235-000 at MEC14–17.
The ASCII package and Valor component properties instead reference
155-1132-000 with an M2 description. No MEC14–17 population entries
were found in the supplied BOM. MEC21–23 are separate M2.5 hardware
(row 1455). A plated hole is not a thread specification. Require the
controlled assembly and hardware crosswalk. DG §3.4 p13 specifies four
M3 screws at 4.5 in-lbf. TDG-10943-001 v1.3 §3.2.1 pp14–15 requires
straight entry through the cooler and module to stiffener-contacting
supports, with two diagonal tightening cycles and full torque last.
Do not derive preload from torque alone or support the module on J3.

## Reproduction

Run `python3 scripts/verification/check_connector_mechanical_stack.py --check`
from the root. Without the flag it prints [the result](../../validation/C03A3_stack_results.json)
in integer micrometres. It reads the historical C03-A dimension register
and checks the DG cases against AS A3. Null fields mean unavailable
limits. The endpoint tests cover both original tables, the proximity
screen and synthetic equality and rejection cases. No physical testing.
