# A06-P · Preliminary requirements review

2026-12-26 UTC · work · starting commit c7bf9182e0ef55b6ae83f0365b5338e9855c89a7

**VERIFIED for preliminary database generation and software checks only.**
A05 is BLOCKED. A05-R3 remains REVIEW_REQUIRED. A07-P is VERIFIED for
structure. Full A06 remains NOT_STARTED and depends on A05.

## Evidence and scope

The [baseline](../../documentation/architecture/ORION_REQUIREMENTS_BASELINE.md)
and [offline dashboard](../../documentation/architecture/ORION_Requirements.html)
cover 169 atomic records in 21 domains, including 164 for commercial JAO 64GB.
The independently authorized work covers extraction and traceability. No
system architecture, electrical design, component choice, purchase, native
edit or manufacturing approval was made.

The [A04 register](../../documentation/nvidia/SOURCE_REGISTER.md),
[A05-R2 integration](A05-R2_INTEGRATION_REPORT.md) and
[A05-R3 identification](A05-R3_IDENTIFICATION_REPORT.md) retain source
provenance. The database reads 145 historical A04 rows, 32 catalog entries,
53 coverage rows, eight identity records, five PCN leads, eleven contact
findings, 23 conflicts, ten risk records and 44 risk evidence rows.
Existing evidence is unchanged. No new acquisition, redistribution of
controlled files, macro execution or assumption of FAB equivalence.

- Imported all 77 [EL records](../requirements/A05R2_ELECTRICAL_LIMITS.csv).
  EL044 and EL045 each yield two independent signal checks. The 79 resulting
  rows retain the original keys, signed values, units, roles, conditions
  and reference locations. EL003, EL007, EL014 and EL035 are Industrial only.
  The stored measurement for SKU0 is separately excluded from the commercial view.
- Processed all 30 [guide topics](../requirements/A05R2_DESIGN_RULE_SOURCES.csv).
  Conditions were checked against available DS and DG text and relevant PIN
  and MUX rows. Examples include DG pp. 16–23 power control, p. 37 sharing,
  p. 41 loading, p. 95 AUX, p. 108 recovery and pp. 112–117 straps and unused
  pins. The import checks every EL field against the existing extraction.
  This is a targeted review, without independent requalification of every
  graphical timing edge or exhaustive extraction of all vendor tables.
- The [322-row matrix](../../validation/A06P_traceability.csv) expands source
  links across sheet associations, preserving nulls for unassigned items.
  [Coverage](../../validation/A06P_subsystem_coverage.csv) includes all 41 leaves.
  [Source counts](../../validation/A06P_source_coverage.csv) count citations.
  [Open dependencies](../../validation/A06P_open_dependencies.csv) include
  22 prerequisite edges, 35 open conflict links and 117 activity-specific
  gap links. These represent 19 distinct gaps and nine unresolved conflicts.

## Remaining decisions

[Conflict history](A05R2_CONFLICT_MATRIX.csv) retains 14 documentary
resolutions, five partial findings and four requiring review. Nine risks
remain open. The three P0 areas have the following limits.

| Risk | Outstanding evidence and consequence |
| --- | --- |
| R01 · Supply | C016 checklist endpoints and C021 power-good interpretation need clarification. Obtain rail current versus time, inrush, transient envelope and timing edges before supply sizing and sequence implementation. |
| R02 · Connector | C020 covers six legacy labels at L41, L42, L44, L45, L47 and L59. No functional use. Obtain mating geometry, production crosswalk, FAB limits and PCN applicability before release. |
| R03 · Mechanical and thermal | C019 retains 16.0 mm nominal, 15.29 ±0.42 mm cover span and 16.29 mm full SKU0 shape. C022 requires thermal guidance. Obtain target keepouts, stack tolerances and cooling limits. |

The other open conflicts concern aggregate camera support (C011), USB
device eligibility (C017), Ethernet throughput versus line rate (C018)
and display revision features (C023). Refer to the
[scoped gap register](../requirements/database/engineering_gaps.csv) and
[activity links](../requirements/database/gap_categories.csv).
P3701-0005 remains a software lead. Neither commercial ordering code nor
any PCN cut-in is established. No evidence gate was closed by counting links.

## Validation record

1. Activated the isolated toolchain. KiCad CLI 10.0.9, pcbnew 10.0.9+1
   and both library packages at 10.0.9 were checked. The existing A07-P
   checker reproduced 50 pages, eight groups, 41 leaves and 804 unique UUIDs.
2. Ran the three [offline source checks](A05-R3_IDENTIFICATION_REPORT.md#validation)
   against the controlled directory. All 18 file checks matched. The 14
   historical NEED revision warnings remain. A05-R2 and A05-R3 reports
   reproduced byte for byte.
3. Ran the [build and validation commands](../requirements/database/README.md).
   [SQLite report](../../validation/A06P_requirements_validation.json) shows
   integrity OK, zero foreign key violations and no dependency cycle.
   Temporary repeat builds matched byte for byte. All 62 unit tests passed,
   including 24 new tests for generation, repeatability and invalid inputs.
4. Managed Chromium blocked direct file navigation. Loaded the generated
   markup into an offline headless Chromium page with Playwright. Verified
   the 164-record default, 79 all-scope electrical rows, four Industrial
   rows, combined filters, one-row EL049 CSV export with original notation,
   citations, linked prerequisite navigation, nine open risks, 41 sheets,
   sheet filtering and page width at 390 px. No external request or page
   error occurred during that test.

No ERC, DRC, simulation, hardware implementation or physical validation was
performed in A06-P. The prior empty-board DRC exception remains. Next, when
separately assigned, review controlled ordering, FAB and notice evidence
offline under A05. Full A06 also needs all remaining mandatory evidence.
