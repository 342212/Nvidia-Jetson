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
