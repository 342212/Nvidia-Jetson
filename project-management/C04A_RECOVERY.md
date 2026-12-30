# C04-A · Registration recovery on work

1. Started at verified 718b45e96993423d2a4f26c0d0cdd9f5b94e77d5.
   Private workspace /workspace/c04a, output out/, 21 source records
   in out/sources.json. Original /workspace/c03a/model.stp matches the
   uploaded SKU0 member. Run scripts/mechanical/inspect_module_step.py
   with a FreeCAD-enabled Python, STEP path and private JSON destination.
   Completed out/inspection.json. See [feature review](../engineering/reviews/C04-A_STEP_INSPECTION.md).
   Exact installed mate and supplier models missing. Next solve XY,
   retain symbolic Z, then screen the stack and build private views.
   Keep Gate 9 on HOLD. Verified push receipts in pushes outside Git.

2. Verified c28dc53238669fded3e07a7fff1b9f7001603658. Run
   solve_rigid_registration.py with inspection.json, the original
   ValorODB ZIP (/workspace/a2/O.zip) and the private frame JSON path.
   The four holes fit nominally. Held-out notch residual −0.005 mm Y.
   See [frames](../engineering/reviews/C04-A_COORDINATE_REGISTRATION.md).
   Next screen vertical stack and open mechanical evidence.

3. Verified 054d08295dfd943cf9e4dae6c5ddc7888ee4cc43. Run
   evaluate_vertical_stack.py with the private stack.json destination.
   Reconfirmed five cases and 0.38 mm upper excess. The
   [open constraints](../validation/C04A_remaining_evidence.csv)
   keep seating unresolved. Next generate the FreeCAD scene, nine
   views, offline viewer and numerical tests.

4A. Verified 70f85a7221f0e1a6b9b744cbf8b0a443740788b4 on work.
    Recovered 1,364 files inventoried in /workspace/c04ar-snapshot/input.sha
    (SHA-256 4d384d6cad089d5762c2cc1978434a35a16bb3422a78ba4dfc984631d2e53c45).
    Separate recovery copy of out/ and the tooling retained. Last initial
    capture was Lands, after seven other views. Reopening records covered
    four values without individual save tests. Retained unmodified out/
    and generated an organized copy in /workspace/c04a/delivery with
    finish_assembly.py. Native checks now cover all five cases including
    save, reopen and edit. check_native.py takes FCStd, model.stp, C03-D
    qualified/physical/reference.csv and a fresh test directory.
    native_preview.py replaced the blank headless
    thumbnail only. Final CAD SHA-256
    36ee386b564630872e887db32c432830e608106213330403bade51555a5900d5.
    See 4A.sha. Resolve this commit via the subject below and pushes.
    Next finish viewer presets, offline testing, annotation and sections
    from mesh.json, pads.json and sections.json, then independent tests.
    Subject `feat(C04-A): recover and qualify the editable FreeCAD assembly`.

4B. Verified 1fe759a885d834f3b90d006735c8e578ce78d6ee. Views and
    offline controls complete. Reuse /workspace/c04a/plates and the
    retained OCCT sections. Run build_viewer.py with the private root,
    delivery and unpacked Three.js 0.160.0 package. Run render_views.py
    with delivery, Chromium path, a fresh plates directory and all.
    Run draw_registration.py with private root, plates, delivery and
    DejaVu font directory. All ten plates reviewed. Corrected the
    section leader and moved the plane caption clear of another leader.
    SHA-256 records in 4B.sha. PDF
    5531dcddf5851874f23271e33309924a3d564d4e22d3645e04e5eabef03b4ad3,
    viewer c5e0f7f9aa80d84b8904ded4eece84a2b571a2f4b7aee6383322beb9cc8b2a8f.
    The browser harness loaded the HTML bytes offline because managed
    Chromium blocks local file navigation. Next verify matrices, GLB,
    negative controls and repository regression, then package.
    Subject `feat(C04-A): deliver dimensioned sections and offline viewer tooling`.

4C. Verified 092ba2d1a68eac4bf97dbd5539996d4266db7b05. Independent
    validate_registration.py takes /workspace/c04a, its delivery folder
    and the controlled C03-D reference.csv. Checked 54 matrix cases,
    frame direction, notch residual, GLB indices and meter conversion.
    See numerical-validation.json SHA-256
    644db5ec5be8592b05427f1a3e422471f527f7705507417969f14f4ed467051f
    and 4C.sha. Native copies caught a shifted projection and missing
    topology. The suite passed 203 baseline and 24 new tests. Next
    package, extract to a path with spaces and test the extracted files.
    Subject `test(C04-A): independently check transforms and negative controls`.

5A. Verified 9c0640c6404fc29eb00d6e29bdad1c412997c962. Created
    /workspace/c04a/ORION-X64-C04A-Mechanical.zip with SHA-256
    1c982c26e66129912f8b4e811b4ed1a94133baa4e2d9737d2200f8cf800609b4.
    Extracted to Portable acceptance test/ in the same private root.
    All 34 payload digests passed. The extracted native document passed
    five further edit/save/reopen cases and the extracted offline viewer
    reproduced browser.json. Follow [reproduction](../documentation/C04A_REPRODUCTION.md)
    with new output directories. Next record final acceptance and holds.
    Subject `docs(C04-A): package and verify portable mechanical inspection`.

5B. Verified a75289f748408789086ebd56b35c207e8db54c6f. Final
    [qualification](../engineering/reviews/C04-A_FINAL_QUALIFICATION.md)
    and [matrix](../validation/C04A_acceptance_matrix.csv) complete.
    SHA-256 of delivery/SHA256SUMS is
    8339f2680d9399cd40c924f392881a3ce98d1379268e827fa8868a0ec3fe6ccb.
    Verify it before running sha256sum -c SHA256SUMS in the extracted
    directory. Use git log -1 --format=%H -- project-management/C04A_RECOVERY.md
    to identify the closing commit titled
    `docs(C04-A): record final preliminary registration qualification`.
    The private /workspace/c04a/pushes contains the remote receipts.
    No C04-A operations remain. Keep the uncertainty register open and
    Gate 9 held. Await a new assignment. No C04-B work.
