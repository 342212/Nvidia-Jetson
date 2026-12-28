# C03-A · Preliminary support and mating stack

**No mechanical release.** Units are mm unless noted. Calculations are
for the two NVIDIA guide examples, with independent worst-case endpoints.
See [mating options](figures/01-mating.svg), [support chain](figures/03-stack.svg)
and [source dimensions](C03A_DIMENSION_REGISTER.csv). All separation
measurements are between facing PCB surfaces. Set the carrier surface
at Z = 0 and the module PCB underside at Z = D. No carrier thickness
is included. This coordinate frame is independent of the STEP origin.

## Independent bounds

NVIDIA DG 1.81 Figs 3-3/4 give ±0.2. Section 3.3 uses ±0.15 in the
worked examples. These are separate interpretations of the same spacing.
Do not add them or silently choose one. B = 4.00 ±0.20 is the installed
bottom stack below the module PCB in the DG example. DG describes
±0.10 plate and ±0.10 solder variation. DS Fig 7-3 gives bottom cover
4.00 ±0.10. Count each contribution once.

| Quantity | C5 short | C8 tall |
| --- | ---: | ---: |
| Nominal D₀ from interface contributions | 2.50 + 2.50 = 5.00 | 2.50 + 5.50 = 8.00 |
| D from DG p10 illustration | 4.80…5.20 | 7.80…8.20 |
| D from DG §3.3 example | 4.85…5.15 | 7.85…8.15 |
| Bare plate gap D₀ − B at nominal separation | 0.80…1.20 | 3.80…4.20 |
| Gap D − B using p10 independent bounds | 0.60…1.40 | 3.60…4.40 |
| Gap D − B using §3.3 independent bounds | 0.65…1.35 | 3.65…4.35 |
| Example spacer S including ±0.13 | 1.07…1.33 | 4.07…4.33 |
| Support demand Dₛ = B + S, rigid planes | 4.87…5.53 | 7.87…8.53 |

Gap is calculated as [Dmin − Bmax, Dmax − Bmin] away from local
projections. The independent connector and support bounds describe
competing constraints. A bolted assembly cannot independently realize
both separations. A gap alone never determines a component height.

## Engagement and sensitivity

For either option the four combinations of B low/high crossed with
S low/high give Dₛ − D₀ = −0.13, +0.13, +0.27, +0.53 respectively.
These reproduce DG Tables 3-1 and 3-2. Short support can cause warpage.
The example margin to the −0.15 condition is 0.02. At maximum positive
offset the example remaining contact sweep is 1.50 − 0.53 = 0.97.
No minimum permitted sweep or allowable compression has been established.

For an independent free connector spacing D꜀, mismatch Δ = B + S − D꜀.
The combined worst-case interval is [−0.28, +0.68] using ±0.15,
or [−0.33, +0.73] using ±0.20. This is a sensitivity calculation,
not travel allowed by Molex. Positive mismatch can reduce engagement.
The support maximum exceeds both illustrated upper limits. Neither
option demonstrates worst-case fit. Obtain contact-force, sweep,
seating and compliance criteria before adjudicating the stack.

Use Dlocal = B + S + δsupport + δbow + δtilt at the connector, with
signed errors for additional hardware, loaded deflection and nonparallelism.
Minimum component clearance is min over the applicable XY region of
Dlocal − module projection − installed carrier feature height − required
clearance. Include assembly tolerances, thermal expansion and load. The
extrema of these terms, local projection maps, mating tolerances, PCB
thickness, washer and screw engagement, preload and permitted strain
remain unknown. **C5 prohibits components beneath the module** per DG
p10 even where a nominal gap appears. C8 requires specific clearance
and insertion/removal checks.

## Thermal and structural support

TDG 1.3 §§3.1–3.2.1 pp11–15 requires the thermal solution to interface
to the TTP with suitable TIM. Provide full contact where possible and
allow for surface flatness. Table 2-1 p5 limits the commercial TTP to
80 °C. This does not determine connector ambient or joint temperature.
Retain the TTP and stiffener. The four M3 screws must enter straight,
through the cooling assembly and module into supports contacting the
stiffener. The connector cannot carry the module alone. Follow the
two-cycle diagonal sequence of Fig 3-8, full torque on the last cycle.
DG §3.4 gives 4.5 in-lbf, smooth parallel insertion, fixture within ±2°
and removal rock at most ±3° with finger/tool clearance. These references
do not establish allowable cooler mass, clamp pressure, thread engagement
or local board bending. Check them against the exact assembly and chassis.
