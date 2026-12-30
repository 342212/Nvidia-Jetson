# C03-D · Independent native footprint review

**PASS_WITH_RESTRICTIONS for private inspection of P3737 A05 J3 only.**
The delivered preview matches the labeled reference. Retain the original
delivery. The [acceptance matrix](../../validation/C03D_acceptance_matrix.csv)
holds STEP registration, production qualification and manufacturing.
This is independent computational verification within the project.
Independent human sign-off, physical measurements and assembly testing
remain outstanding.

## Provenance and independence

Baseline `883830846c35233eab9aea938e69e0c00d1c12eb` on work.
All six delivery digests and internal manifests checked. Inspected the
actual standalone file, packaged library and embedded front instance
before any experiments. No regeneration.

| Canonical file | Verified SHA-256 |
| --- | --- |
| ORION-Footprint-Inspection.zip | `3c4aa33b0106eddb83db484677499c6eda099c7c31934a661e8f3116d0cccd0d` |
| Molex_203456-0003_699P_PREVIEW.kicad_mod | `bc99f4d698c6ffd1ddada1dcb25d4d327f6f46a2a07b3f7eb8527eabe619d79d` |

The [independent reader](../../scripts/verification/c03d/physical.py)
derives labeled centers from Allegro and ODB++ before checking the
C03-B geometry. It uses no generator coordinate function. Molex A7
and NVIDIA DG v1.81 establish pattern and view conventions. Compare
native library and board independently against that reference, then
compare fresh plots and the actual C02-C.1 symbol. The A05 exports
share one design, the board and library share a generator, and the
symbol and policy files share upstream NVIDIA data. Agreement across
formats checks interpretation and preservation of data. It cannot
validate a common upstream error or establish as-built fit.

## Geometry and electrical identity

* [Orientation](C03-D_ORIENTATION_PROOF.md) is unique among eight
  transforms. Only the front unmirrored placement matches all 12
  landmarks and all 699 IDs. Preserve the 0.200 mm upward pivot offset.
* [Measurements](../../validation/C03D_independent_geometry.json) cover
  every location in the 11 × 65 array. All 16 voids remain empty.
  No duplicate, missing or unexpected pad. Maximum, mean absolute and
  RMS errors on X and Y and maximum radial displacement are **0 nm**
  at nominal source resolution. Integer conversion adds no precision
  to A05's 0.001 mm fields.
* 611 horizontal intervals of 0.900 and 77 of 1.300 mm, 1.500 mm row
  spacing, alternating 0.200 mm stagger. All 243,951 unordered pairs
  and each site's nearest neighbors are preserved privately.

| Minimum | mm | Tied pairs |
| --- | ---: | ---: |
| Center distance | 0.900 | 611 |
| Copper gap | 0.400 | 611 |
| Mask web | 0.300 | 301 |
| Paste gap | 0.400 | 611 |

### Exact clearance replay

The [native check](../../scripts/verification/c03d/clearance.py) reads
the packaged library and board through KiCad 10.0.9 and compares effective
diameters and positions with the independently extracted A05 site table.
For centers separated by squared distance S and diameters a and b, a
nonnegative gap g is a lower bound exactly when `4S ≥ (2g + a + b)²`.
Use zero diameters for center distance. All terms use integer nanometers
or their squares. The rounded distances in the CSV play no role.

Every pair met all four bounds. Equality reproduced the complete sets
of tied pairs above. All 1,222 directed nearest-neighbor records match,
including ties. Four additional checks on disposable result tables
rejected a squared distance off by 1 nm², a self pair, a missing minimum
and an omitted nearest neighbor. These check the records separately
from the 18 native, artwork and policy mutations.

### Contact policy

The [interface contract](../architecture/connector/C03D_SYMBOL_FOOTPRINT_INTERFACE.md)
covers all 699 unique pin-to-pad matches including 245 direct returns,
39 HV and 10 MV sites, 93 differential pairs and all nine named checks.
After normalizing supply and return indices, A05 and commercial symbol
names differ exactly at the 38 occupied reserved sites. Keep six legacy
opens, J62 and L53 dispositions, 279 restrictions and 55 quarantines.
No net, association or connection permission follows from this review.

## Native output and findings

All sites use undrilled, isolated, circular 0° SMD lands on F.Cu,
F.Mask and F.Paste. The [layer comparisons](../../validation/C03D_layer_comparison.csv)
verify 699 each of Ø0.500 mm copper and paste, 456 × Ø0.600 mm and
243 × Ø0.550 mm mask openings. All 2,097 nominal KiCad 10.0.9 flashes
match. A05 confirms copper and mask by Gerber, paste by Allegro and
ODB++ only. NVIDIA's paste Gerber remains unavailable.

The [manufacturing review](C03-D_MANUFACTURING_LIMITATIONS.md) measures
the altered contours under nonzero mask web processing, both paste
inheritance paths and routed copper. At the original mask boundary,
235 sites have full copper coverage, 142 partial and 322 none. These
are properties of the routed board. Keep explicit zero paste distance
and ratio, both mask expansions and the zero-web inspection setting.

| Priority | Finding and disposition |
| --- | --- |
| P0 | No correspondence defect. All named, reserved and pair locations retained. Electrical holds stay open. |
| P1 | The initial audit grouped 292 concentric Ø0.250 mm via flashes with connector lands. The verifier now separates them and checks each against Allegro TOP via records. The 699 lands match. NSMD behavior, mask registration and the stencil process remain open. |
| P2 | [Linux GUI and DRC](C03-D_GUI_AND_DRC.md) support disposable save, reopen and library reload. Windows untested. Retain the fixture outline error and unresolved courtyard warning. |
| P3 | No delivery documentation error requiring reissue. Workstation evidence and limits are recorded separately. |

No confirmed C03-C implementation defect or revised private package.
The CLI report retains KiCad's listed default ignored checks. No audit
exclusions or severity changes were introduced to clear diagnostics.

## Detection and release boundary

The [expected failures](../../scripts/verification/c03d/expectations.json)
were frozen before execution, SHA-256
`84580b0c6dd2e18c6d4c79f6fcb118c0844aa2085b855e79bc035d8ced4bfa41`.
The verifier mutated isolated copies of parsed records and one separate
Gerber file. [All 18](../../validation/C03D_mutation_results.csv) failed
for the specified reason, including a 1 nm displacement, count-preserving
swaps, inherited settings, a one-flash change and policy corruption.
Zero false accepts. Both valid native cases and the nominal plot passed
with zero false rejects. These rates describe only the tested cases.

All 203 repository regression tests passed. Production containment and
structure checks passed. See the [private evidence index](../../project-management/C03D_RECOVERY.md)
and [mechanical handoff](../architecture/connector/C04_MECHANICAL_INTERFACE_CONTRACT.md).
Recommend owner review of the audit tools and documentation for merge.
Keep Gate 9 on hold. No production edits, C04 execution, manufacturing
or procurement authorization.
