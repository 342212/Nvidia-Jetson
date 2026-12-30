# C03-D · Native artwork and manufacturing limitations

## Nominal layers

Gerbonara independently decoded fresh KiCad 10.0.9 metric 4.6 plots.
Require the original common coordinate frame, dark exposures and correct
file functions. Copper and paste are positive. Mask is negative and
describes openings. Subtract the fixture translation after reversing
Gerber Y. All 2,097 centers and diameters match by site, including the
two exact mask membership sets. No merges. See the [comparisons](../../validation/C03D_layer_comparison.csv).

The positive A05 4.5 metric copper and mask images are separate evidence.
The reference solder mask comes from NV_SOLDERMASK_TOP arcs and ODB++
smt openings, corroborated by masktop.art circular regions. The generic
Allegro stack alone would miss the 243 smaller sites. PASTEMASK_TOP
and ODB++ spt confirm 699 round Ø0.500 mm apertures. The NVIDIA paste
Gerber is unavailable. The fresh KiCad paste plot cannot establish what
NVIDIA's stencil supplier used.

## Controls on disposable copies

The GUI save preserved geometry. Combining board defaults +0.080 mask,
−0.020 paste and +0.04 paste ratio preserved all explicit pad outputs.
Clearing just the absolute paste term with that distance inherited gave
Ø0.460 at all 699 pads. Clearing just the ratio under +0.04 gave Ø0.540.
Removing mask expansion under +0.080 gave Ø0.660. Retain both zero
paste terms and explicit mask radii. The earlier C03-C replacement
fixture corroborates a private library reload under altered defaults.
The independent GUI reload and the replacement check are distinct tests.

| Minimum mask web setting, mm | Separate contours | Measured gap, mm | Area, mm² | Largest centroid shift, nm |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 699 circles | 0.300000 | 186.663618 | 0 |
| 0.100 | 699 polygons | 0.305134 | 184.465332 | 0.582 or less |
| 0.350 | 699 polygons | 0.287249 | 184.503776 | 401.400 or less |

Measured the union, enclosed site identity, area-equivalent diameter,
centroid displacement, near and far boundary radii, and edge distance
on the actual contours. Each aperture covered one center. Neither
nonzero setting reproduced the circular openings. Keep zero web for
reference inspection and recheck actual process outputs after any change.

## Copper at the aperture boundary

Molex 2034560003 PSD A7 sheet 2 Detail A specifies NSMD, land
Ø0.50 ±0.05 and mask Ø0.60 ±0.05 mm. The Ø0.05 position zone to
C | B | A is distinct from solder mask registration. See also Molex
2028280001-AS A3 §§2.1, 2.3 (pp5,7) and §3.1 (p15). At 0.550 the
smaller nominal opening has zero headroom to the lower diameter limit.
The isolated radial excesses 0.025 and 0.050 are not registration budgets.

For each original mask disk intersect its circumference and area with
the A05 union of positive copper flashes, regions and stroked traces.
The counts remained identical at 64 and 192 segments per quadrant.
The exposed area estimate changed from 149.03529 to 149.04851 mm²,
compared with 137.24833 mm² of isolated nominal lands. This is a 2D
projection before drilling, etch or fill. Gerbonara and Shapely were
also used in C03-B. The new implementation independently joins the
raw artwork to labeled positions but shares those parsing libraries.

The replay indexed copper features by their bounds and clipped them to
a box around each opening before taking the union. The box extends one
maximum opening diameter from the center in each direction. It contains
the entire disk, so copper outside cannot affect the measured boundary
or area. This retains crossing traces and fills even when their origins
are outside the box. All 699 edge classifications agreed with the saved
whole-region calculation. At 192 segments per quadrant the maximum
absolute site area difference was below 10⁻¹⁵ mm². This quantifies
floating-point variation between the two calculations at the same
polygon resolution. The larger tessellation effect above still applies.

| Copper covering mask edge | Ø0.550 | Ø0.600 | Total | With centered TOP via |
| --- | ---: | ---: | ---: | ---: |
| Full | 235 | 0 | 235 | 130 |
| Partial | 8 | 134 | 142 | 16 |
| None | 0 | 322 | 322 | 146 |

The 292 extra Ø0.250 flashes at land centers correspond one-for-one
to Allegro TOP VIA CLASS records for VML_T_L2_025C010P. They lie within
the land disks. They are not extra connector contacts and cannot by
themselves explain full edge coverage. The first parser check failed
because it grouped all concentric flashes together. Separating these
classes resolves the comparison without changing the delivered part.
No traces, vias or surrounding pours occur in the native inspection part.

## Recommendations for a future routed board

* Keep zones away from the mask edge until the intended joint geometry
  and copper balance are reviewed. Check every breakout neck, width,
  entry direction and plane tie against final artwork. A narrow exit
  can make partial coverage. A complete copper ring conflicts with
  assuming an all-NSMD assembly.
* Do not transfer the reference via pattern. Require fabrication evidence
  on via construction, fill, cap, planarization, wicking and reliability.
* Obtain etch, mask registration, minimum dam and stencil tolerances,
  then evaluate worst-case exposed area per site. Confirm the process
  with the assembler and supplier, including paste transfer, reflow
  profile and joint inspection. No production rule or routing approved.
