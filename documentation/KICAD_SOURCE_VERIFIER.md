# ORION-X64 · Native source verifier

Run from the checkout root. Python uses only the standard library and
repository modules. Native experiments require [KiCad 10.0.9](KICAD_SETUP.md).
The reader never invokes KiCad. The self-test invokes it only on new generic
fixtures. Keep outputs outside the checkout. All output paths must be new.

## Reproduce C02-S

```bash
source /workspace/kicad10/activate
python3 scripts/verification/check_environment.py
which kicad-cli
kicad-cli version
run=$(mktemp -d)
tool=scripts/verification/verify_kicad_source.py
python3 "$tool" --self-test "$run/suite" --output "$run/results.json"
python3 -m unittest discover -s scripts/verification -v
```

The self-test generates F01–F57, runs both native commands per case and
reconciles the results. Inspect `$run/suite/C02S_*.csv` and each fixture's
`expected.json`, `evidence.json`, `erc.json`, `net.xml` and `verification.json`.
F30 changes one byte after capture. Failures to load retain a separate
failure log and fail the run. For generation alone use
`python3 scripts/generation/generate_kicad_test_fixtures.py --out "$run/examples"`.
Generic inputs and UUIDs are deterministic. Native report paths and timestamps
vary. Compare semantic outcomes across runs and hashes within each run.
The checked-in [record](../validation/C02S_source_validation.json) adds
commit identity, repository test counts and the production structural check
to the self-test results. See the [review](../engineering/reviews/C02-S_SOURCE_VERIFICATION.md)
for controlled test prerequisites.

## Inspect a populated synthetic project

```bash
f="$run/suite/F15"
python3 "$tool" --offline --strict \
  --schematic "$f/test.kicad_sch" --project "$f/test.kicad_pro" \
  --library "Lab=$f/Lab.kicad_sym" --policy "$f/policy.json" \
  --netlist "$f/net.xml" --erc-report "$f/erc.json" \
  --evidence "$f/evidence.json" --output "$run/series.json"
```

F15 is the valid series path. Try F32 with another output filename to
inspect the lost connection. The schematic and project must share a basename
and directory. Repeat `--library NICKNAME=FILE` for each trusted baseline.
The caller selects approved files. A matching nickname alone proves no
provenance. For independent captures follow the [manifest contract](../engineering/reviews/C02-S_ERC_EVIDENCE.md).
Partial evidence remains incomplete. Offline mode forbids self-test.
Without `--output` the CLI prints a summary only.

## Structural check of the unpopulated project

```bash
python3 "$tool" --offline \
  --schematic hardware/kicad/ORION-X64.kicad_sch \
  --project hardware/kicad/ORION-X64.kicad_pro \
  --library ORION-X64=hardware/kicad/libraries/symbols/ORION-X64.kicad_sym \
  --output "$run/structure.json"
python3 scripts/verification/validate_kicad_structure.py
git diff --exit-code 7b52abe -- hardware/kicad
```

A structural success can have `REVIEW_REQUIRED`. The report always retains
`electrically_qualified=false`. Strict mode requires a populated schematic,
explicit policy, project, native reports and manifest. It also fails on ERC
entries. Exit codes refer to software checks. A self-test success means the
expected outcomes, including intentional faults, matched.

| Exit | Meaning |
| --- | --- |
| 0 | SUCCESS within requested scope |
| 1 | POLICY_VIOLATION, strict ERC finding or failed expectation |
| 2 | INVALID_INPUT including parse, argument or path errors |
| 3 | UNSUPPORTED_FEATURE |
| 4 | MISSING_EVIDENCE including stale hashes |
| 5 | TOOL_EXECUTION_FAILURE including wrong native version |

For combined findings, unsupported semantics take priority over missing
evidence, then violations. Examine all findings even on exit 3 or 4.
KiCad's **own** ERC exit 5 has a different meaning.

## Policy and result format

```json
{
  "symbols": {
    "X1": {
      "library": "Lab:Point",
      "units": [1],
      "pins": {
        "1": {"rules": ["MUST_CONNECT_THROUGH_COMPONENT"], "destination": "GND"}
      }
    }
  },
  "resistors": ["Lab:R"],
  "erc": {}
}
```

Keys are physical pin numbers as strings. Optional pin fields include
`type` for the expected electrical type and `forbid_drive` to reject active
drivers. Series policy checks one dedicated populated zero-ohm resistor.
Supply rules need a destination. A JSON policy scopes only its listed
terminals. Inspect `policy_scope` before relying on coverage. An empty
symbol map exercises generic integrity checks alone. Unknown rules stop
qualification. For C02-V, a local `.sqlite` path invokes the existing
digest check, imports U1 terminal rules, types and destinations and retains
the release prohibition. Keep the original [C02-V checks](../hardware/pinmux/electrical_policy/README.md)
for assignments and cross-contact constraints. Do not publish controlled data.

Coordinates are integer units of 10 nm. Follow a finding's file, sheet
UUID path, UUID and symbol UUID into `objects` or `symbols`. Connected IDs
resolve through `objects[].id`. The graph includes wires, junctions and
labels. `source_nets` and `xml.nets` show physical terminal partitions.
Check the pin type, attached flag and marker list separately. An XML singleton
does not prove isolation. See the [limits](../engineering/reviews/C02-S_VERIFICATION_LIMITATIONS.md).
