# Module model inspection · SKU0 simplified

The [kernel results](../validation/A05R2_step_validation.json) include both
archive members and hashes. ZIP CRC passed before reading either file.
The STEP payload was written to a fixed external name. The README was read
in memory. No archive paths were used as extraction destinations.

- p3701-sku0-simplified.stp identifies 245-13701-0000-000_ASM, exported by
  Creo Parametric on 2023-01-31 at 12:31:37. STEP length units are millimeters.
  Internal product 600-63701-BASE-A06 is a model label only.
- README.txt.txt describes a TTP height adjustment from 20210928 to
  20230131. Neither a publication date nor production revision applicability
  is confirmed. No redistribution permission established.

## Measurements in the supplied coordinate frame

FreeCAD 1.0.0 with Open CASCADE 7.8.1 loaded the model via Part.read.
The compound and its 19 solids passed isValid. There are 33 shells and
2021 faces. Used optimalBoundingBox(False), planar face areas and vertical
cylinder axes. Values in millimeters are model measurements.

| Feature | X | Y | Z |
| --- | --- | --- | --- |
| Entire compound | −2.5 to 84.5 | −8.25 to 91.75 | −5.11 to 11.18 |
| Large PCB-like planar body | −2.35 to 84.35 | −8.10 to 91.60 | 0 to 1.57 |
| Connector-region solid | 8.65 to 73.35 | 58.21 to 78.31 | −4.777 to 0 |
| Connector-region shell | 8.55 to 73.45 | 58.11 to 78.41 | −5.11 to 0 |
| Four radius 1.75 axes | 1.5 and 80.5 | −4.25 and 87.75 | parallel to Z |

The large upper plane at +11.18 is consistent with the TTP side. The
connector faces negative Z near the positive Y end. The lower cover plane
is at −4.11. The source origin is offset from the corners. No carrier
origin or pad orientation is assigned. The connector region centers on
(41, 68.26) in XY. This is a bounding center, not a verified mating datum.

## Drawing reconciliation

DS v1.81 §7.3.1 p. 53 gives 87.0 × 100.0 × 16.0 mm and 0.306 kg ±2%.
General tolerances are ±0.25 mm for .X, ±0.1 mm for .XX and ±1° unless
otherwise specified. Figures 7-2 and 7-5 pp. 54 and 56 show four A holes
Ø3.50 ±0.20 mm, 79 × 92 mm centers, 4 mm edge offsets. The modeled
cylinder axes agree nominally. These are module features only.

Figure 7-3 detail A on p. 54 shows 15.29 ±0.42 mm across the covers.
The measured plane difference is 15.29 mm. Full bounds including the
lower shell give **87 × 100 × 16.29 mm**. Do not treat the extra shell
as a guaranteed physical projection or assert agreement with the nominal
16.0 mm envelope. Figure 7-4 p. 55 references 39.50 and 20.44 mm to
the connector notch midpoint. The bounding center is 39.50 and 19.49 mm
from the corresponding hole axes in magnitude. The second reference
differs by 0.95 mm. Locate the actual notch datum before any alignment.

A SKU0 shape cannot prove P3701-0005 fit. Obtain the commercial drawing,
keepouts, model applicability, connector stack tolerances, mounting load
and thermal guide. DG §§3.2–3.4 examples depend on connector selection.
No carrier holes, footprint, placement, interference or cooling approval.
