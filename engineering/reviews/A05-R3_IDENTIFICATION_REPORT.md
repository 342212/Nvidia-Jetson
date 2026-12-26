# A05-R3 · Production module identification

2026-12-26 UTC · work · baseline 8a89d03d3b1e34163c45eaae2aa7aeb2776d41cd

**REVIEW_REQUIRED.** The commercial design target is established. The
assembly, commercial ordering numbers, supported FAB range and change
effectivity remain open. A05 stays BLOCKED. A05-R2 and A07-P retain their
verified scopes. No physical sample is necessary to begin independent
documentation work.

## What the evidence establishes

- DS-10662-001 v1.81 p. 9 Tables 1-1 and 1-2 identify Jetson AGX Orin
  64GB with 64 GB LPDDR5, 64 GB eMMC 5.1 and up to 60 W. A power ceiling
  cannot distinguish this module from every 32GB mode. Capacity alone
  cannot distinguish Industrial. DG-10653-001 v1.81 pp. 1 and 16 give the
  family scope and the commercial L53 exception.
- Jetson.GPIO v2.1.13 lines 130–136 and 648–650 recognize the five
  P3701 board strings in the [matrix](../architecture/MODULE_IDENTITY_MATRIX.csv).
  Lines 423–432 group RAM sizes and return an unknown revision. No row
  there pairs a given SKU with a capacity. In particular, the offline data
  cannot assign 32GB to 0004 by elimination or certify 0005 as commercial
  64GB. Upstream Linux v6.18 tegra.yaml lines 224–241 identify 0000 in
  the developer kit and 0008 in an Industrial configuration. These describe
  software combinations, without proving which units are orderable.
- NVIDIA's firmware wiki lines 10 and 40–41 support Orin family and
  R36.4.4 firmware context. A release-specific configuration for this
  assembly remains unverified. No BSP is selected.
- The [commercial review](../architecture/COMMERCIAL_SKU_ANALYSIS.md)
  preserves owner leads A and B. The R36.4.4 Quick Start and DA-11090-001
  v2.3 contents were unavailable. Neither 900-13701-0050-000 nor
  900-13701-0050-0A0 is qualified. No suffix interpretation was adopted.
- [PCN register](../requirements/PRODUCT_CHANGE_NOTICES.csv) records
  PCN210341 and PCN210100 as owner leads. JP release tooltips mention
  PCN211461 and PCN211462 for JetPack 7.2.1 and PCN214041 for 5.1.7.
  None supplies a complete notice or establishes target applicability.
  This is an open investigation, without a claim of complete change history.
- [Applicability review](../architecture/MODULE_APPLICABILITY.md) separates
  eight offline hardware sources and their limits. C019 remains open.
  Simplified SKU0 geometry cannot establish target fit or settle nominal
  16.0 mm versus measured 16.29 mm. No physical test was performed.

## Progression when separately assigned

| Activity | Evidence sufficient for | Hold until additional evidence |
| --- | --- | --- |
| Preliminary A06 requirements | Family-scoped records, source hierarchy, requirement classes and unresolved flags | Full A06 dependency remains A05. Require explicit scope for independent preparation. |
| Passive library organization | Naming, metadata, unit conventions and review process | Part selection, ratings and geometry require approved requirements and manufacturer data. |
| Connector database | Normalize 699 source positions and preserve aliases, J62 and L53 exceptions | Symbol, footprint and final pin acceptance need exact mating and revision authority. |
| Mechanical references | Index models, surface definitions, tolerances and unresolved references | Hole locations, cooling and clearances need target drawings, loads and connector stack. |
| Automated pin checks | Plan independent namespace, duplicate, omission and reserved-pin checks | Final mux and mappings need BSP, pad and PCN reconciliation, including C020. |
| Existing CAD hierarchy | Repeat existing structural validation | Electrical implementation and full A07 remain outside this authorization. |

**Recommended next execution** is an offline A05 review of the actual R36.4.4
Quick Start table, DA-11090-001 v2.3, the commercial ordering cross-reference
and affected-product tables for the notices and errata. Reconcile release
support independently of purchasing identity. Request physical label or lot
evidence only for a specific unit. If documents remain unavailable, a
separately assigned preliminary A06 scope can use the first row above.

## Validation

The [identification snapshot](../../validation/A05R3_identification.json)
records consistency checks and search matches. Scanned 17 external catalog
files using searchable PDF text, plain text, archive names and decompressed
member bytes including workbook XML. This search cannot exclude identifiers
in image-only labels or opaque embedded content. The four DG attachments
were checked independently. No vendor request or macro execution.
All 18 file checks including LOCAL-ENV matched. The 14 revision warnings
are historical NEED placeholders. The prior A05-R2 validation reproduced
unchanged. All 38 tests passed and the existing 50-page structural gate
passed with 804 unique UUIDs.

After the [environment preflight](../../VALIDATION.md), use the existing
external evidence directory or an authorized equivalent.

```bash
python3 scripts/verification/validate_sources.py --files /workspace/a05/evidence
python3 scripts/verification/validate_a05r2.py --files /workspace/a05/evidence
python3 scripts/verification/validate_a05r3.py --files /workspace/a05/evidence
python3 scripts/verification/validate_kicad_structure.py
python3 -m unittest discover -s scripts/verification
```

[Coverage](../requirements/SOURCE_COVERAGE.csv) remains **4/9 mandatory**
(SRC-001 through 004) and **6/26 overall** (also 014 and 026). Additional
PCN identifiers do not satisfy SRC-009. The remaining mandatory inputs are
dynamic power evidence, controlled module drawings, thermal guidance,
connector documentation and applicable errata and change notices. See the
[queue](../../documentation/nvidia/A05_REQUIRED_DOWNLOADS.md).
