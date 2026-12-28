# C02-G.1 · Synthetic inspection boundary

The trusted inputs are [allowlist.json](allowlist.json), the independently
authored [inventory](inventory.json) and the committed checker. Do not
derive these inputs from generated files. The manifest orders each unit
by left column then right column. Its numbers, names, synthetic candidate
types, status, role and pair assignment are exact. The experiment permits
one disposable ZP1 with non-interchangeable units. No carrier data is input.
None of the 699 contacts may be used, including the 420 candidates without
additional holds. All 279 holds must be explicit. The last 22 remain
unspecified and blocked. No automatic type changes are permitted.

## Closed representation

Only the four files in the allowlist may exist in a fresh direct child of
/workspace named c02g-preview- followed by a short alphanumeric run ID.
Use a similarly isolated c02g-evidence- directory for captures. Reject
aliases, symlinks, existing destinations, unexpected files and every
production, manufacturing, assembly or release location. Validate the
production table and native tree against the frozen 9388efb baseline.
A legitimate production revision also needs an independent rebaseline.
Do not write to that project. The safety boundary is the supported checker
and packaging workflow. Outside tools, manual copies and edits remain possible.

One landscape A1 page carries all 30 units on a 6 by 5 grid. Position,
rotation zero, visible line endpoints and slot order are mandatory.
Use 1.27 mm throughout placement, 3 grid steps between contacts, 8 steps
of pin length and 12 rows per side. Positive library Y is up. The sheet
and every symbol and pin instance have unique reproducible UUIDs and a
single root path. Require identical native library and embedded electrical
and graphical definitions. No missing or extra units, aliases, common pins,
inheritance, alternate forms, swaps, hidden pins or unreviewed syntax.
Only static text and rectangles are allowed. Enforce fixed visible warnings,
unit title and status per row. Pair legs occupy consecutive rows on one side.
The lock is a hidden ki_locked metadata property. No footprint or other
production fields. Require simulation, BOM and board exclusions in both
definitions and placements. DNP is false to avoid a graphical strikeout.

## Evidence and decision

Require zero conductive objects and no implicit connectivity. Run an
independent endpoint and ownership check plus the existing source engine
with all contacts forbidden. Require one isolated XML terminal per pin,
one component, complete unit and UUID evidence, explicit board and BOM
exclusions, an empty native BOM and no footprint. Require KiCad 10.0.9
native library SVG and schematic PDF exports. Reconcile each ERC entry
with its exact isolated physical pin. No exclusions or severity changes.
Unexpected findings, missing evidence, unsupported syntax, stale hashes
or a failed guard stop packaging. A legitimate open-pin diagnostic remains
an ERC error. Containment does not imply electrical success.

Independently mutate the representation per [negative cases](mutations.json).
Measure rejection by required rule rather than accepting a generic failure.
No production registration, PCB association, physical approval, Gate 8
change or permission to generate a real module preview follows.
