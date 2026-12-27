# ORION-X64 · Commercial Orin connector database

A06-C · REV-A · preliminary evidence for independent A06-V review

[Review and counts](../../../engineering/reviews/A06-C_CONNECTOR_REVIEW.md) ·
[Offline viewer](../../../documentation/architecture/ORION_Connector.html) ·
[Validation](../../../validation/A06C_connector_validation.json)

## Rebuild locally

The current build incorporates the [C02-V management correction](../../../engineering/reviews/C02-V_ELECTRICAL_QUALIFICATION.md#association-changes).
It produces 3,417 links. Preserve private snapshots before refreshing.
For the historical A06-V inputs pinned by C02-A, use the
[isolated baseline procedure](../electrical_policy/README.md#rebuild).

The original spreadsheets, populated contact tables, database and viewer payload
remain local under the [source handling policy](../../../documentation/nvidia/A05R2_EMBEDDED_FILES.md#retention).
The tracked inputs are the [schema](schema.sql), [rules](../../../scripts/generation/connector_rules.py),
[A06-P sources](../../../engineering/requirements/database/README.md), catalog
and source hashes. Treat generated CSVs as read-only. Never force-add ignored derivatives.

Run the [KiCad preflight](../../../VALIDATION.md) on work. Use Python 3.12 and
PyMuPDF for PDF extraction. The controlled input directory must provide the
authorized DG 1.81 and MUX 2.2 originals as DG.pdf and MUX.xlsm. From repository root run

```bash
export A06C_FILES=/path/to/authorized/evidence
python3 scripts/generation/build_connector_db.py --files "$A06C_FILES"
python3 scripts/verification/validate_connector_db.py --files "$A06C_FILES"
python3 -m unittest discover -s scripts/verification
```

Both commands also accept `--guide /path/to/guide.pdf --mux /path/to/template.xlsm`.
The builder extracts PIN 1.5 from the PDF in memory. Optional `--pin` verifies
a separate copy against the same hash. If only the extracted attachment and
MUX are available, pass `--pin /path/to/PIN.nvxlsx --mux /path/to/template.xlsm`
without the guide. This standard-library path omits the independent DG p18
supply-list check. Its JSON flag must remain false. Use the same arguments
for validation. Pass `--out /private/output/root` to both for a separate tree.
Run tests with A06C_FILES for the full controlled suite. Without it, nine
controlled tests skip and synthetic and prior tests still run.

The builder checks SHA-256 against the [catalog](../../../documentation/nvidia/A05_SOURCE_CATALOG.csv)
before parsing each external input. It uses the A05-R2 read-only OOXML reader.
There is no formula evaluation, cache promotion, macro execution or network access.
It rebuilds A06-P in a temporary directory, referencing only the commercial
view. It validates a fresh database before replacing outputs. The validator
rebuilds in isolation, checking all output bytes. Use the same Python and
SQLite builds for byte comparisons. A failed build does not qualify any earlier
files left on disk. A different source revision needs a new reviewed import.

## Local files and interpretation

- `orion_connector.sqlite` and one CSV per schema table contain the full
  inventory. The `contacts` view and `contacts.csv` provide the combined fields.
  NULL exports as an empty cell. Source literal 0 remains 0. Voltage values
  are volts. Do not infer thresholds, tolerance or per-contact capacity.
- `contact_registry` uses ORIN-PIN- plus PIN column C exactly. Column B is a
  sorting key. Preserve the contact ID across revisions. The letter and
  integer are connector coordinates. Matrix row and column are one-based
  worksheet indices, with letter headers across the top. Neither a package
  ball nor a board coordinate is a contact key.
- `contact_sources` stores the specific sheet, row, cell or printed reference.
  `source_cells` preserves nonempty literal input cells on mapped rows.
  PIN D/E/F/G are current label, previous label, Verilog name and SoC pin.
  H/I are functional roles. J/K/L/M/N carry usage, module direction, pin type,
  pad and power-on reset. MUX A/B identify module contacts, BK identifies a
  package ball. GPIO in F is separate from module GPIO names.
- `contact_functions` retains each PIN H/I role and every populated MUX F:J
  slot, with K:O direction code and P:S group where present. Columns E, T,
  V and AE remain raw unused token, selection field, rail and POR evidence.
  Template AS is stored separately. Never promote it or a reserved contact's
  functions. Device defaults, customer selections, power-off states and
  carrier nets remain null without qualified project evidence.
- `contact_classification` gives one primary category per position. Configurable
  means a GPIO slot or multiple distinct F:J alternatives. Fixed-function
  means a single listed non-GPIO role without a PIN I alternative, or dedicated
  presence/ID. It does not imply an approved mode. Uncertain denotes insufficient
  option evidence. Power, ground and reserved are separate buckets. Grouping
  follows PIN A with sequence suffixes removed and commercial overrides.
- `contact_electrical_properties` keeps the PIN module perspective. PIN L supplies
  domain information only. DS recommended limits enter through A06-P. Conflicts
  retain raw evidence and hold disputed fields. PIN N is POR, including pu/pd,
  z and explicit 0/1. A POR code cannot establish a software configuration.
  `kicad_pin_type_candidates` has one unapproved suggestion per contact.
- `differential_pairs` lists physical pairs. `pair_options` lists conditional
  roles. UPHY controller and lane are the block and local lane from PIN J.
  Option controller and lane use the named interface namespace. Reference-clock
  source numbering can differ from module labels. A blank lane can denote
  a clock or an unnumbered interface. Keep CSI D-PHY pairs distinct from
  C-PHY trios, and DP2 AUX distinct from its I2C/DDC alternatives.
- `contact_requirements` links the A06-P catalog by ID. INVENTORY applies to
  the entire connector. SIGNAL and CONDITIONAL links denote review relevance,
  including alternate roles and test conditions. Inspect the full requirement
  before use. Check `contact_discrepancies` for open holds and exclusions.

## Viewer and inspection

Open `ORION_Connector.local.html` here, or download the tracked HTML from
GitHub and load the matching local `connector.json`. Use a browser supporting
Web Crypto for the local digest check. The viewer validates the dataset digest
before rendering. It exports grouped counts only. Keep detailed data private.

```sql
SELECT connector_position, module_signal_name, candidate_type, notes
FROM contacts WHERE evidence_status='SOURCE_CONFLICT';
SELECT * FROM differential_pairs WHERE verification_status='DIRECTION_HOLD';
SELECT * FROM contact_requirements WHERE contact_id='ORIN-PIN-L53';
```

No symbol, footprint, mating transform, board net, UPHY allocation or
electrical approval is produced.
