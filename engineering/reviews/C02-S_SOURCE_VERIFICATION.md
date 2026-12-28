# C02-S · Native schematic source inspection

**Software verified on generic fixtures. Gate 8 remains failed.** The
[C02-V readiness review](C02-V_NATIVE_SYMBOL_READINESS.md) identified an
isolation gap. A netlist can lose an electrical attachment. A clean ERC
report can coexist with a forbidden connection. C02-S preserves all three
observations and makes source violations independently actionable.

## Implementation and coverage

The [reader](../../scripts/verification/kicad_source/schematic_reader.py)
reuses the stack parser in `validate_kicad_structure.py` for schematic
20260306 and library 20251024. It walks child files inside the root tree
and resolves references per project and UUID path. Common and unit pins
use their library connection point, independent of drawn pin length. The
transform inverts library Y, rotates by quarter turns, applies sheet-axis
mirroring and translates in exact 10 nm units. F21–23, F49–50 and F57 put
independently positioned wires on those endpoints. Native XML joined each
expected pair. A regression test separates pins one internal unit apart.

The graph groups coincident anchors, segment endpoints, explicit junctions,
labels and matching child ports. A deterministic representative identifies
each group. F19–20 distinguish crossings. F24 traverses two sheet boundaries.
F25–27 preserve repeated paths, local isolation and global joins. F43–44
test same-sheet aliases and a T with a junction. F47 joins two power
symbols with a shared value. ERC still detects the absent driver. F55
demonstrates why geometric contact alone cannot validate an unsplit T.

Embedded and approved definitions are compared by number, unit, style,
endpoint, visibility, name, electrical type, alternate functions and power
identity. Formatting and graphics do not control equality. Hashes retain
the original bytes. F34 and F56 exercise separate units, common graphics
and one common pin. Duplicate, stacked, missing, extra and changed terminals
remain visible. Instance alternates require review.

The [policy checker](../../scripts/verification/kicad_source/pin_policy_checker.py)
separates explicit markers, NC types, physical attachments and policy holds.
It detects direct labels, wires, pin coincidence, hierarchy and concealed
connections. It checks mandatory destinations, series resistor presence,
population, value and bypass, output drivers and direction changes. Mode,
firmware and internal path checks demand further evidence. The
[coverage matrix](../../validation/C02S_policy_coverage.csv) lists all
12 requested rules. Several share F42. Individual dependency rules also
have Python tests. The C02-V adapter reuses the pinned database reader.
Tests exercise digest rejection and generic record translation. No live
699-contact policy run was possible here.

## Acceptance results

| Measure | Observed |
| --- | --- |
| KiCad 10.0.9 native projects loaded | 57 of 57, zero rejected |
| Matched fixture expectations | 57 of 57 |
| False positives | 0 of 19 source controls |
| False negatives | 0 of 38 diagnostic challenges |
| Source violations with clean ERC | 21 fixtures |
| Forbidden attachment diagnostic | F02–05, F24, F32, F46, F53 |
| Mandatory marker diagnostic | F06, F36, F37 |
| Unsupported semantics | F09, F33, F55 |
| Python discovery before changes | 146 discovered, 100 passed, 46 skipped |
| Python discovery after changes | 165 discovered, 119 passed, 46 skipped, zero failures or errors |

The [fixture factory](../../scripts/generation/generate_kicad_test_fixtures.py)
declares intent and expected primary diagnostics separately from the verifier.
It uses hand-set geometry and independent topology predicates. Native ERC
expectations include observations frozen after exploratory CLI runs. They
serve as regression checks. A false positive is any verifier finding on a
control. A false negative is absence of the required diagnostic on a challenge,
even if other findings exist. Counts are per fixture, including explicit
limitations and evidence challenges. Additional findings on fault cases
are recorded without claiming exhaustive diagnostic precision. Strict ERC
alone can still reject a source control such as F47.

Compare [per-case results](../../validation/C02S_fixture_results.csv),
[ERC reconciliation](C02-S_ERC_EVIDENCE.md) and the
[run manifest](../../validation/C02S_source_validation.json).
The historical 146-pass C02-V run required private inputs. The current runs
used the two controlled A06-C inputs via `A06C_FILES`. The same 33 C02-A,
10 electrical-policy and three policy sweep tests skipped both times.
They require authorized `C02A_REVIEW`, `C02A_PLAN` and `C02V_POLICY`
artifacts. No prior classification was rebuilt. All 19 new tests passed.

## Production boundary

Baseline 7b52abe and initial checkout 4189a55 have identical trees. On
`work`, the offline reader resolved all 50 pages with zero electrical
objects, symbols or findings. There are no placed references to qualify.
The structural validator independently found eight groups, 41 subsystem
sheets, 804 unique UUIDs, local symbol and footprint tables and an empty
board. The local symbol library parsed. Git showed no differences under
`hardware/kicad` against 7b52abe. No production native export, physical
test or release occurred. Follow the [runbook](../../documentation/KICAD_SOURCE_VERIFIER.md)
and obtain [independent qualification](C02-S_VERIFICATION_LIMITATIONS.md)
before reconsidering any gate.
