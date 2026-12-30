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
