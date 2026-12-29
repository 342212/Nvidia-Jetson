# C03-C · Engineering acceptance for private inspection

**VERIFIED for private software inspection. Production Gate 9 HOLD.**
The editable J3 represents the P3737 A05 C8 reference for Molex
203456-0003. C03-C authorizes a separate inspection project only.
It leaves the original [C03-B contract](../architecture/connector/C03B_KICAD_INPUT.json)
intact. No mating suffix, circuit, production land pattern or assembly
process was selected.

## Basis and method

The [mathematical model](C03-B_MATHEMATICAL_GEOMETRY.md) ties the
physical IDs to NVIDIA DG-10653-001 v1.81 figure 3-2, Molex 2034560003
A7 sheet 2 and NVIDIA P3737 A05 J3. Use the [source comparison](C03-B_REFERENCE_COMPARISON.md)
for Allegro, ODB++ and Gerber coverage and the [C03-B layer review](C03-B_MASK_AND_COPPER_ANALYSIS.md)
for the limits of the isolated copper model. The sealed reference
ledger is the input. The C02-C.1 private symbol supplies a separate
identifier check. No production symbol association exists.

| Check | Outcome and boundary |
| --- | --- |
| A · Native structure | KiCad 10.0.9 loads the library and embedded front J3. One isolated SMD instance, marked board only, DNP, excluded from BOM and placement. No nets, tracks, vias, zones, model, drill or invented outline. |
| B · Physical identity | 699 unique NVIDIA IDs. All 38 reserved sites remain physical. All 16 voids remain empty. Twelve landmarks identify a single orientation out of eight. |
| C · Coordinates | Both builds preserve the H frame, with zero maximum and RMS radial error in nm. All four read paths and the native plot agree. The pivot is 0.200 mm above the center of the extents. |
| D · Copper | 699 circular lands at Ø0.500 mm. Isolated copper only. |
| E · Mask | 456 openings at Ø0.600 and 243 at Ø0.550 mm by site, zero minimum web setting. |
| F · Paste | 699 openings at Ø0.500 mm. No original NVIDIA paste Gerber was available. |
| G · Inheritance | Twelve controlled cases per build. Retain both explicit zero paste terms. Nonzero minimum web changes mask polygons. |
| H · Symbol | All 699 numbers correspond. Zero missing or extra. No electrical compatibility or connectivity claim. |
| I · GUI | Linux native editors, project-relative library, save, replacement, reopen and path with spaces passed. Windows 11 instructions supplied. Windows was not exercised. |
| J · Inspection | Private delivery verified. Ready for a separately assigned independent C03-D review. |
| K · Production footprint | HOLD pending actual mating parts, stack, ratings, copper and mask, mechanical allowance and process qualification. |
| L · Manufacturing | HOLD pending engineering approval, assembler review, suitable hardware and physical tests. No ordering or fabrication. |

## Validation evidence

* [Readback](C03-C_NATIVE_READBACK.md) and [comparison](../../validation/C03C_native_comparison.csv)
  cover 243,951 pairs. Minimum center, copper, mask and paste gaps
  are 0.900, 0.400, 0.300 and 0.400 mm respectively.
* [Native layers](C03-C_MASK_AND_PASTE_VALIDATION.md) and
  [stress measurements](C03-C_MARGIN_INHERITANCE.md) distinguish
  expected circular flashes from altered mask contours. Both nonzero
  web cases cover each site once with zero merges.
* [DRC dispositions](../../validation/C03C_drc_summary.json) preserve
  all reported errors and warnings across the trial, both builds and
  the final disposable project. The absent outline is expected for
  this fixture. The missing courtyard remains unresolved. No other
  violations or unconnected items appeared. The missing courtyard
  check was raised from ignored to warning. No exclusions were added.
  Independent checks cover pad type, layer, site, isolation and library
  consistency. No schematic parity or manufacturing clearance is implied.
* [Control results](../../validation/C03C_mutation_results.csv) record
  30 correct detections, zero unexpected acceptances, unsupported cases
  or false positives on two valid builds. KiCad loaded all 26 mutated
  native files. The four path, table, evidence and manifest controls do
  not test native parsing. Detection came from independent validation.
* [GUI review](C03-C_PORTABILITY_REVIEW.md) and [replay guide](../../documentation/PRIVATE_FOOTPRINT_REGENERATION.md)
  cover the matched plugin environment and archive procedure. Verified
  203 repository tests, the production guard, unchanged production
  directories and private symbol archives. No physical tests performed.

## Handoff

[Aggregate results and hashes](../../validation/C03C_geometry_summary.json)
identify the six private downloads. The package includes the editable
board and library, a Windows guide, native exports, actual GUI captures,
ten vector sheets, SVG and PNG previews, and validation records.
Keep them outside Git. Preserve the [open constraints](../../validation/C03C_remaining_blockers.csv).
The independent review has not started.
