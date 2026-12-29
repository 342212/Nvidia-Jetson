# C03-B · Isolated lands, positive regions and routed copper

**REFERENCE GEOMETRY · NOT PRODUCTION QUALIFIED · NOT FOR MANUFACTURING**

## Isolated lands

For every site retain round Ø0.500 mm copper and paste separately.
456 mask openings are Ø0.600 and 243 are Ø0.550. Positive mask geometry
denotes **removed material**. Radial expansions (opening − land)/2 are
0.050 and 0.025 respectively. Paste expansion is zero. Match the exact
NV layer and both export memberships. No signal-based aperture rule.

Every unordered pair (243,951, including diagonals) was checked with
integer squared center distances. For each radius sum, minimize distance
before subtracting the sum. See [minima and ties](../../validation/C03B_clearance_results.csv).
No overlaps, coincidences, grid errors or unexpected sites. All ties
are retained privately. Within a closed 2 mm radius each site has
4–10 other centers. Counts by neighborhood size 4/6/7/9/10 are
8/70/66/270/285 sites. Horizontal adjacent counts are 611 at 0.90 and
77 at 1.30. The 634 same-column row intervals have 1.50 absolute Y step
and equal counts of +0.20 and −0.20 X offsets. In H the extreme center
spans are 60.60 × 15.00, bounding center (0, 0.20), while the arithmetic
centroid is approximately (0.325179, 0.20). The differing means reflect
the actual interval distribution.

## Board artwork

Use the original A05 l1_top RS-274X image, including flashes, line strokes
and positive regions, clipped to the 64.70 × 22.00 nominal J3 envelope.
No clear primitive intersects that window. The private WKB stores this
polygonized union in H millimeters. Rendering uses a separate path
simplified at 0.001 mm, never the measurement input. No design nets,
copied traces or planes are present in the isolated model.

| Measurement | Isolated | Reference artwork |
| --- | ---: | ---: |
| Copper inside envelope, mm² | 137.24833 | ≈904.108 including nearby copper |
| J3 mask openings, mm² | 186.66362 | 186.66362 |
| J3 paste openings, mm² | 137.24833 | 137.24833 from paste records |
| Copper inside J3 openings, mm² | 137.24833 | ≈149.046 |
| Fraction of opening area occupied | 73.527% | ≈79.848% |
| Mean mask / copper share of exposed perimeter | 0 / 100% | ≈37.623 / 62.377% |

For each pad, intersect the copper union with its mask disk. Divide the
length of aperture edge over copper by the perimeter of the intersection
to estimate mask-defined boundary share. The remainder is copper-defined.
Average those fractions per pad. The separate aperture-edge fraction
uses the full aperture circumference as denominator. In the isolated
model coverage is 69.444% or 82.645% by aperture size. A copper path
shared across neighboring centers means zero intervening copper gap,
even when separate mask openings keep the exposed areas apart.

The full artwork reproduces the same 235 reduced sites with full edge
coverage as the C03-A3 region test. Eight reduced and 134 larger sites
show partial edge coverage, and 322 larger sites show none. C03-A3 found
31 partially covered larger sites with regions alone. Including strokes
and flashes accounts for the different measurement scope. No universal
NSMD or SMD classification follows. Review actual copper against
Molex A7 sheet 2 and AS A3 §§2.1, 2.3 before any production use.

Gerbonara decodes the artwork and Shapely evaluates polygon booleans.
Doubling arc segments per quadrant from 64 to 128 moved exposed area
from 149.03529 to 149.04644 mm² and total window copper from 904.11141
to 904.10763 mm². The full count and 0.300 exposed minimum were stable.
This is a convergence check. No physical uncertainty bound follows.
It excludes hole finishing, via fill, etch bias and physical registration.

## Circular stencil example

With d = 0.500 mm, πd²/4 = 0.19634954 mm² for each copper flash and
paste aperture. Vertical wall area = πdt and area ratio = d/(4t).
For exact 5 mil (0.127 mm) these are 0.19949113 mm² and 0.984252.
For the rounded 0.130 mm label they are 0.20420352 mm² and 0.961538.
The AS A3 p15 examples establish neither the A05 stencil thickness
nor a process choice. Retain [assembly constraints](C03-A3_MECHANICAL_REVIEW.md).

## Controlled separation of the three models

Model A uses only the mathematical flash disks. Model B is the union
of positive G36/G37 regions alone, approximately 730.693 mm² in the
window. Model C includes all positive regions, flashes and stroked lines.
Board and region polygons are separate private WKB files. A window island
indicates geometric continuity within this crop only. It does not assert
electrical connectivity elsewhere or account for drilled material.

| Aperture edge on copper | Full | Partial | None |
| --- | ---: | ---: | ---: |
| A · separate lands | 0 | 0 | 699 |
| B · positive regions | 235 | 39 | 425 |
| Control · B plus flashes | 235 | 39 | 425 |
| C · complete artwork | 235 | 142 | 322 |

A3 sampled 360 angular points per aperture. C03-B separately checks
whether the polygonized edge is contained in the regions, intersects
them along a positive length, or has zero covered length. All 699
classifications agree with the A3 samples. The flash control preserves
each classification. Adding strokes changes 103 larger sites from none
to partial, leaving 31 larger and 8 smaller partials unchanged. Thus
39 and 142 describe nested sets. Neither is an area fraction. The
private model_comparison.csv contains the paired results, region area
fractions and window island IDs. The exposed.csv table records
the union area and boundary measurements. A copper-defined perimeter
does not imply a bare aperture. Even an isolated disk exposes its full
copper area inside a larger opening.
