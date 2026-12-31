# C04-B3 | Registration and motion audit

## Independent rigid fit

C03-D supplies the normalized front numbering and C04-B1 the retained native KiCad 10 centers. Compare each with C03-B geometry, the reference ledger and saved projection. Reflect KiCad local Y once to form B, whose origin is MEC17. The 699 occupied sites retain 38 reserved, copper and paste Ø0.500, mask 456 × Ø0.600 and 243 × Ø0.550 mm. All 16 void probes stay empty. No electrical use follows.

Use distinct unlabelled ball centers. Align extrema midpoints, enumerate the eight signed axis permutations with the observed ball face down and reject improper transforms. One reflection also fits the ball pattern. It reverses handedness and moves the housing datum to the wrong side of the array. Other proper trials have zero matches at 0.00001 mm numerical threshold, best competing RMS 0.280695 mm. Refit translation by mean paired difference with fixed orthonormal axes. No scale correction. Measured long/short spans 60.60/15.00 mm, span ratios within 2e−10 of unity.

In mm, B = (STEP.y + 15.533606475, −STEP.x + 118.072271771, STEP.z + 25.258741659). The Z offset sets free ball tangency only. Notch midpoint from four walls matches J3 (39.500, 71.565), array midpoint (39.500, 71.365). The two longitudinal planes at STEP X 37.407272 and 57.507272 reproduce the A7 20.10 mm dimension. The 18.8 mm square upper face matches the sheet 1 pickup pad. Carrier guide edge faces decreasing B.Y.

* 314 distinct balls land at unique centers, RMS 3.935e−9 mm and maximum 5.991e−9 mm rounded up. Residuals quantify numerical consistency of ideal CAD only. The other 385 positions lack modeled balls, 55 in each row C through H and J. No substitution.
* Each of 699 R1 mid-width extremities has a different nearest occupied site. Signed offsets in B are 0, ±0.07 or ±0.18 along X and +0.15 or +0.25 along Y. Maximum association distance <0.31 and second candidate >0.70 mm. This is positional correspondence. No individual supplier labels, material connectivity or contact stroke were recovered.
* Per [C03-D](C03-D_ORIENTATION_PROOF.md) and A7 sheets 1–2, Molex A3 maps to NVIDIA L3 at B (11.000, 78.865). NVIDIA A3 corresponds to Molex L3. Do not transfer supplier row labels directly.

## Mating boundary

Keep C04-A axis registration (79 × 92 mm) and original 19 solids. NVIDIA 080-1502-000_4 spans 64.70 × 20.10 mm, protrudes 4.776992 mm and has notch midpoint (39.5,71.560). The 0.005 mm Y discrepancy remains. Similarity to A4 cannot resolve identity or explain its 4.91 free callout. [B2 applicability](../architecture/connector/C04B2_MATING_COMPATIBILITY.md) remains controlling. A05 BOM K row 1463 identifies J3, ASCII 368538–39 repeats its NVPN beside a -0002 mating annotation. Require a controlled commercial module assembly and AVL crosswalk, suffix history and native mate.

Change Study.Separation in the separate private FCStd. All 31,904 carrier vertices, the plane and all 699 circles remain fixed after reopen, all 3,540 module vertices track the requested change. The thermal face and signed readout follow. The master remains unchanged. Qt offscreen had no framebuffer. The saved thumbnail uses the independent CAD mesh plate, with all non-thumbnail entries checked byte for byte.

| d mm | Guide to PCB mm | Proxy bottom Z mm | Cover bottom Z mm |
|---:|---:|---:|---:|
|7.85|−0.058742|3.073008|3.74|
|7.87|−0.038742|3.093008|3.76|
|8.00|0.091258|3.223008|3.89|
|8.15|0.241258|3.373008|4.04|
|8.20|0.291258|3.423008|4.09|
|8.53|0.621258|3.753008|4.42|

Free BRep common interior points confirm overlap with the PCB near both guide ends at the first two settings. Positive gap gives separation from that board plane only. Three independent interior probes show carrier/proxy overlap at every setting, including outside the pickup pad projection. These are local witnesses, not full collision volumes. Interleaving is intentional, the supplied solid includes pickup geometry, the proxy is simplified and assembled joint heights and deformation are unknown. No inference of failure, safe operating clearance or electrical engagement. Require installed mating geometry, supplier travel limits, solder standoff distribution, warpage and measured force/displacement before closing.
