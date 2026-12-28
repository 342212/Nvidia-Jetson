# C02-S · ERC evidence and independent channels

## Capture contract

The installed KiCad CLI 10.0.9 supports JSON, all severities and an exit
code for violations. Each generic fixture ran in its own directory with
isolated configuration, cache, temporary space and an empty global symbol
table. Its project table resolves the synthetic library. See
[the runner](../../scripts/verification/kicad_source/erc_evidence.py).

```bash
kicad-cli version
kicad-cli sch erc --help
kicad-cli sch erc --format json --severity-all --exit-code-violations -o erc.json test.kicad_sch
kicad-cli sch export netlist --format kicadxml -o net.xml test.kicad_sch
```

For another approved run, use the matching project and root basename
in place of test. Retain the output arguments and use the F15 entry in
[the record](../../validation/C02S_source_validation.json) as the manifest
schema. Capture version, timezone-aware ISO start time, root and project
filenames and SHA-256 inputs **before** execution. Include the project,
all schematic files, policy, approved libraries and project symbol table
when present. Keys use paths relative to the root directory, or filenames
for external inputs. Avoid name collisions. Record both argv arrays and
exit codes in order. Hash raw XML and JSON bytes. Record report format
`json`, included severities, ignored checks, counts by severity and excluded
entry count. Never derive a missing run record from changed inputs.
The aggregate adds `changed_inputs` at comparison time.

The configuration object contains project top-level ERC and exclusion
fields, including any pin map, severity map and recorded exclusions.
Hash the sorted compact JSON object with Python defaults and UTF-8.
The policy's `erc` field declares this entire object, defaulting to
`{}`. For instance F28 overrides the project inside its `erc` section.
The verifier compares both settings and report profile. Factory defaults
have fingerprint `44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a`.
Production supplied no explicit ERC override. The CLI report does not
enumerate the compiled pin matrix. An absent map means inherited defaults.
Explicit map changes are fingerprinted and tested in Python. Symbol ERC
exclusion fields trigger a limitation. No check was disabled to obtain
a passing run.

## Native observations

All reports included error, warning and exclusion severities. The four
default ignored checks matched [C02-V](../../validation/C02V_erc_experiments.json)
for single global label, four-way junction, simulation model issue and
footprint filter. XML returned zero throughout. ERC returned 0 on 41 cases
and 5 on 16. The [comparison](../../validation/C02S_erc_comparison.csv)
counts 14 error and 13 warning entries, including one excluded error.

| Case | Independent observations |
| --- | --- |
| F02 | Source forbids the wire. XML joins both pins. ERC is clean. |
| F07 | The source marker shares a wired pin. XML omits its marker flag. ERC reports a connected NC. |
| F14 | Two occurrences of a duplicate number survive in nets. The XML unit inventory collapses them to one. |
| F28 | Intentional severity downgrade yields one warning for an open pin. The declared defaults differ. |
| F29 | The exclusion produces one excluded and one active entry for the same open pin. Neither is discarded. |
| F30 | Appending a newline after capture invalidates the schematic digest even though ERC is clean. |
| F32 | A wire joins two NC-type pins. XML exports two singleton nets. ERC reports a dangling wire and two connected NC entries. |
| F52 | Only unit B was placed. XML also lists unit A in the component inventory. ERC reports the missing unit. |

The verifier compares physical terminal partitions independently of generated
net names, with unit inventories, component UUIDs, sheet paths, types and
marker flags. It recognizes the narrow NC split projection and connected
marker omission as expected differences. Other discrepancies require review.
Source analysis survives both outcomes. Source-only means an active ERC item
does not cite the same object or its symbol in the same instance. This
UUID heuristic flagged 24 cases including 21 with empty ERC. In F07 ERC
points at a different object. A citation alone does not establish equivalent
rule semantics. Classes can overlap. Treat stale or incomplete channels as
untrusted even if their contents appear consistent. Manifest integrity
assumes trusted acquisition and storage. Hashes do not authenticate the runner.
