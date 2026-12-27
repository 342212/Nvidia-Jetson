# C02-V · Commercial electrical policy

[Qualification](../../../engineering/reviews/C02-V_ELECTRICAL_QUALIFICATION.md) ·
[Type decisions](../../../engineering/reviews/C02-V_PIN_TYPE_DECISIONS.md) ·
[Restrictions](../../../engineering/reviews/C02-V_CONNECTION_RESTRICTIONS.md) ·
[Readiness](../../../engineering/reviews/C02-V_NATIVE_SYMBOL_READINESS.md)

The tracked CSVs are empty schemas. The [SQLite schema](schema.sql),
[builder](../../../scripts/generation/build_electrical_policy.py),
[validator](../../../scripts/verification/validate_electrical_policy.py)
and [checker](../../../scripts/verification/check_connection_policy.py)
reproduce the controlled overlay without writing a symbol or modifying
the module inventory. Keep all populated rows and native test fixtures
outside Git. Never force-add controlled derivatives.

## Contract

| File | Meaning |
| --- | --- |
| [electrical_policy.csv](electrical_policy.csv) | One immutable contact ID per position, owner, source coordinates, original and revised type, electrical observations and independent release fields |
| [connection_rules.csv](connection_rules.csv) | Many simultaneous rules per contact, including obligations and holds |
| [verification_rules.csv](verification_rules.csv) | Rule definitions and verification obligations |
| [electrical_exceptions.csv](electrical_exceptions.csv) | All 279 isolated positions with finding IDs and source evidence |
| [pin_type_decisions.csv](pin_type_decisions.csv) | A06-V proposal, reviewed type, justification, ERC limits and future check for each ID |
| [mandatory_connections.csv](mandatory_connections.csv) | Each direct return, main input and the separate resistor path |
| [prohibited_connections.csv](prohibited_connections.csv) | Forbidden uses per contact |
| [unresolved_properties.csv](unresolved_properties.csv) | Release evidence for every contact plus specific holds |

Join by `contact_id`. The additional SQLite table `requirement_links`
carries current edges, historical evidence filters and parent conditions.
Use `rule_id` for the rule dictionary. The SQLite sequence is deterministic
in the tested toolchain. Blank or UNVERIFIED properties require evidence.
Voltages for signals denote reported domains, not validated thresholds.
Startup and default fields retain PIN reset and pull observations only.
The input characteristics field carries the reported standard where
available. It cannot establish a configured output stage. The original
designation and legacy name can never select an alternate function.

Every contact is visible. No record has production permission. Approval,
pinmux status, firmware, operating mode, selected protocol and connection
eligibility are independent. Check the entire rule set. An obligation such
as MUST_CONNECT describes future topology even when NO_RELEASE is active.

## Rebuild

Use the [isolated preflight](../../../VALIDATION.md) first. Tested with
KiCad 10.0.9, Python 3.12.14, SQLite 3.53.1, openpyxl and PyMuPDF. Follow
the [A06-P](../../../engineering/requirements/database/README.md),
[connector](../connector/README.md) and
[architecture](../../../engineering/architecture/symbol/README.md)
procedures if local evidence is missing. Preserve existing private files.

**Historical replay matters.** The pinned A06-V `links.csv` precedes the
two corrections. Keep the existing review directory. If a new workspace
lacks it, use an isolated copy of baseline `f8fc2ed` for the historical
A06-P, A06-C and A06-V regeneration only. For example, from the repository
root with authorized DG.pdf, DS.pdf, MUX.xlsm, AN.pdf and TB.pdf available
and `A06C_FILES` exported to their absolute directory, use this fallback
only when the historical snapshot is missing.

```bash
umask 077
history=$(mktemp -d "$PWD/../history.XXXXXXXX")
mkdir "$history/source"
git archive f8fc2ed3c808ab10c1b69c62b1ecfe1249e05839 | tar -x -C "$history/source"
export C02A_REVIEW="$history/review"
(
  set -e
  cd "$history/source"
  python3 scripts/generation/build_requirements_db.py
  python3 scripts/generation/build_connector_db.py --files "$A06C_FILES"
  python3 scripts/verification/independent_connector_review.py --files "$A06C_FILES" --private "$C02A_REVIEW" --output "$history/reports"
)
```

Use the current checkout for the corrected connector build. A fresh A06-V
run against the corrected graph is not a reproduction of the archived
`links.csv`. Never replace the historical reports or loosen digest checks.
If the C02-A plan is missing, regenerate it using the historical review
folder and current inventories per the architecture guide.

From the current repository root, set these variables to private locations.
The connector and requirements databases must be present at their default
locations unless overridden with `--database` and `--requirements`.
Rebuild the connector if the earlier 3,419-link snapshot is still active.
Preserve the original private snapshot first.

```bash
set -e
umask 077
export A06C_FILES=/path/to/authorized/originals
export C02A_REVIEW=/path/to/pinned/review
export C02A_PLAN=/path/to/private/architecture
scratch=$(mktemp -d "$PWD/../qualification.XXXXXXXX")
export C02V_POLICY="$scratch/policy"
python3 scripts/verification/validate_connector_db.py --files "$A06C_FILES"
args=(--files "$A06C_FILES" --review "$C02A_REVIEW" --architecture "$C02A_PLAN" --private "$C02V_POLICY")
python3 scripts/generation/build_electrical_policy.py "${args[@]}"
python3 scripts/verification/validate_electrical_policy.py "${args[@]}"
db="$C02V_POLICY/electrical_policy.sqlite"
cmp "$C02V_POLICY/reports/C02V_electrical_summary.json" validation/C02V_electrical_summary.json
cmp "$C02V_POLICY/reports/C02V_pin_type_summary.csv" validation/C02V_pin_type_summary.csv
python3 scripts/verification/test_connection_policy.py --policy "$db" --report "$scratch/policy-tests.json"
cmp "$scratch/policy-tests.json" validation/C02V_policy_tests.json
python3 scripts/verification/probe_electrical_erc.py --out "$scratch/erc"
cmp "$scratch/erc/C02V_erc_experiments.json" validation/C02V_erc_experiments.json
python3 scripts/verification/validate_kicad_structure.py
python3 -m unittest discover -s scripts/verification
```

Use a fresh output directory for each build and ERC run. The checker
requires the exact published policy digest. A different SQLite build or
evidence change may require controlled revalidation before reuse. The
gate and blocker CSVs record engineering review decisions, not automatic
approvals. Missing environment variables skip controlled tests.

## Checking connectivity

For an independently authorized future design, supply a KiCad `kicadxml`
netlist and full `sch erc --format json --severity-all` report from the
same revision. Use the actual U1 reference and exact position keys. The
strict structural profile uses canonical GND, SYS_VIN_HV and SYS_VIN_MV.
Component recognition is limited to the documented resistor and switch
part names in `read_xml`. Inspect unknown parts separately. Optional
metadata includes `variant` (JAO_64GB) and `assignments` keyed by position
with type, approval, drive, function, voltage_domain, mode, firmware,
pinmux or evidence assertions. Unknown assignment keys are rejected.

```bash
python3 scripts/verification/check_connection_policy.py --policy "$db"
python3 scripts/verification/check_connection_policy.py --policy "$db" --xml "$xml" --erc "$erc" --metadata "$metadata"
```

No XML returns exit 2 for unavailable evidence. Detected violations return
1. No production invocation returns a pass. A fixture run uses `--fixture`
with JSON containing a `scope` list of position keys and `graph` object.
The graph contains `components` keyed by reference with kind, fitted and
value fields, `nets` keyed by name with arrays of ref/pin/type objects,
and optional assignments. See the [executable synthetic fixtures](../../../scripts/verification/test_connection_policy.py).
Only a valid synthetic scope can return exit 0. Programmatic qualification
compares actual and expected rule IDs. The report counts expected FAIL
results as successful detections, separately from unavailable evidence.
