# C02-SV · Native preview readiness

**Gate 8 stays FAIL.** The [C02-V decisions](../../validation/C02V_gate_assessment.csv)
remain authoritative. No symbol or hardware release, engineering approval,
ordering or manufacturing authorization is granted.

| Use case | Assessment | Technical basis |
| --- | --- | --- |
| A · Generic multi-unit verification | PASS_WITH_RESTRICTIONS | Synthetic source checks, native controls and eight scale mutations passed within the stated envelope. |
| B · Restricted module preview | INSUFFICIENT_EVIDENCE | The checker can identify tested faults. Generator containment and complete preview-specific isolation enforcement remain unproved. |
| C · Production implementation | FAIL | Electrical classification, generation, footprint evidence and integration remain open. |

## Validated envelope for A

Use KiCad 10.0.9, schematic 20260306 and explicit project-local library
20251024, with resolved UUID paths, unique references per unit and a
declared unit and contact inventory. Use single-style, ordinary visible
pins on a 1.27 mm connection grid. Use the tested orthogonal orientations
and single-axis mirrors. Use explicit wire endpoints and junctions, simple
local or global labels and matching parent ports. Repeated sheets require
independent paths. Keep all units of a component on one sheet for strict
identity evidence. Common pins require explicit corroboration. Keep
ambiguous interiors, duplicates, interpolation, alternate bodies, inheritance,
buses and implicit power outside this envelope. Check approved libraries,
policy scope, XML and unsuppressed ERC from the same trusted run. Any
unsupported or missing evidence requires a hold. See the [case matrix](../../validation/C02SV_acceptance_matrix.csv).

## Minimum conditions for a separate B decision

These are proposed acceptance conditions. Several require a new containment
check beyond the general verifier. No restricted preview has been generated.

1. Prove deterministic generation twice from identical controlled source
   hashes in an isolated, disposable project. Use the exact approved
   ownership schedule, visible restriction text and documented candidate
   semantics. Require 699 unique contacts, 30 units, 93 complete pairs,
   all 279 isolated positions and **zero allowed connections**. Verify all
   contacts against authoritative data, independently of the generator.
2. Forbid hidden, stacked, duplicated and common electrical pins, alternate
   roles or bodies, inherited symbols, implicit supplies, substituted
   libraries and unresolved expressions. Require one independently checked
   endpoint per contact, no overlap, on-grid spacing and complete unit
   placement. Require visible review and block status even for provisional
   types. No promotion to a usable function.
3. Require empty electrical geometry. Reject wires, buses, junctions,
   labels, sheet pins, power objects, no-connect markers and any coincident
   terminals. Do not attach a marker to mask an open mandatory pin.
   Compare the complete graph and instance paths. Keep all units together
   or independently resolve cross-sheet UUID and common-pin ambiguity
   before considering any distributed preview.
4. Require no footprint, board association, simulation or BOM inclusion,
   placement data or production library registration. Verify containment
   independently by negative tests on every prohibited field and the
   export paths. An isolated directory or an empty footprint field alone
   cannot prove containment.
5. Preserve full native evidence without suppression. A real unconnected
   preview could yield legitimate open-pin errors. Require a separate
   reviewed disposition for each expected diagnostic. Do not reuse the
   synthetic marker strategy to claim strict electrical success. Never
   override a failed general check or weaken C02-V obligations.
6. Require independent review of the containment mechanism and an explicit
   owner decision before any actual module preview. A separate review
   must resolve [C02-V blockers](../../validation/C02V_remaining_blockers.csv)
   before affected production work. Six critical type blocks, 178 reviews,
   operating modes, firmware, drive, sequencing and physical evidence
   remain open. Gate 9 still lacks sufficient mechanical evidence.

**Recommended next assignment** — qualify a generic-only preview containment
checker and its rejection tests against an independently maintained allowlist.
Demonstrate that no output can enter production integration unnoticed.
Return that evidence for a separate authorization decision. This assignment
has not started.
