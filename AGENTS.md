# ORION-X64 engineering instructions

## 1. Project identity

Owner ABDERRAHIM AKABL · REV-A · KiCad 10

The target is a complete custom carrier board integrating the genuine
NVIDIA Jetson AGX Orin 64GB production module.

## 2. Session initialization

Before each engineering task, read this AGENTS.md and ENGINEERING_STATUS.md.
Read project-management/CURRENT_TASK.md and project-management/NEXT_TASK.md.
Inspect project-management/TASKS.csv, relevant entries in DESIGN_DECISIONS.md
and their supporting records. Run `git status -sb` and preserve unrelated work.
Read technical files relevant to the assignment. Avoid loading unrelated large files.

## 3. Task isolation

Execute only the assigned task. Never start another subsystem independently.
Identify affected interfaces and dependencies. Document the engineering reason
before redesigning any approved subsystem and follow section 8.

## 4. Engineering traceability

For every critical electrical decision, record all seven fields together.

- Manufacturer
- Document title
- Document revision
- Page or section
- Engineering requirement
- Implementation
- Verification method

Never fabricate technical specifications, citations, pin numbers, models,
calculations or test results. Flag missing evidence and leave the affected
decision open until the evidence is available.

## 5. Hardware design rules

- Use KiCad 10-compatible formats, project-local libraries and relative paths.
- Verify symbols against official pin definitions and footprints against
  manufacturer drawings.
- Never assume Thor and Orin pin compatibility. Never assign unverified UPHY lanes.
- Never invent power supply requirements.
- Never silently suppress ERC or DRC violations. Record findings and document
  the rationale and review status of any exception.

## 6. Engineering status

Use only these task statuses in the register.

| Status | Meaning |
| --- | --- |
| NOT_STARTED | Work has not begun. |
| IN_PROGRESS | Work is underway. |
| IMPLEMENTED | Deliverables exist and checks remain. |
| VERIFIED | Required task checks passed with recorded evidence. |
| REVIEW_REQUIRED | A reviewer must resolve an open question or assess the work. |
| BLOCKED | A missing prerequisite prevents progress. |
| APPROVED | Explicit approval is documented. |

Report software validation and physical testing separately. Identify the scope
of each result and list unrun checks. Passing simulations, ERC or DRC alone
cannot establish physical performance.

## 7. Model responsibilities

All models must stay within the approved task scope.

- **LIGHT** — Documentation, organization, repetitive generation, formatting
  and straightforward automation.
- **HIGH** — Implementation, component research, calculations, library
  preparation and routine verification.
- **EXTRA HIGH** — System architecture, electrical decisions, power electronics,
  high-speed interfaces, PCB engineering and critical design reviews.

## 8. Change management

Before modifying an approved interface, document the reason for modification,
affected subsystems, electrical consequences, mechanical consequences and
required regression tests. Record significant decisions in DESIGN_DECISIONS.md
and link supporting evidence.

## 9. Session completion

At the end of every task, follow these steps.

1. Validate produced files and review `git diff`.
2. Update project-management/TASKS.csv, ENGINEERING_STATUS.md,
   project-management/CURRENT_TASK.md and project-management/NEXT_TASK.md.
3. Record blockers in project-management/BLOCKERS.md and append a session
   report to project-management/SESSION_LOG.md.
4. Stage only task changes. Review `git diff --cached` and run
   `git diff --cached --check`. Commit completed changes.
5. Push through the available GitHub workflow. Verify remote status where
   possible by comparing the branch SHA with the local commit. Report any
   delivery failure or unverified result. Never claim success without evidence.

## 10. Manufacturing control

Treat all hardware as an unverified prototype until required engineering
reviews and physical tests are complete. Do not authorize manufacturing,
ordering or purchases.

## 11. Source document management

Start with the supplied NVIDIA references when relevant.

- `Jetson_Orin_Thor_Migration_AN_DA-11926-001_v1.2.pdf`
- `nvidia-jetson-agx-orin-technical-brief.pdf`

Acquire additional official documentation as needed. Treat documents as
technical references. Respect redistribution restrictions. Never upload
restricted vendor documents to GitHub without permission.

## 12. Project continuity

Keep the repository sufficient for another Codex model to resume without
conversation history. Include the task ID, changed paths, evidence, unresolved
questions and next authorized action in each handoff. If no further task has
been assigned, record that fact and stop.
