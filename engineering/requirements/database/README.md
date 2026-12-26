# ORION-X64 requirements database

A06-P · REV-A · Python 3.12 standard library · SQLite 3.53.1 in the audited environment

## Rebuild and check

Run the [environment preflight](../../../VALIDATION.md) first. From the repository root run

```sh
python3 scripts/generation/build_requirements_db.py
python3 scripts/verification/validate_requirements_db.py
python3 -m unittest discover -s scripts/verification
```

The builder creates `engineering/requirements/database/orion_requirements.sqlite`
and publishes reports only after a fresh build passes. The SQLite file is a
local, ignored derivative. Rebuild it after checkout. No vendor download,
macro, KiCad GUI or external Python dependency is needed. The validator
regenerates everything in a temporary directory and compares bytes, including
the database. Use the same SQLite build for byte comparisons. Page encoding
can vary across SQLite versions. No timestamps or absolute paths enter the output.

Open the [offline dashboard](../../../documentation/architecture/ORION_Requirements.html)
locally after downloading the file. Select an ID to inspect citations, related
sheets, risks, dependencies and the proposed verification. The default scope
is commercial. Select **All records** to see the excluded references.
The summary cards count the entire database. CSV export follows the active view.

## Editing contract

* Edit [requirements](requirements.csv) and the related CSVs here, with
  [schema.sql](schema.sql) as the field contract. Preserve existing
  `REQ-<domain>-NNNN` keys. Allocate a new unused suffix within the domain
  for a new condition. Never derive IDs from sort order or reuse retired IDs.
  Domain and priority describe documentation scope and review urgency.
  P0 denotes a critical review area. Priority follows the linked project risk
  except for excluded Industrial references.
* Each record must have a [verification plan](requirement_verification.csv)
  and one or more [citations](requirement_sources.csv). The `inventory` view
  joins the plan, including method and criterion, to the requirement.
  `commercial_baseline` filters to commercial JAO 64GB, including unresolved
  records. Neither view grants approval.
* Reference the original EL, DG, A04 or SRC identifier. For SRC entries
  include the specific document location. DG sections retain the indexed
  topic span, with printed pages and table or figure narrowing the location.
  Pages use print numbering. Workbook locations use sheet and row. MUX uses
  the file name where the catalog lacks a document number. Evidence status
  describes the cited content. The least certain source sets the row status.
  Preserve opposing historical claims in the linked conflict record.
* Empty CSV fields become SQL NULL. Bounds are text to preserve signs,
  precision, strict inequalities and formulas. Compare scalar bounds only
  within a row. Keep expressions and ambiguous figure labels verbatim.
  `typical_value` also holds single nominal or measured values distinguished
  by `value_class`. A typical handling range may have only endpoints.
  Tolerances use the row unit. Absolute ratings are stress bounds only.
* The nullable primary sheet is one of the [many-to-many links](requirement_subsystems.csv).
  The [registry](subsystem_registry.csv) is generated. The native leaf UUID
  identifies the file. The path contains root UUID then group and leaf
  instance UUIDs. SUB numbers come from native filenames. The builder
  checks the frozen A07-P hierarchy before deriving counts. Future
  electrical implementation requires a separately reviewed validator update.
* [Dependencies](requirement_dependencies.csv) point from consumer to
  prerequisite. [Gap links](requirement_gaps.csv) are direct holds for the
  [activities](gap_categories.csv) named per [gap](engineering_gaps.csv).
  `blocking_reason` lists matching gap keys. Consult open prerequisites
  transitively before proceeding. An open conflict can affect only a subset
  of a requirement's use. It remains visible even without a direct hold.
  SOURCE_MISSING is reserved for a known unsatisfied source obligation.
  Missing specifications are tracked as gaps without creating invented limits.
* Read-only inputs include A04 extracts, A05 coverage and catalog, A05-R2
  limits, guide topics, contacts and conflicts, A05-R3 identities and notices,
  and historical risks and evidence. [Builder](../../../scripts/generation/build_requirements_db.py)
  lists the paths. Regenerate and review the registry, HTML, JSON and all
  A06P validation CSVs together. The dashboard template lives beside the builder.

## Example queries

```sql
SELECT requirement_id, parameter, minimum_value, typical_value, maximum_value, unit
FROM commercial_baseline WHERE value_class='RECOMMENDED_OPERATING';

SELECT * FROM traceability WHERE subsystem_id='SUB-11';
SELECT * FROM open_dependencies WHERE requirement_id='REQ-SEQ-0201';
SELECT * FROM risk_evidence WHERE risk_id='R01';
```

The [baseline](../../../documentation/architecture/ORION_REQUIREMENTS_BASELINE.md)
explains the scope and the [review](../../reviews/A06-P_REQUIREMENTS_REVIEW.md)
records results and limitations.
