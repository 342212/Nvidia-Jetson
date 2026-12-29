# C03-A3 · Solderable area and print process

**Keep both aperture populations in a reference comparison. Do not
transfer them as a production rule.** A pad flash is only one contributor
to finished copper. The combined artwork raises an NSMD discrepancy.

## Registration and opening size

Molex 2048430001 PSD A4 and 2034560003 PSD A7, sheet 2 Detail A,
specify 699 non-solder-mask-defined sites. Round land Ø0.50 ±0.05 mm,
true position Ø0.05 to C | B | A, mask aperture Ø0.60 ±0.05 mm.
These direct callouts control over title-block tolerances.
2028280001-AS A3 §§2.1 and 2.3 pp5,7 recommends NSMD for joint strength
and requires the position control. A diametrical position zone is not
a ±0.05 linear tolerance or an independent mask registration allowance.

A05 uses a single PSM_BGA_050C_060SM_050PM padstack, nominal round
Ø0.500 top and paste flashes and generic Ø0.600 mask. The two populations
in NV_SOLDERMASK_TOP also occur at the same sites in Valor smt and
masktop Gerber. Thus a layer-specific definition exists before final
artwork export. The files do not document who chose it or why.

| Diameter, mm | Count | Radial excess over isolated Ø0.500 flash | Headroom to lower diameter limit |
| --- | ---: | ---: | ---: |
| 0.600 | 456 | 0.050 | 0.050 |
| 0.550 | 243 | 0.025 | 0.000 |

For isolated circles, minimum radial clearance = (minimum actual opening
− maximum actual copper diameter)/2 − relative center error. At the two
drawing extremes Ø0.550 over Ø0.550 there is zero margin even before
misregistration. A Ø0.550 artwork target cannot absorb negative opening
variation without compensation. Do not center a ±0.05 tolerance anew on
that target. The expression also cannot characterize copper merged into
a plane. Require actual etched and developed limits and registration data.

## Local evidence

The private analysis joins the retained C03-A2 ledger to nearby positive
features in A05 Valor step cad. It retains the original coordinates.
The [aggregate table](../../validation/C03A3_land_pattern_assessment.csv)
and private neighborhood and region files distinguish these populations.

| Measure | Ø0.550 | Ø0.600 |
| --- | ---: | ---: |
| Ground / VCC_SRC / VDD_5V / remaining nets | 194 / 39 / 10 / 0 | 52 / 0 / 0 / 404 |
| Outermost rows A and L | 18 | 104 |
| First or last ten columns | 61 | 143 |
| Center inside untagged positive top surface | 243 | 20 |
| Entire nominal opening covered by a surface | 235 | 0 |
| Positive Gerber regions at some but fewer than 360 edge samples | 8 | 31 |
| Centered top to L2 laser hit | 135 | 157 |
| Laser center inside radius 0.250 | 239 | 249 |
| At least one off-center laser hit within 0.750 | 119 | 218 |
| Mean positive line length within radius 0.750, mm | 0.147 | 0.753 |

- Reduced sites span all 11 rows and 54 columns. They include every
  contact on the two named supply nets and 194 of 246 ground connections.
  Ground alone does not predict them. The location counts do not indicate
  a simple end-column rule.
- For each untagged positive ODB top region, test center inclusion using
  contour parity including holes. At included centers compare distance to
  the closest segment or circular arc with mask radius. Repeat inclusion
  with 2° and 0.5° arc subdivisions. The same 235 sites have positive
  radial surplus (smallest 0.004 mm). Independently test l1_top G36/G37
  positive regions at one-degree steps on each mask edge with 0.5° arc
  tessellation. All 360 samples hit on exactly those 235 sites. The
  other eight reduced sites have partial edge coverage. This check
  excludes flashes and line strokes from the region test and does not
  predict plating, via fill or physical mask alignment.
- For those 235 openings the nominal artwork exposes copper up to the
  mask edge around the circumference. That behavior conflicts with a
  simple isolated NSMD assumption even though both mask diameters fall
  within drawing limits. Review other sites individually, including
  the 31 larger apertures with partial region coverage. A trace joining
  a land and a broad pour have different effects. No blanket NSMD pass.
- Matched 4,628 top-to-L2 drill centers to NC T01 (Ø0.100). Adjacent
  and centered counts overlap. In-pad hits require fill, cap, planarization
  and paste-loss review. They do not uniquely identify either population.
  Routing metric sums clipped straight line centerlines within an equal
  radius at each site, excluding arcs, regions and flashes. At 0.450
  radius 0 versus 125 sites contain line length. This measures local
  routing only. It cannot prove the design rationale.
- Pairwise nominal J3 web = center distance minus both mask radii.
  Minimum 0.300 for large/large, 0.325 mixed and 0.350 small/small.
  Uniform Ø0.600 would still give 0.300 minimum among J3 sites.
  No evidence establishes a required local web change. Check actual
  tolerances, off-array neighbors and fabricator minimums separately.

A separately authorized private KiCad inspection should represent both
diameters per pad and identify the copper context separately. A standalone
footprint cannot reproduce board pours or vias. For production require
a supplier disposition on the A05 NSMD discrepancy, a documented copper
and mask process window, via construction and assembler validation.
Do not automatically copy either the override or a uniform replacement.

## Stencil and volume

AS A3 §3.1 p15 image table gives a 5 mil stencil labeled 0.13 mm.
Exact 5 mil converts to 0.127 mm. Retain both interpretations until
ordered thickness and tolerance are confirmed. For vertical walls and
aperture area A, perimeter P, thickness t, area ratio = A/(P t) and
ideal cavity volume = A t. For circles A = πd²/4, P = πd. For square
side a and corner radius r, A = a² − (4 − π)r² and P = 4(a − 2r) + 2πr.

| Stencil example | A mm² | Ratio at 0.130 / 0.127 | Volume mm³ at 0.130 / 0.127 |
| --- | ---: | ---: | ---: |
| Nominal round Ø0.50 | 0.19635 | 0.962 / 0.984 | 0.02553 / 0.02494 |
| Bridging correction round Ø0.40 | 0.12566 | 0.769 / 0.787 | 0.01634 / 0.01596 |
| Open correction 0.55 square, four R0.05 | 0.30035 | 1.093 / 1.119 | 0.03905 / 0.03814 |

A05 nominal paste agrees with the default example. No A05 stencil
thickness, aperture finish, transfer efficiency or measured deposit
is established. The 699 nominal cavities would total 17.84 mm³ at
0.130 mm. This is an ideal void volume. The smaller circle reduces
area by 36%, the rounded square increases it by about 53%. The table
applies changes locally at ends (ten columns per end in the example)
or center according to CTE and bridging/open defects. No paste change
follows from the mask populations. Do not confuse a square paste
correction with the Ø0.550 mask.

AS §3.7 p19 gives an inverted-reflow mass/area screen. On nominal isolated
lands only, 699 × π × 0.25² = 137.248 mm² and the threshold mass is
30 × 137.248 / 645.16 = 6.382 g. Actual mass and applicable wettable
area are unverified. No unsupported inverted reflow approval. See the
[process review](../../engineering/reviews/C03-A3_MECHANICAL_REVIEW.md).
