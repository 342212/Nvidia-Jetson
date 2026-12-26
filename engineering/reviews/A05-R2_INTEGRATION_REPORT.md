# A05-R2 · Offline source integration

2026-12-26 UTC · work · baseline fb7054350efed18062d4d4470a5d520489649913

**A05 remains BLOCKED.** Offline ingestion and reconciliation are verified.
No vendor network acquisition, circuit work, pin assignment, PCB change,
physical test or manufacturing authorization. The A07-P hierarchy is preserved.

## Evidence and scope

All four owner uploads matched expected filenames and sizes. Local structure,
CRC where applicable and SHA-256 checks passed. Independent authentication,
release currency and physical revision applicability remain open.
The [inventory](../../documentation/nvidia/A05R2_EMBEDDED_FILES.md)
contains file names, hashes, controlled storage and four DG children.
Only derived findings and metadata are tracked.

| Source | Verified content | Limitation |
| --- | --- | --- |
| [DS 1.81](../../documentation/nvidia/A05R2_DATASHEET_ANALYSIS.md) | 57 pages, commercial product, operating and stress limits, screening, drawings | Cover date conflicts with history. Referenced simplified attachment absent. |
| [DG 1.81](../../documentation/nvidia/A05R2_DESIGN_GUIDE_INDEX.md) | 146 pages, 26 chapters, 30 indexed topics, four readable workbooks | Hardware support can exceed BSP support. |
| [MUX 2.2](../../documentation/nvidia/A05R2_PINMUX_WORKBOOK.md) | Four sheets, 389 contact IDs, 383 literal matches | Six legacy labels and 59 broken defined names. No calculated output qualified. |
| [STEP 20230131](../../mechanical/A05R2_MODULE_MODEL_INSPECTION.md) | Valid simplified compound, 19 valid solids, 87 × 100 × 16.29 mm full bounds | SKU0 and cover versus shell references require reconciliation. |

DS Table 1-1 identifies commercial JAO 64GB. Neither the commercial
ordering code nor P3701-0005 and supported FABs were confirmed. See
[target selection](../architecture/TARGET_MODULE.md). Use primary
device ratings over older example checklist ranges and specific DG
connector guidance over AN comparison labels. Retain conflicts where the
sources govern different scopes. No document wins by version alone.

## Coverage and release gates

[Coverage](../requirements/SOURCE_COVERAGE.csv) counts one primary row per
SRC ID. ACQUIRED_VERIFIED qualifies the requested source content, independent
of design approval. PARTIAL requires inspected material with a named missing
input. SUPPORT_ONLY adds no count. NETWORK_BLOCKED preserves the prior
attempt where no new qualifying source was provided. The 14 NEED catalog
entries are historical acquisition groups. Their statuses do not represent
14 additional outstanding requirements. Historical evidence remains in
the original A05 commit and earlier reports.

| Scope | Verified SRC IDs | Partial | No newly qualifying source |
| --- | --- | --- | --- |
| P0 | 001, 002, 003, 004 | 005–008 | 009 |
| P1 | 014 | 015–021 | 010–013 |
| P2 | 026 | 022, 024, 025 | 023 |

**4/9 P0 and 6/26 overall**, with 14 partial and six without new qualifying
content. The datasheet and static workbook count as sources. Commercial
ordering applicability, valid generated configurations and physical checks
are separate gates. The power category remains partial because Imax is a
stress rating. The DS drawings lack complete keepout and load authority.
Use the [outstanding queue](../../documentation/nvidia/A05_REQUIRED_DOWNLOADS.md)
for the exact remaining scope.

## Reconciliation and risk review

The [conflict matrix](A05R2_CONFLICT_MATRIX.csv) preserves C001–C015 and
adds C016–C023. Fourteen original claims or gaps are resolved at source
level. C011 remains partial. A per-link VC count cannot certify a total
camera count. The five original contact disputes are reconciled, including
H48 reserved. Both PIN views cover 699 distinct positions without omissions
or duplicates. This establishes documentary coverage only.

The [risk map](../risks/A05_RISK_EVIDENCE.csv) records sources, gaps and
dependent work. No open risk changes to approved or closed.

| Risk | Source gap after review | Remaining engineering verification and dependencies |
| --- | --- | --- |
| R01 | Partial, DS §§3,7 and DG §5 | Reconcile SCH ranges, rail transients and power-good edges before budgeting or sequencing. |
| R02 | Pin identities resolved, physical mating open, PIN and DG §§3,19 | Verify changes, J62, mirror and all contacts against mating pair before library work. |
| R03 | Partial, DS §7.3 and STEP | Confirm assembly, keepouts, loads and cooling before placement. |
| R04 | Partial, DG pp. 36–37,45,55 | Check ODMDATA, roles, storage and channel budgets before allocation. |
| R05 | Partial, DS pp. 13,38,40 and DG §§9–10 | Confirm camera aggregation, display modes and software limits before interface review. |
| R06 | Partial, MUX and DG §§12–15,19–21 | Reconcile six legacy labels, reset states and broken references before pinmux. |
| R07 | Rate evidence resolved, DS pp. 8,12,30 | Verify sustained performance and BSP operating modes before budgeting. |
| R08 | No new source gap, LOCAL-ENV and repeated preflight | Recheck CLI, bindings, libraries and model availability per session. |
| R09 | Closed, original administrative reconciliation retained | Register, CSV exception and link checks repeated. No new dependency. |
| R10 | Open, DG §1.2, notices and file hashes | Maintain authorized offline custody and verify publisher and change history before reuse. |

## Validation and handoff

[Results](../../validation/A05R2_validation.json) record 18 matching file
checks including LOCAL-ENV. Fourteen unknown revision warnings refer to
prior search groups. [CAD results](../../validation/A05R2_step_validation.json)
record the independent FreeCAD import. The structural gate checks all 50
schematic pages. No new ERC or DRC claim. Reproduce from the repository
root after environment preflight. The strict commands require retained
originals and PyMuPDF for PDF inspection. Omit the files argument for
metadata-only checks.

```bash
python3 scripts/verification/validate_sources.py --files /workspace/a05/evidence
python3 scripts/verification/validate_a05r2.py --files /workspace/a05/evidence
python3 -m unittest discover -s scripts/verification
python3 scripts/verification/validate_kicad_structure.py
```

All 34 tests passed, including ten new offline integration tests.
The 77 [electrical entries](../requirements/A05R2_ELECTRICAL_LIMITS.csv)
distinguish stress, operating, storage, pad, timing and review-only figure
conditions. The [30 rule sources](../requirements/A05R2_DESIGN_RULE_SOURCES.csv)
are an index. They do not specify the carrier implementation.

If separately authorized, A06 could structure source IDs, commercial
ratings by class, component-independent pin identities, interface exclusions,
review checklists and verification methods. Defer revision-specific limits,
load and timing budgets, physical mating, pinmux generation, interface
allocation and mechanical release. A06 was not started. The recommended
next assignment is an A05 evidence review starting with the production
ordering crosswalk, errata and PCNs, followed by the remaining P0 inputs.
