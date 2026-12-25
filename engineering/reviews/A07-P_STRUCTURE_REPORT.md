# A07-P · Native KiCad structure review

2026-12-25 · REV-A · ABDERRAHIM AKABL · HIGH · VERIFIED for organization only

Open the [project](../../hardware/kicad/ORION-X64.kicad_pro) in KiCad 10.0.9
or use the [native schematic PDF](../../documentation/architecture/ORION-X64_Schematic_Structure.pdf)
and [root preview](../../documentation/architecture/ORION-X64_Schematic_Root.png).
The PDF links work in viewers that support KiCad's internal destinations.

The owner authorized A07-P independently after A03. A05 remains BLOCKED,
A06 remains NOT_STARTED and full A07 still requires A03 and A06. Sheet
names reserve space for investigation. They establish no interface allocations,
simultaneous support, component selections or electrical contracts.

## Navigation

The A3 root links to eight A4 group sheets. Their children use A3 for
anticipated denser work and A4 elsewhere. Each subsystem has an objective,
dependencies, needed references, task context and verification note.

| Group | Index page | Subsystem IDs | PDF pages |
| --- | ---: | --- | --- |
| Module | 2 | 01–05 | 3–7 |
| Power electronics | 8 | 06–12 | 9–15 |
| High-speed storage and expansion | 16 | 13–16 | 17–20 |
| Networking | 21 | 17–18 | 22–23 |
| USB | 24 | 19–24 | 25–30 |
| Display and cameras | 31 | 25–27 | 32–34 |
| Industrial communication | 35 | 28–33 | 36–41 |
| Auxiliary systems | 42 | 34–41 | 43–50 |

## Native files and portability

Started clean on work at 3e70da9. Verified CLI 10.0.9, pcbnew 10.0.9+1
and 10.0.9 symbol and footprint packages using the [preflight](../../VALIDATION.md).
Inspected installed examples and probed native saves outside the checkout.
Used pcbnew.NewBoard and SaveBoard for fresh board and project defaults.
Created the hierarchy with stable UUIDs and resaved all 50 schematics with
KiCad's sch upgrade --force. A second root save in a relocated copy produced
no source differences. No distribution project was reused.

The schematic format is 20260306, board 20260206 and symbol library 20251024.
The project index uses the root and hierarchical sheet instance IDs. KiCad's
empty board format writes no top-level UUID. The DRC object ID is internal
to its report. Board dimensions and DXF units are configured for millimeters.
The native two copper layers, 1.6 mm thickness, default net class, rule
values and plotting settings are provisional. The board has no geometry,
placement, routing or assigned nets. The only in-memory net is KiCad's
unnamed index zero. No stackup, impedance or manufacturing limits are approved.

Both version 7 library tables use `${KIPRJMOD}` and forward slashes.
Resolved each URI from the project directory. The empty symbol library
round-tripped byte-for-byte through sym upgrade. The automatic fp upgrade
converter could not identify an empty directory. The explicit native
pcbnew.PCB_IO_KICAD_SEXPR reader enumerated the writable .pretty container
with zero entries. The local 3dmodels directory is reserved. Linux path
relocation passed. Windows and GUI use were not exercised.

## Evidence

| Check | Observed result |
| --- | --- |
| [Structural validator](../../validation/kicad/A07-P/structure.json) | 50 reachable files, 804 unique file and object UUIDs, no missing, cyclic or orphaned references, no overlapping sheet boxes |
| [ERC](../../validation/kicad/A07-P/erc.json) | Exit 0, zero violations across 50 sheets without circuitry |
| [DRC with schematic parity](../../validation/kicad/A07-P/drc.json) | **Exit 5, one invalid_outline error** because Edge.Cuts is empty. Zero unconnected items and parity issues |
| [Board statistics](../../validation/kicad/A07-P/board_stats.json) | No outline, components, pads, vias or holes. Empty-board minimum values have no engineering meaning |
| [Native XML netlist](../../validation/kicad/A07-P/netlist.kicadxml) | 50 sheets, zero components and nets. Only the export's absolute source prefix was removed for portability |
| [PDF check](../../validation/kicad/A07-P/pdf_check.json) | All 50 pages rendered, 20 A3 and 30 A4 landscape. All 49 distinct child destinations matched the netlist. All source notes and titles present |

Checked PDF text bounds, sheet rectangles, page IDs and file names against
native data. Inspected the root, group and subsystem renderings, including
the eight-child group. No clipping or overlap found. The PNG renders page 1
of the native export via Poppler. No PCB render was generated.

The [validator](../../scripts/verification/validate_kicad_structure.py)
uses Python's standard library to parse project JSON and KiCad S-expressions.
It enforces the empty A07-P baseline. Revisit its scope before any future
authorized electrical changes. All 12 [structure tests](../../scripts/verification/test_kicad_structure.py)
and 12 existing source tests passed, including relocation and deliberate faults
on disposable copies.

## Reproduction

After [activation](../../documentation/KICAD_SETUP.md) and exact version checks,
run from the repository root. Write exports to scratch space. DRC is expected
to return 5 for this revision. Inspect its full report before continuing.

```bash
python3 scripts/verification/validate_kicad_structure.py
python3 -m unittest discover -s scripts/verification
cd hardware/kicad
out=$(mktemp -d)
kicad-cli sch erc --severity-all --format json --units mm --exit-code-violations -o "$out/erc.json" ORION-X64.kicad_sch
kicad-cli pcb drc --severity-all --format json --units mm --schematic-parity --exit-code-violations -o "$out/drc.json" ORION-X64.kicad_pcb
kicad-cli pcb export stats --units mm --format json -o "$out/board_stats.json" ORION-X64.kicad_pcb
kicad-cli sch export netlist --format kicadxml -o "$out/netlist.kicadxml" ORION-X64.kicad_sch
kicad-cli sch export pdf -o "$out/structure.pdf" ORION-X64.kicad_sch
pdftoppm -png -singlefile -scale-to 2800 "$out/structure.pdf" "$out/root"
```

Both reports retain native ignored-check lists. No project exclusions were
added. Keep the outline error open until mechanical requirements authorize
a real outline. See [blockers](../../project-management/BLOCKERS.md) for
unresolved sources and module identity. No electrical or mechanical decisions,
simulations, physical tests or manufacturing authorization followed.
