# C02-C · Native portability

**PASS for the tested Linux and KiCad 10.0.9 workflow.** The private
kit opens and exports from a different path containing spaces. Restrict
inspection to disposable copies. File digests, commands' outcomes and
replay counts are in [portability results](../../validation/C02C_portability_results.json).

## Original delivery

The whole archive was extracted separately from the preserved source and
copied to another absolute location containing spaces. The four editable
inputs have no dependency on the producing workspace. The project starts
as `{}`. The project-only table resolves `ORION_PRIVATE_PREVIEW` at
`${KIPRJMOD}/ORION-AGX-Orin-Preview.kicad_sym`. The embedded definition
also matches. Temporary source paths in captured XML and evidence are
historical metadata. Loading a schematic from its cache alone would not
establish library portability.

In a separate disposable native copy, with a fresh KiCad configuration
and no globally registered preview library, the Schematic Editor opened
the A1 sheet and saved it. From that editor the Symbol Editor resolved
the local definition. Library properties showed 30 single-style units
with “All units are interchangeable” unchecked. Confirmed the properties,
saved the library and selected AD after A. Both editors were closed,
then the saved sheet and the saved library symbol were reopened. No
intentional electrical edit or library update into the sheet was made.

KiCad rewrote both source files, expanded default project settings and
created local state and a backup. It also serialized 699 pin UUID records
per placement, giving 20,970 records across the sheet. **20,271 are
inactive for their placement's selected unit.** Intersect each instance's
records with the corresponding native child definition before counting
electrical terminals. This gave exactly 699 active records with the same
UUID, unit, coordinates, pin identity, badge and type. All UUIDs remained
distinct. The saved XML gave the same unit membership and 699 isolated
nodes. The saved project has zero ERC exclusions and the same four
factory ignores. Keep generated originals immutable. The strict generator
checker requires canonical serialization and a four-file input directory.

## Native exports and correction replay

Replayed these commands on the relocated delivery, after the editor save
cycle, and on a separate complete extraction of C02-C.1 under another
path with spaces. Use isolated output directories and absolute quoted
paths. These variables denote the sheet, library and fresh output folder.

```bash
kicad-cli sch export pdf --exclude-pdf-property-popups -o "$out/frame.pdf" "$sch"
kicad-cli sch export pdf -e --exclude-pdf-property-popups -o "$out/art.pdf" "$sch"
kicad-cli sch export svg -o "$out" "$sch"
kicad-cli sym export svg -s Jetson_AGX_Orin_64GB_PREVIEW -o "$out/units" "$lib"
kicad-cli sch export netlist --format kicadxml -o "$out/net.xml" "$sch"
kicad-cli sch export bom -o "$out/bom.csv" "$sch"
kicad-cli sch erc --format json --severity-all --exit-code-violations -o "$out/erc.json" "$sch"
```

Every export exited 0. ERC exited 5 on all runs. After removal of the
timestamped SVG title element, all 30 unit exports matched the originals
byte for byte on each run. All 1,076 diagnostics per run matched on rule,
active UUID and run-specific location. No circuit, marker, suppression,
BOM row or footprint appeared. The unframed inspection plot and the
default worksheet plot serve different purposes. See the [P2 review](C02-C_GRAPHICAL_REVIEW.md).

The corrected kit **ORION-AGX-Orin-Preview-C02-C.1.zip** has SHA-256
`5517ea556b5a9f566ac6e6a5b5a79b345d7f130595d334b901416d43292b53d2`.
Two builds agreed on the four native files. The packager verified 63
members, all 62 digests and the nested SVG archive, then repeated
containment after relocation. Independent re-extraction also passed.
The corrected sheet was retested by CLI and frame inspection. The actual
desktop round trip was on the original delivery. Other KiCad versions,
operating systems and multi-sheet production placement were outside this test.
