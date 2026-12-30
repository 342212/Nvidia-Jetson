# C04-B1 recovery | work only · Gate 9 HOLD

Use git log --oneline --grep=C04-B1 on work and verify origin before resuming.
Private root /workspace/c04b1 holds inputs.sha, disposable Controlled inputs
(I), evidence (O), checkpoint digests and pushes (verified SHAs in sequence).
Keep these outside Git. Do not overwrite archives. No production edits.

## 1 · XCAF and registration

Recovered all 21 sources, verified C03-B/C and C04-A manifests and C03-D
reference. KiCad 10.0.9, FreeCAD 1.0, OCCT 7.8.1. Frozen controls in
expectations.json. inspect_step.py then registration.py produced xcaf.json
and fit.json. Geometry and 48 fits reviewed, residual retained. Next check
frame graph and native copies, then stack, mounting, clearance and delivery.
Private step1.sha SHA-256 9429fa0f602086ea87636aada8a843df10e4206d734076f06c9b830437772f6f. Prior verified work 628e524889444fc17c212021dfc3b34ebb9ba665.

## 2 · Eight frames and native assembly

Native input 36ee386b564630872e887db32c432830e608106213330403bade51555a5900d5
unchanged. native.py and kicad.py followed by frames.py produced native.json,
kicad.json and the private Registration JSON. All ten cycles and 699 sites
passed. Restored the step 1 hash text from the original private manifest.
Next run source-linked interval and mounting analysis, then controls and PDF.
Private step2.sha SHA-256 b5b709518279b9f695c07730b42a786815e1a2f25836283c417c8213ebdc630d. Prior verified work c6162fa59307483a7d98143dd4cc93f2dae70d21.

## 3 · Support, drill audit and clearance

tolerances.py reproduced the ±0.33 example spread. drills.py exposed
coincident PTH and NTH at four axes. C04-B1_MOUNTING_INTERFACE.md is
correction v1, no native replacement. clearance.py, retry.py and witness.py
show plane separation, internal overlaps and four unreliable thread volumes.
Next run frozen controls and regressions, inspect final PDF and validate ZIP.
Private step3.sha SHA-256 9fb3465d5ec5e2e082556d6f2ffd7296f9e9cc09054ea4d15a7d520042775332. Prior verified work 5aa1b23f68e8b482a4e63108fa1e31ea2e0b96d7.

## 4 · Final acceptance and delivery

Four valid and 17 negative evidence cases matched the frozen outcomes.
254 passed, zero failed, skipped or unavailable. Production unchanged.
All ten PDF pages visually checked. Verified 18 payloads in a fresh
extraction. External ORION-X64-C04B1-Evidence.zip SHA-256
f1040717e702f39989b7b461ae54b291a4fa1b176c5f6129837835a574b46c6d.
The parent SHA256SUMS covers that ZIP and the evidence directory.

Review [decisions](../validation/C04B1_acceptance_matrix.csv),
[findings](../validation/C04B1_findings.csv) and [missing references](../validation/C04B1_remaining_evidence.csv).
The task register identifies checkpoint 3 as the engineering evidence
commit. Resolve the acceptance SHA with
`git log -1 --format=%H --grep='^docs(C04-B1): close independent mechanical audit' origin/work`.
The private pushes log records each confirmed remote SHA. Reproduction
instructions are in scripts/verification/c04b1/README.md.

Stop here. No authorized continuation. No production decisions or changes.
Four thread-region Boolean volumes unreliable. All supplier and physical
closures remain subject to new evidence and separate authorization.
Private step4.sha SHA-256 dcfe083e4dc95020ded78d6d286c320470504ff2549242ab3acc531f7cc13e2b. Prior verified work 26898244d4b75cd51ea61e864280a811100d7006.
