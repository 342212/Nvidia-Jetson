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
