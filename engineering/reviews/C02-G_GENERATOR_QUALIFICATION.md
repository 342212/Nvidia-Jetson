# C02-G · Native synthetic generator qualification

**VERIFIED for the synthetic profile only.** Baseline `9388efbabd80b67f4d5d40d09323b9a131c2da14`
on `work`. No production interface, electrical decision or gate changed.

[Reproduction](../../documentation/RESTRICTED_PREVIEW_GENERATOR.md) ·
[Contract](../architecture/preview/PREVIEW_CONTAINMENT_CONTRACT.md) ·
[Containment](C02-G_CONTAINMENT_REVIEW.md) ·
[Owner decision](C02-G_PREVIEW_AUTHORIZATION_RECOMMENDATION.md)

## Independent acceptance decisions

| Criterion | Decision | Evidence and limit |
| --- | --- | --- |
| A · Generic native symbol | PASS | KiCad 10.0.9 loaded the library and matching one-sheet schematic. |
| B · Physical conservation | PASS | 699 visible S001–S699 positions, 30 unique owners at unit level, exactly one owner per pin, 93 adjacent pairs and 245 separate returns. |
| C · Electrical isolation | PASS | 699 distinct grid endpoints, singleton XML nets and zero conductive edges. ERC remains open. |
| D · Restrictions | PASS | 169 HOLD, 88 REVIEW and 22 BLOCK labels matched individually. Four warnings per unit. |
| E · Footprint and manufacturing | PASS_WITH_RESTRICTIONS | Native exclusions, no footprint, zero BOM rows and production guard. Applies only within the checked workflow. |
| F · Output protection | PASS | Dedicated direct children, no overwrite, no aliases. Verified against disposable directory classes. |
| G · Reproducibility | PASS | Two fresh generations matched on every byte of the four project files. |
| H · Native compatibility | PASS_WITH_RESTRICTIONS | Tested import and export paths on 10.0.9. No GUI round trip, PCB transfer or other version qualified. |
| I · Move toward restricted preview | PASS_WITH_RESTRICTIONS | Sufficient generic evidence for an owner decision. No actual module authorization or validation. |
| J · Production electrical readiness | FAIL | Gate 8 stays FAIL. Gates 5 and 10 fail. Gate 9 lacks evidence. |

## Construction and fit

The [generator](../../scripts/generation/generate_restricted_preview.py)
reads only the frozen invented [inventory](../architecture/preview/inventory.json).
No module database or production template participates. The independent
allowlist preceded generation. One `InspectionOnly:SYNTHETIC_699_PREVIEW`
component has reference ZP1, locked units A through AD and one root
instance path. Each placement has its own UUID and explicit contact UUIDs.
The private library and embedded definition agree. No common contacts.

All dimensions derive from a 1.27 mm step. Each body occupies 66 × 72
steps (83.82 × 91.44 mm). Two 8-step pins increase the outside width
to 104.14 mm. At most 12 rows per side use 3.81 mm spacing. Centers
start at (61, 60) steps with pitch (108, 88) steps in a 6 × 5 array.
The complete envelope spans 789.94 × 538.48 mm before stroke widths.
Its edges are x = 25.40 to 815.34 mm and y = 30.48 to 568.96 mm on
841 × 594 mm A1 landscape. The last header baseline is at 21.59 mm.
The schematic PDF excludes the drawing sheet. There is space for
separate names, numbers and status text without pin stacking.

The checker verified slot geometry, exact text and frames, pin visibility,
pair order, full-page unit word inventories, nonintersecting text boxes
and SVG description and viewport bounds. A rendered overview and detail
crops were inspected. No clipping, missing labels or collisions were
observed. Use vector zoom for legibility. The HTML page uses the actual
SVGs. A Chromium loopback check decoded all 30, exercised status filters
and found S699 on ZP1AD at mobile width. Direct file navigation was
blocked by the test browser's policy.

## Reproduction evidence

[Native SHA-256 comparison](../../validation/C02G_determinism.json) covers
the library, instance paths, UUIDv5 identities, graphics, exclusions, pin
types, policy labels, project and library table. Build B supplied one
native capture. The same capture was reconciled to the byte-identical
independent build C. A separate end-to-end replay of the published
commands in fresh directories reproduced the four input hashes and all
containment outcomes. The fresh capture hash was
`8f81e2adc3c6f3242341529e9f519a4cadfcd371becd46a3fe979603cb94a2eb`.
Export timestamps, temporary paths and ZIP metadata
are outside the source comparison. The [export ledger](../../validation/C02G_export_results.csv)
records each native output, command, exit and digest.

The downloadable `Synthetic-699-Preview.zip` has SHA-256
`f279e43db45ac870673c26d2ba1393ce76a4b569600569e508e95ecac1941178`.
It contains the editable project, native evidence including full ERC,
four detail images, overview, reports and searchable viewer. No controlled
inputs are packaged. Generated projects and binary exports remain outside Git.

Repository discovery passed 185 tests, including all 175 prior tests and
10 preview tests. No failures or skips. All controlled dependencies were
available for regression only. The separate 48-case mutation replay matched
the recorded CSV. The production validator reported 50 pages, 8 groups,
41 subsystems, 804 unique UUIDs, no electrical content and an empty board.
No physical tests were performed.
