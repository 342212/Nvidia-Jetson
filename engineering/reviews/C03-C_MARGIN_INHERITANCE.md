# C03-C · KiCad 10.0.9 effective aperture tests

Twelve independent save, reload and plot fixtures per build. Inputs are
radial distances in mm and fractional paste ratios. The native serializer
preserved both explicit zeros on every pad. Baseline diameters are
0.500 copper, 0.600 or 0.550 mask and 0.500 paste.

| Fixture | Measured effect on the 699 sites |
| --- | --- |
| Resave | No change |
| Board mask +0.080 | No change |
| Board paste −0.020 | No change |
| Board paste ratio +0.04 | No change |
| Footprint +0.100 mask, −0.030 paste and +0.02 ratio | No change |
| Replace from project library with all three board overrides | No change |
| Remove pad paste distance with board −0.020 | All paste Ø0.460 |
| Remove pad ratio with board +0.04 | All paste Ø0.540 |
| Remove pad mask with board +0.080 | All mask Ø0.660 |
| Remove all three with the footprint overrides | All mask Ø0.700, paste Ø0.460 |
| Minimum web 0.100 | 699 separate polygon openings, minimum gap 0.305134 |
| Minimum web 0.350 | 699 separate polygon openings, minimum gap 0.287249 |

The distance and ratio inherit separately. Ratio changes the radial offset
by the ratio times pad width. Effective paste here needs both zero terms.
The mask web setting is independent. For each nonzero case decode G36/G37
contours, union the actual polygons and measure their boundaries. All 699
centers are covered one per component. Area totals 184.465332 and 184.503777
mm², respectively, versus nominal 186.663618. A 0.350 setting did not
guarantee a 0.350 gap. Keep minimum web zero to reproduce the exact
circular openings. Verify the plotted result again after any setting,
library or KiCad version change. No assembly process is qualified.

## Polygon measurements by nominal mask group

Both builds gave identical metrics. Each connected opening contains
exactly one expected site. The grouping follows that site's native
flash ledger. Equivalent diameter is twice the square root of area
divided by π inside the radical. The private web_polygons.json also
records nearest and farthest boundary radii relative to each site.

| Web mm | Group mm | Sites | Actual area per aperture mm² | Equivalent diameter µm | Max centroid offset nm |
| --- | --- | --- | --- | --- | --- |
| 0.100 | 0.600 | 456 | 0.279524 | 596.575 | <0.001 |
| 0.100 | 0.550 | 243 | 0.234577 | 546.510 | 0.582 |
| 0.350 | 0.600 | 456 | 0.279823–0.280121 | 596.893–597.211 | 320.511 |
| 0.350 | 0.550 | 243 | 0.233269–0.233952 | 544.984–545.781 | 401.400 |

Nominal areas are 0.282743 and 0.237583 mm². Retain zero board
minimum web, board mask expansion and both paste defaults. Preserve
explicit pad fields, front layers, plot scale and polarity. Review
mask sliver settings, inter-pad bridge rules, mask-to-copper clearance,
pad inheritance, plotting precision, mirroring and any CAM or stencil
adjustments separately. DRC limits alone cannot verify output artwork.
