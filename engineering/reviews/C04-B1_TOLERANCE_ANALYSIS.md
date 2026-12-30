# C04-B1 | Conditional C8 support screen · mm

Use the signed ledger and eight enumerated corners in the private audit.
Facing surfaces only, carrier Z=0 and module PCB underside Z=d. The A05
BOM row 1463 establishes 203456-0003 on J3. The module's 204843-0001 is
conditional. Molex 2034560003 PSD A7 and 2048430001 PSD A4 sheet 2 and
2028280001-AS A3 p23 Fig 15 give a nominal mated class of 5.50 + 2.50.
No addition of free projections. AS §2.7 p9 recommends a direct board
standoff within 0.15 of the mated stack. Applying that to effective
support here is a screen. The real standoff ends on the bottom plate.

NVIDIA DG-10653-001 v1.81 pp10–12 Figs 3-3/4 and Tables 3-1/2 distinguish
the 8 and 5 cases. For 8, use Table 3-1. The installed bottom stack B
in that example is 4.00 ±0.20 including ±0.10 on the cover and ±0.10
on attachment to the module PCB. The latter is a deviation around the
example datum, not evidence of zero physical gap. The STEP has a 0.11
gap and a 4.11 total. Substitution at that one geometry gives 8.31
nominal with the example spacer, or 8.18–8.44 varying only that spacer.
Do not add 0.11 to the DG interval. Which installed limits apply needs
NVIDIA confirmation.

DS-10662-001 v1.81 pp53–54 Fig 7-3 shows 11.29 ±0.32 and 4.00 ±0.10
within 15.29 ±0.42 including crushed joints. A shared cover cancels
in a consistent difference. Adding ±0.42 to B would count common
dimensions twice. The 0.1 TTP flatness zone gives no bilateral allowance
on PCB bow. Neither board thickness enters d. Carrier 1.57 ±0.15
(607-13737-1000-A05 sheet 1, subject to region and mask notes) affects
rear references. AS §2.9 p9 concerns guide projections.

| Effective demand | Lower | Center | Upper |
|---|---:|---:|---:|
| B | 3.80 | 4.00 | 4.20 |
| S, example spacer | 4.07 | 4.20 | 4.33 |
| B + S | 7.87 | 8.20 | 8.53 |
| B + S − 8 | −0.13 | +0.20 | +0.53 |

All three contributors have sensitivity +1, the target −1. B dominates as
a group (0.20), S is the largest individual half-width (0.13). With no
documented cancellation take all corners, no statistical assumptions.
Margins to 7.85–8.15 are **+0.02 and −0.38**. Applying the separate
p10 ±0.20 illustration gives +0.07 and −0.33. The example's nominal
1.50 sweep minus 0.53 yields 0.97. This cannot guarantee contact force,
retention or usable wipe. AS §4.4 p25 rigid offset is lateral.

## Necessary conditions

For spacer nominal s and half-width h, s ≥ 7.85 − 3.80 + h and
s ≤ 8.15 − 4.20 − h. At h=0.13 this demands ≥4.18 and ≤3.82.
Even h=0 demands ≥4.05 and ≤3.95. The intervals are empty. Centering
the stack would still miss each end by 0.18 with today's spread.

For a centered revised stack, the total independent half-width budget is
0.15, including all additional errors. Keeping h=0.13 leaves only 0.02
for everything else. With measured B=b, shimming or adjustment requires
actual S in [7.85−b,8.15−b], reduced for measurement and adjustment
uncertainty. At b=4 this is 3.85–4.15. A direct facing-board reference
would need to bypass the plate variation without creating a competing
load path. Compliance would need validated stiffness, stroke and load
limits. None of these alternatives is selected.

Actual local closure error adds mount, clamp, bow, thermal change and
tilt to demand, then subtracts the nominal mated class and deviations
in parts and both seats including reflow collapse. Use the same signed
variable for shared datums and reverse limits on subtraction. Remove any
variation already in an installed limit. The four stations share module
geometry, so independent support extremes do not define a realizable rigid
plane. Travel, compliance, spacing under load and load sharing remain
unbounded here. The failed guarantee concerns the example only.
