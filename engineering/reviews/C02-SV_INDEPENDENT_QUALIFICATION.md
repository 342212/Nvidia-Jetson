# C02-SV · Independent verification engine qualification

REV-A · EXTRA HIGH · KiCad CLI 10.0.9 · pcbnew 10.0.9+1

**Restricted generic use only. Gate 8 remains failed.** Read the
[original findings](C02-SV_ORIGINAL_RESULTS.md), [corrections](C02-SV_VERIFIER_DEFECTS.md)
and [preview decision](C02-SV_RESTRICTED_PREVIEW_READINESS.md) together.

## Design and results

The [independent writer](../../scripts/verification/independent_qualification/corpus.py)
uses UUIDv5 identifiers, explicit net partitions, tabulated asymmetric
transform targets and an invented contact inventory. It imports no C02-S
generator, expected arrays or checker code. Endpoints are sheet-path-specific
integer coordinates in 10 nm units. Commit 63ac684 froze the manifest and
input hashes before testing. The first results were saved before inspecting
the detailed implementation for root causes. Commit 465fcc6 preserves them
separately from the repairs in c9cb0a6. The same assistant had access to the
earlier conversation. The evidence establishes test independence at the
artifact and execution level, without independent personnel sign-off.

| Primary measure | Original | Corrected |
| --- | ---: | ---: |
| Frozen projects | 131 | 131 |
| Valid sources accepted | 43/43 | 43/43 |
| Required invalid diagnostics or rejection | 59/64 | 64/64 |
| False positive rate | 0/43 (0%) | 0/43 (0%) |
| False negative rate | 5/64 (7.8125%) | 0/64 (0%) |
| Unsupported cases stopped | 14/20 | 20/20 |
| Indeterminate cases held | 4/4 | 4/4 |
| Native load failures | 3 | 3 |
| Other native execution failures | 0 | 0 |

These rates concern the specified source or evidence challenge. Valid
cases require correct source endpoints, physical partitions and a clean
source decision. Invalid cases require the specified diagnostic category
or the expected missing-input rejection. Evidence edits use the combined
channel. Additional diagnostics and native predictions are recorded
separately. Neither unsupported nor indeterminate cases enter the rates.
Two deliberately duplicate-number cases have ambiguous physical partitions
and retain their multiplicity and diagnostics. The finite results do not
establish universal correctness.

- [Case results](../../validation/C02SV_independent_results.csv) and
  [aggregate](../../validation/C02SV_independent_results.json) include
  per-channel exits, hashes and native observations. All 129 parsed cases
  matched endpoint expectations. G_zero rejected a degenerate segment.
  H_missing rejected a missing child even though KiCad emitted outputs.
- T00–16 test rotations, both reflections, compounded transforms, negative,
  fractional and large offsets and close spacing. G cases include direct
  and segmented paths, explicit and absent junctions, crossing and overlapping
  wires and label scope. H cases cover both directions, nesting, repeated
  filenames, global joins, broken ports and distributed units.
- I cases challenge visibility, inventory, actual attachments, labels,
  NC markers, substitution and alternate functions. P and R cases cover
  all 12 policy categories and 14 dedicated series networks. Conditional,
  software, mode and internal dependencies remain unresolved by design.
- KiCad loaded 128 projects. U_field, U_wire_field and U_lib_field failed
  both native commands with exit 3. All three now stop in the source
  channel too. See [scope dispositions](../../validation/C02SV_acceptance_matrix.csv)
  for all S01–S11 boundaries.

## Native evidence and disagreements

The original 131 projects used millimetre coordinates. Every loaded project
raised an off-grid warning. Ten frozen clean-ERC predictions were wrong.
No primary strict run passed. We preserved the forecasts, raw data and
warnings. To test strict acceptance separately, we froze
[40 derivative grid controls](../../validation/C02SV_grid_controls.json)
before those runs. The grid writer scales selected integer coordinates by
1.27 with no ERC changes. These controls are not additional independent
samples. The first strict run accepted all 25 controls and wrongly accepted
four of 15 challenges. The [final run](../../validation/C02SV_grid_after.txt)
accepted all 25 controls and stopped all 15 challenges. The ten remaining
primary ERC forecast disagreements do not disappear from that record.

Of 104 explicit native XML projections, 101 matched. In T15, T16 and I_near
the native netlist merged contacts separated by 10 or 20 nm near a marker.
The source reader kept the exact endpoints separate. ERC also reported
a connected NC. Do not assume a general native tolerance from these examples.
Strict reconciliation rejects the disagreement. Require on-grid clearance.
Another 19 XML observations were exploratory, five were derivative challenges
and three could not load. Source-only and strict success have different scopes.

| C02-S class | Independent case | Native evidence |
| --- | --- | --- |
| F07 | I_marker_wire | Marker missing from XML flags, ERC connected NC, source attachment retained |
| F14 | I_dup | One unit member for two physical occurrences, duplicate pin ERC |
| F28 | E_severity | Open-pin severity changed to warning, declared profile differs |
| F29 | E_exclude | One active and one excluded open-pin entry |
| F30 | E_erc, E_xml, H_stale | Report byte or child change invalidates the run |
| F32 | I_nc_type | Two XML singletons despite a source wire, two connected NC entries and a dangling wire |
| F52 | I_unplaced | XML includes both units despite a single placement, ERC missing unit |

E_config, E_embedded and E_stale_lib verify other stale inputs. The five
derivative XML edits change marker, reference, terminal presence, component
value or sheet identity. They deliberately update the derivative digest
to isolate semantic comparison. Native originals remain separate.

## Full scale and regression recovery

[Paired serial measurements](../../validation/C02SV_full_scale_results.json)
use separate Linux CLI processes, including startup. The source-only
baseline assembly after correction took 594.15 ms and 30,092 KiB peak RSS.
Combined inspection took 602.26 ms and 30,996 KiB. Across nine corrected
variants the median was 591.53 ms source and 591.77 ms combined. These
measurements exclude native export time. Concurrent run timings in the
other records are observational. The on-grid assembly also passed strict
verification. The original primary assembly retains 30 off-grid warnings.

The independent inventory comparison found 699 unique terminals in 30
units, 93 same-unit pairs, 245 generic returns, the complete 279-position
hold schedule and no hidden or attached holds in the control. All endpoints,
owners, names and types matched. Eight separate changes across different
units tested concealment, duplication, ownership transfer, electrical type,
a wire, stacking, a label and removal. Both versions detected all eight.
Adjacent synthetic pair labels are organizational evidence only.

The [regression register](../../validation/C02SV_controlled_regressions.json)
records original SHA-256 checks and each previously skipped test. The
private replay kept the historical 3,419-link review apart from the
corrected 3,417-link graph. The policy summary, type counts and 728-case
sweep reproduced the tracked evidence byte for byte. The initial 119 passes
and 46 skips became 165 passes before review. The final suite passed all
175 tests including ten permanent regressions. All original 57 C02-S
fixture outcomes still matched. The existing architecture validator
confirmed 30 units, 699 unique owners, 93 pairs, 279 isolations and zero
connection permissions. The unchanged project has 50 sheets, 804 unique
UUIDs and no electrical content or PCB implementation.

## Reproduce

From the checkout root use the [preflight](../../VALIDATION.md).
Follow the [controlled recovery procedure](../../hardware/pinmux/electrical_policy/README.md)
with authorized files, historical archive and separate corrected build.
Make the two local SQLite databases available at their ignored default
paths. Export A06C_FILES, C02A_REVIEW, C02A_PLAN and C02V_POLICY as in that
procedure. The independent native runs need no vendor material.

```bash
set -e
umask 077
source /workspace/kicad10/activate
python3 scripts/verification/check_environment.py
d=$(mktemp -d "$PWD/../sv-run.XXXXXXXX")
q=scripts/verification/independent_qualification
mkdir "$d/original"
git archive d1d1a337790e8afb215a5d7fc122393bff85b7c4 | tar -x -C "$d/original"
python3 "$q/corpus.py"
python3 "$q/experiment.py" "$d/native"
python3 "$q/experiment.py" "$d/before" --replay "$d/native" --tool "$d/original/scripts/verification/verify_kicad_source.py"
python3 "$q/experiment.py" "$d/after" --replay "$d/native"
for run in before after; do
  python3 "$q/measure.py" "$d/native" "$d/$run" "$d/$run-summary"
done
python3 "$q/grid.py" --native "$d/grid"
python3 "$q/grid.py" --native "$d/grid" --out "$d/grid-after"
python3 "$q/benchmark.py" "$d/native" "$d/original" "$d/serial"
python3 scripts/verification/verify_kicad_source.py --self-test "$d/legacy" --output "$d/legacy.json"
python3 -m unittest discover -s scripts/verification -v
python3 scripts/verification/validate_kicad_structure.py
git diff --exit-code d1d1a33 -- hardware engineering/architecture
```

For the original grid run, replay the same `grid` directory from an
archive of 465fcc6 using its grid script and a new output path. Compare
semantic results across fresh runs. Paths, capture times, report hashes
and process timings vary. Preserve each native directory, including failed
command logs. The separate synthetic archive `C02SV_raw_evidence.zip`
contains the original and corrected experiment records and SHA256SUMS.
Its SHA-256 is `b597bcad0fe3d65635664454e91057e246edc308dc4fdbaa8139a64acfd49b0a`.
Controlled material is excluded.
