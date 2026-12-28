# C02-B · Commercial 64GB native inspection

**VERIFIED for private graphical inspection only.** The owner authorized one
editable, isolated component with private exports. Two reproducibility builds
and the extracted verification copy represent the same component. No
independent personnel approval, hardware test or production release.

[Reproduce privately](../../documentation/PRIVATE_ORIN_PREVIEW_REGENERATION.md) ·
[Contact audit](C02-B_CONTACT_CONSERVATION.md) ·
[Restrictions](C02-B_ELECTRICAL_RESTRICTIONS.md) ·
[Evidence](../../validation/C02B_preview_summary.json) ·
[Open issues](../../validation/C02B_remaining_blockers.csv)

| Outcome | Decision | Boundary |
| --- | --- | --- |
| Private generation | PASS | KiCad 10.0.9 loaded the local library and matching editable project. |
| Contact mapping | PASS | All 699 names and positions match the commercial records. |
| Graphics | PASS | All 30 units fit one landscape A1 sheet. |
| Isolation | PASS | Source, cache, library, XML, BOM and ERC reconcile with no conductors. |
| General ERC | FAIL | 1,076 unsuppressed errors. Strict C02-S retains REVIEW_REQUIRED. |
| Production symbol | FAIL | Gates 5 and 8 remain failed. |
| Physical footprint | INSUFFICIENT_EVIDENCE | Gate 9 remains open. |
| Production electrical readiness | FAIL | Gate 10 remains failed. |

## Boundary review before generation

Started from clean work at `de9d95a0eee2f56709fc11a340c399fa0c69418b`.
The [profile](../../scripts/verification/orin_preview_profile.py) fixes
a new library nickname, item and value. The C02-G synthetic implementation
and tests are unchanged. An [independent reader](../../scripts/verification/check_orin_private_preview.py)
checks the frozen ownership and grid schedule without importing generator
logic. Preflight checked identity, endorsement limits, all holds, on-grid
separation and sheet fit before writing the private component. The distinct
reader and generator share the reviewed data contract. This is software
cross-checking by one implementer.

The source grammar admits the four named files, one root, static page
captions, rectangles, text, ordinary visible line pins, locked units and
exact exclusion properties. The guard rejects production tree drift and
aliases. New private directories must be outside Git. No production
library table was edited. Raw evidence hashes detect changed files under
a trusted capture. Users can still copy editable files, alter flags or
bypass the checker. Neither external editors nor manufacturing tools
are subject to automatic interception.

## Fit and visual checks

The 18-character maximum name allows a conservative 1.2 grid steps per
character plus 20 steps for offset, margins and annotations per half.
A body spans 84 × 1.27 = 106.68 mm. Two 5.08 mm pins give a maximum
116.84 mm span. Per-unit height equals the occupied vertical range plus
24 steps for headers, warnings and clearance, from 33.02 to 99.06 mm.
Pin names and numbers use 1.27 mm text. Standard pitch is 2.54 mm with
larger section gaps. The 137.16 mm center pitch leaves 20.32 mm between
adjacent tip envelopes. The final body ends at 565.15 mm. A1 (841 × 594 mm)
fits the five functional rows, title, designer and warnings. A0
(1189 × 841 mm) would leave more space at the same readable scale.
No custom paper is necessary.

The [visual record](../../validation/C02B_visual_validation.json) covers
each unit. Checked all physical number and name positions, per-unit text
counts and bounding boxes, SVG stroke labels, viewports and warning text.
Reviewed the overview, detailed PDF crops and all 30 rendered SVGs. No
clipping, missing labels, pin collisions or text overlaps observed. Use
vector zoom for individual contacts. The offline inspector loaded all
units in Chromium on loopback. Search by number and signal, pair navigation,
functional filtering, six inventory filters and mobile width were exercised.

## Reproduction and portability

Both [builds](../../validation/C02B_determinism.json) matched byte for byte
on all four native files, including UUIDs, exclusions, geometry and graphics.
Both had their own native captures. Dates, scratch paths, capture digests
and ZIP metadata vary across runs. The delivered private archive contains
63 files including a manifest of 62 checksums. Extraction, relocation
of the four native files together and fresh CLI exports reproduced all
qualification outcomes. The GUI edit/save cycle was not tested.

Repository discovery passed 198 tests with no skips or failures. This
includes all 185 prior tests. Targeted private checks rejected ten in-memory
library changes and eight extra schematic object classes. The production
digest stayed unchanged. All 50 production sheets, local symbol and
footprint libraries and the empty board remain at baseline. No claim
extends to the planned 20-sheet distribution.
