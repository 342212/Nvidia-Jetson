# D01-A | Reproduce the preliminary study

The domain register and state tables under engineering/power are authored inputs. The operating projection follows the existing EL ledger. contracts.check_evidence checks its lock and A06-P values. Review a changed source before regenerating a projection or replacing a hash. Keep populated results and worksheets outside Git. Use Python with assertions enabled.

## Public checks and SI examples

Run from the repository root with the private KiCad environment activated.

```bash
source /workspace/kicad10/activate
export V=scripts/verification S=scripts/power
python3 "$V/check_environment.py"
PYTHONPATH="$V" python3 -m unittest test_d01a
python3 "$S/domains.py"
python3 "$S/sequence.py"
export O=$(mktemp -d)
python3 "$S/examples.py"
python3 "$S/replay.py"
```

The quantity tuple is (scalar or closed interval, unit, basis). Use integers, fractions or decimal strings for exact inputs. flow.solve takes one state and an explicit selector for every active multi-parent node. Source, bus, converter, series and load records have different meanings. A bus passes voltage through. A series stage takes receiving voltage and resistance. Its computed upstream envelope must match. A converter takes output voltage, efficiency and a declared bias policy. Loads specify current or power once. The transient increment and capacitor charge fixtures are separate. An inactive load contributes nothing. An active unknown prevents a closed upstream total.

Use mode VERIFIED with a separately reviewed dictionary of evidence ID to (bounds, unit, "OPERATING"). The caller owns provenance and state applicability. The engine enforces matching records and denies the known stress and industrial IDs. SENSITIVITY permits the explicitly named synthetic inputs. Never mix alternate source capacities or add module authorization as a consumer. Results use interval bounds without correlation, ideal energy storage and prescribed contact sharing. No transient solver, regulator selection or assurance of stability is implied.

## Controlled reconstruction

Use the exact source set indexed in private source-hashes.json. The environment also retains the A06-V independent join and C02 policy under /workspace/sv. Use a new W and O. Set PRIVATE to the extracted delivery directory. The hand-reviewed worksheets are inputs. Verify their internal checksums first. Repeat visual decisions if any source changes.

```bash
umask 077
export W=$(mktemp -d /workspace/d01a-replay.XXXXXXXX)
export O="$W/evidence" I="/workspace/c04b1/Controlled inputs" B=/workspace/c04b2 P=ORION-X64-D01A
mkdir "$O"
cp "$PRIVATE/circuits.txt" "$W/"
cp "$PRIVATE"/{circuits.txt,population-review.txt,README.md} "$O/"
cp engineering/power/{POWER_SEQUENCE_STATES,POWER_SEQUENCE_TRANSITIONS,POWER_TIMING_GUARDS}.csv "$O/"
python3 "$V/check_environment.py" > "$W/env.json"
for stage in extract reference circuits population contracts qualify examples draw viewer check_viewer
do
    python3 "$S/$stage.py" || exit 1
done
```

PyMuPDF and openpyxl handle PDFs and cached worksheets. Rendered review is required for circuit function and population decisions. Reference coordinates are top-left PDF points, sheet numbers start at one. No macros run. ReportLab with Open Sans produces the ten plates. Playwright runs Chromium on the locally generated HTML offline. Inspect every plate at the export size after drawing changes. The viewer filters functional windows, with arrows for candidate supplies only. Use startup prerequisites to add interlocks to the highlighted nodes.

For full validation use the retained controlled fixtures and the full suite, keeping stdout and stderr together.

```bash
export C02B_SOURCES=/workspace/sv
export A06C_FILES="$C02B_SOURCES/files" C02A_REVIEW="$C02B_SOURCES/history/review"
export C02A_PLAN="$C02B_SOURCES/architecture" C02V_POLICY="$C02B_SOURCES/policy"
export C02B_MANIFEST=/workspace/c02b-manifest-Frozen C02B_NATIVE=/workspace/c02b-native-C02C1B
PYTHONPATH="$V:scripts/generation:/workspace/c03b/deps" python3 -m unittest discover -s "$V" -p 'test_*.py' -v > "$W/suite.log" 2>&1
```

In a second fresh directory repeat extraction through examples with just the two private worksheets. Write that second W path into the first W/replay-path and restore W and O. Run validate.py with NumPy and SciPy to compare the 12 files, guard production and write the aggregate validation record. Run package.py to verify the allowlisted ZIP, checksums and independent numerical replay. Use a disposable checkout when repeating the delivery build to preserve the recorded validation result.
