# A03 environment audit

**Activate KiCad 10 first.** Follow [setup](KICAD_SETUP.md) in every new shell.
The [JSON inventory](../validation/environment_report.json) describes the
activated workspace. The default CLI is 9.0.2 and fails the project gate.

## Host and tools

- Debian GNU/Linux 13 (trixie), x86_64, user agent (UID 1000), no sudo.
  The sandbox permits workspace and temporary files. Default home writes
  failed for KiCad. APT sees system KiCad 9.0.2. User-local extraction of
  signed Debian packages worked. Python 3.12.14 created a venv and pip
  26.2.2 is available. No system upgrade was performed.
- Git 2.56.1 and gh 2.46.0. HTTPS Git read access to origin/work was
  verified with git ls-remote. A01 and A02 used direct branch pushes.
  GitHub API access, PR creation and protected branch writes were not tested.
- KiCad 10.0.9, eeschema and pcbnew are under /workspace/kicad10/usr/bin.
  Symbols, footprints and templates are under /workspace/kicad10/usr/share/kicad/
  in symbols/, footprints/ and template/. System version 9 data remains under
  /usr/share/kicad/. Project-local placeholders are in hardware/kicad/libraries/.
  No standard 3D model directory was found.
- Optional CAD and graphics commands found by PATH and Debian package lookup
  include FreeCAD 1.0.0, OpenSCAD 2021.01, Blender 4.3.2 and Inkscape 1.4.
  GUI operation was not tested. Xyce and xschem were absent.

## Functional checks

Tests used temporary copies of the distributed Arduino_Uno template and an
independent simulator fixture. No ORION-X64 design or physical test was involved.

| Capability | Evidence and limits |
| --- | --- |
| Native KiCad 10 projects | Template copy with parseable .kicad_pro. Both sch upgrade and pcb upgrade saved generator_version 10.0 files and checks reopened them. No blank-project command in root help. GUI creation untested. |
| Schematic validation and ERC | sch erc --exit-code-violations wrote a report and exited 5 for 26 findings (21 isolated pin labels, one multiple-net-name issue and four undriven power pins). |
| PCB validation and DRC | pcb drc --exit-code-violations wrote a report and exited 5 for six violations (four footprint mismatches and two silk edge clearances) plus four unconnected items. |
| PDF | sch export pdf and pcb export pdf --layers F.Cu produced single-page PDF 1.5 files. |
| Gerber | pcb export gerbers --layers F.Cu produced a .gtl with KiCad 10.0.9+1 header and a job file. |
| STEP | pcb export step --board-only produced an ISO-10303-21 file. Component models untested. |
| Python automation | Python subprocess CLI probes worked. Debian Python 3.13.5 with the isolated bindings returned pcbnew build 10.0.9+1. Default Python lacks pcbnew and kipy. No IPC session tested. |
| SPICE | ngspice 47 ran in batch mode (-n -b). An independent 1 V source driving 1 kΩ returned 1.000000 V at the test node, exit 0. Integrated GUI simulation untested. |

ERC and DRC results above were reproduced after format upgrade. They show
that the checks detect problems. The template did not pass either check.
Initial missing-library notices were resolved by installing the isolated
symbol and footprint tables. Remaining mismatches were retained.

## Repeat the preflight

From the activated repository root run
`python3 scripts/verification/check_environment.py > validation/environment_report.json`.
The Linux script uses Python 3.10+ standard library functions. Exit 0 requires
Git, KiCad CLI major 10 and successful help probes. Exit 1 indicates a failed
preflight. Missing optional tools do not fail it. Null versions mean no
independent version was obtained. GUI suite versions come from the adjacent CLI.
The inventory does not run the functional checks above.

Tested with the activated CLI (0, repeat output identical), system CLI 9.0.2
(1) and an empty command search path (1). All three emitted parseable JSON.
Installed CLI version, root, sch and pcb help were inspected. Root help also
lists fp, sym and jobset automation. For functional retests copy the template
directory to temporary storage, run the listed kicad-cli commands there with
the matching input files and fresh output paths, and inspect reports and file
headers. Upgrade commands modify their inputs in place.
