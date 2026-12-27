# ORION-X64 · Module symbol architecture

C02-A · REV-A · commercial Jetson AGX Orin 64GB · planning only

[Selection](C02A_SELECTED_ARCHITECTURE.md) · [Comparison](C02A_ARCHITECTURE_COMPARISON.md) ·
[Graphics](C02A_GRAPHICAL_STANDARD.md) · [Sheet fit](C02A_SHEET_INTEGRATION.md) ·
[Engineering review](../../reviews/C02-A_SYMBOL_ARCHITECTURE_REVIEW.md)

Download the [offline viewer](../../../documentation/architecture/ORION_Symbol_Architecture.html)
and open locally. The summary works without the controlled data. Use **Load
local JSON** with the matching `architecture.json` to inspect pin drawings,
source cells and holds. The loader checks SHA-256 using Web Crypto. A browser
must permit local JavaScript and Web Crypto. Use the populated local HTML if
the summary and dataset come from different builds. Keep the populated HTML
private. The [vector summary](../../../documentation/architecture/ORION_Symbol_Architecture.pdf)
has seven pages. The controlled PDF adds one drawing per unit.

## Data contract

The [schema](schema.sql) defines eight tables in the local `architecture.sqlite`.
Each is also a CSV and a list in the JSON. IDs are stable across the three formats.

| Table | Key and use | Git content |
| --- | --- | --- |
| [unit_registry](unit_registry.csv) | unit_id, index, suffix, intent, counts and proposed page | 30 units |
| [unit_interfaces](unit_interfaces.csv) | unit_id and interface, counts only | Aggregates |
| [unit_dimensions](unit_dimensions.csv) | unit_id, name lengths and body bounds in mm | Dimensions |
| [unit_sheet_mapping](unit_sheet_mapping.csv) | unit_id, target, UUID, path and envelope in mm | Placement plan |
| [unit_review_status](unit_review_status.csv) | unit_id, disposition totals and release denial | Aggregates |
| [contact_ownership](contact_ownership.csv) | contact_id, exact position, evidence, side, order, endpoints and review | Header only |
| [unit_pair_mapping](unit_pair_mapping.csv) | pair_id, positive and negative contact IDs, physical identity and options | Header only |
| [unit_exceptions](unit_exceptions.csv) | contact_id, hold, finding IDs and permission | Header only |

Join either leg or exception to ownership by contact_id, then to the registry
by unit_id. The source and alternate-function fields contain JSON. Follow
the evidence keys into the reviewed sources. Join space-separated finding
IDs to [A06-V](../../../validation/A06V_findings.csv). A blank restriction
does not confer permission. Per-unit and electrical review remain open.

## Reproduce with authorized local evidence

Run [preflight](../../../VALIDATION.md) on work. Use the local
[A06-P](../../requirements/database/README.md) and
[A06-C](../../../hardware/pinmux/connector/README.md) SQLite databases.
If absent, use their documented rebuilds and the
[A06-V replay](../../reviews/A06-V_INDEPENDENT_REVIEW.md#reproduction-and-validation).
The review folder must contain the pinned `baseline.json`, `fields.json`
and `links.csv`. Stop on hash drift. Do not edit the digests to accept
another revision.

The verified toolchain used Python 3.12.14, SQLite 3.53.1, ReportLab 4.4.9,
PyMuPDF 1.26.6, Playwright 1.62.0 and Chromium 156.0.8078.79 on PATH.
Use a fresh private output directory outside the checkout. From the root run

```bash
export A06C_FILES=/path/to/authorized/originals
export C02A_REVIEW=/path/to/authorized/review
umask 077
out=$(mktemp -d)
python3 scripts/generation/plan_module_symbol.py --review "$C02A_REVIEW" --private "$out"
python3 scripts/verification/validate_symbol_architecture.py --review "$C02A_REVIEW" --private "$out"
python3 scripts/verification/check_symbol_viewer.py --private "$out" --screens "$out/screens"
python3 scripts/verification/validate_kicad_structure.py
python3 -m unittest discover -s scripts/verification
```

The generator verifies the plan before export. The independent validator
reads the stored plan, checks it against the reviewed contacts and compares
every CSV and SQLite row. The browser checker reads both HTML editions
from disk, intercepts loopback requests in memory and prints aggregate JSON
for [comparison](../../../validation/C02A_browser_validation.json). Use
normal Python without optimization so its assertions execute. Omission of
either environment variable skips controlled tests. A partial run cannot
establish full coverage.

Inspect `public/` before using the optional `--publish` flag on a generation
run. It refreshes the tracked CSVs, five planning reports and two summaries.
Review every staged path. Do not stage source workbooks, controlled databases,
populated drawings, screenshots or position-level data. Changes to the
generator, fonts or evidence require fresh validation. Native generation
remains blocked under [Gate 8](../../reviews/A06-V_SYMBOL_READINESS.md).
