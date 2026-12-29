# C03-A3 · Assembly and operating qualification

**Assembly unqualified.** Keep C8 for comparison and C5 as a conditional
alternative. [Mating evidence](C03-A3_MATING_QUALIFICATION.md) supports
nominal pairing. The [support analysis](../../mechanical/connector/C03A3_C8_TOLERANCE_ANALYSIS.md)
exceeds the recommended band at both upper corners of the tolerance
table. Even with an identified mate, demonstrate seated travel under
load and correct the two corner support distances or qualify their
stability. No board is assembled or released by this review.

## Assembly process evidence

References below are Molex 2028280001-AS A3. Preserve the distinction
between family starting conditions and measured process capability.

| Operation | Supplier evidence | Verification still needed |
| --- | --- | --- |
| Storage and pick | §§5–6 pp26–27. Keep sealed, below 60% RH, 22–50 °C and preferably below 30 °C. At most one year vacuum packed or three months after opening. Lift vertically by vacuum and avoid ball contact. Quarantine inspection pulls. | Lot, age, seal and exposure traceability. Storage temperature does not define operation. |
| Land and paste | §§2.1, 2.3, 3.1–2 pp5,7,15–16. NSMD, Ø0.05 positional zone, nominal Ø0.50 aperture, 5 mil label. Prefer lead-free no-clean. Protect contacts and dry fully if a water-soluble process is necessary. | [Review combined copper, mask, paste, via fill and CTE](../../mechanical/connector/C03A3_MASK_AND_PASTE_ANALYSIS.md). Verify alloy, paste, stencil tolerances, release and deposit data. |
| Placement | §§2.4, 3.3 pp7,16. Inspect alignment against the outline. Detect housing corners, cover ≥70% of cover tape with nozzle bore and apply centered, smooth force with 200 gf minimum recommended (about 1.96 N). | Validate recognition and force limits. This is pick-and-place guidance, unrelated to mating or compression force. No numerical pick accuracy given. |
| Profile | §§3.4–6 pp16–18. Measure both ends and center. Keep spread within 5 °C. Prefer ≥240 °C center, long axis perpendicular to conveyor and nitrogen convection. | Instrument the actual assembly. Confirm oven loading, local temperatures, peak and allowable cycle count. |
| Retention | §§2.6–9 and 2.14 pp8–9,14. Guide to parallel, support below the PCB and bolt the boards. | Reconcile support identities, torque chain, deflection, travel, tool access and cooler load before trials. |
| Rework | §§2.5, 3.8 pp8,20–21. Shield sensitive neighbors, prefer industrial SRT and discard removed connectors. Example covers preheat, removal, wick, inspection, mini-stencil inspection and replacement. | Qualify nozzle envelope, process limits and adjacent joint survival. An example heater setting of 300 °C does not permit a 300 °C joint. |

The p18 table gives 60–100 s each for ambient to 100 °C, 150–200 °C
and the 217 °C liquidus stage. Peak 240–250 °C, 10–30 s within 5 °C
of peak, six minutes maximum from ambient to peak. These are start
conditions. Fig 13 includes cooldown beyond peak. Do not treat total
profile duration as time to peak. For inverted processing apply the
p19 mass screen only after the inputs are known.

AS §2.5 prefers 5 mm rework space and mentions 3 mm in practice. In
Valor comp_+_top, excluding J3, 79 other origins lie less than 3 mm
from the nominal J3 envelope and 133 less than 5 mm, nearest 0.765 mm.
These are point-to-rectangle distances. Neither part outlines nor
population nor nozzle fit follows from origins. Assess the tool sweep
and shielding independently. Do not copy the reference spacing as an
assembler clearance rule.

A4/A7 sheet 1 identify lead-free SAC balls. The free profiles do not
resolve ball diameter, ball-height distribution, mating-plane seating,
coplanarity, pad finish, PCB warp or permitted placement tolerances.
DS v1.81 p54 Fig 7-3 describes TTP flatness, a different surface.
Proposed validation includes incoming dimensional sampling, print
inspection, alignment metrology, loaded profile logging, hidden-joint
X-ray and electrical continuity with agreed criteria for voids, opens,
bridges and cap depressions. Define these with the assembler. The AS
does not supply a quantitative X-ray acceptance standard. No inspection
or process trial was performed.

## Electrical and thermal limits

Both sales drawings reference Molex **2028280001 PS 000**. Obtain the
controlled issue, applicable suffix list and supporting test reports.
The following remain unresolved even if nominal geometry is reconstructed.

| Missing evidence | Engineering question |
| --- | --- |
| Rated current and loading pattern | Which contacts and how many adjacent loaded positions were tested, at what ambient, wire or board construction and allowed temperature rise? |
| Contact resistance | What are the initial and end-of-life limits, test excitation, minimum wipe and normal force at the worst permitted offset and separation? |
| Derating and environment | What operating range, hot-spot limit, allowable rise and simultaneous-load derating apply with the selected cooler and airflow? |
| Reliability and mating | What overtravel, seating, insertion and removal forces, retention, wear cycles, vibration, shock, humidity and thermal cycling are qualified? |
| High-speed performance | Which exact stack, return paths, impedance, insertion/return loss, crosstalk, skew and frequency limits are supported by the routing guide and validated models? |

AS §§1.1, 2.12 pp4,12 give application and pin-type examples. No signal
allocation or performance rating follows. The historical CAD text is
unqualified. No contact-count multiplication or supply rating is used.
NVIDIA TDG 1.3 Table 2-1 p5 gives the commercial TTP limit of 80 °C.
It does not bound contact or joint temperatures. Test the selected stack
under representative current distribution and cooling after independent
authorization. Preserve all electrical restrictions and thermal risks.
