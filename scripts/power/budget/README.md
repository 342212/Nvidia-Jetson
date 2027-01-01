# ORION-X64 · D01-B power study

REV-A, commercial AGX Orin 64GB. Only the calculations are software-verified. Gate 8 FAIL and Gate 9 HOLD. Treat the ZIP and every populated result as private. Keep original files read-only. Use a new private directory for each replay. No release or procurement.

## Read the package

Check the outer SHA256SUMS in the delivery directory. Unpack Evidence.zip in an empty directory. From that directory run `sha256sum -c SHA256SUMS`. It covers all other payloads, including an exact copy of Simulation.zip. Inside a fresh extraction of Simulation.zip run `sha256sum -c SHA256SUMS` and `sha256sum -c ORIGINAL.SHA256SUMS`. The latter covers the earlier subset. All 18 plates are in the PDF. T1 and T2 are also in R1/Transient-Plates.pdf within Simulation.zip.

* Open Power-Explorer.html locally with JavaScript enabled and no network. Change scenario, tier, parameters or permitted load groups. Restore resets groups. Reset restores the baseline. Alternative groups are hypothetical. Source controls are unavailable during storage-only operation. Browser policy may prohibit local file navigation.
* Open a disposable workbook copy. Read its instructions and workbook checks in engineering/power/budget/WORKBOOK_QA.md. Use the indicated input cells. Recalculate after changes. Missing data or #N/A invalidates the dependent projection. Only LibreOfficeDev was tested.
* Scenarios.csv joins the 31 definitions to the 1,068 DC rows. Use scenario, point, voltage_V and temperature_C as a key against Thermal-Budget.csv. S22 targets 50 °C. S19 and S20 have no source. UNKNOWN differs from an excluded load or an inapplicable plane. The sensitivity sets are illustrative. Read OWNER_REQUIREMENTS, PROFILE_REVIEW, ENGINEERING_ASSUMPTIONS and SOURCE_APPLICABILITY under engineering/power/budget. The 41 unimplemented project sheets are unchanged inventory witnesses for the standalone tests. These copies do not constitute a KiCad project. Vendor originals are excluded.
* The evidence directory contains the loss sweeps, per-contact studies, thresholds and thermal exceptions. audit contains original, failed and corrected independent controls. Spreadsheet failures are recorded in checks/precheck.json and checks/qa.json. Only the final verified workbook is supplied. The full repository run is recorded in checks/full.log. See engineering/reviews and validation for the computational review. The subsequent final decision is in the repository at engineering/reviews/D01-B_POWER_BUDGET_REVIEW.md.

## Replay

Run with normal assertions on Python 3.12 from the extracted evidence root or a matching work checkout. Use SciPy, NumPy, PyMuPDF, ReportLab, Open Sans, Playwright with Chromium, openpyxl, XlsxWriter, lxml, LibreOffice and ngspice 47 for their respective stages. No vendor files are required for these commands. Compare generated tables with the sealed copies and preserve discrepancies.

```bash
set -eu
umask 077
export W=$(mktemp -d)
export O="$W/calculations" X="$W/results"
mkdir "$O" "$X"
S=scripts/power/budget
python3 -m unittest discover -s scripts/verification -p 'test_d01b*.py'
for script in model margins distribution distribution_bounds thermal explorer
do
    python3 "$S/$script.py"
done
python3 "$S/check_explorer.py"
unzip -q ORION-X64-D01B-Simulation.zip -d "$W/simulation"
python3 "$S/pulses.py" --replay "$W/simulation" --out "$W/replayed"
```

For an optional new solver run use `python3 "$S/transients.py" --out "$W/newsolver" --without-reference`. This excludes the D01-A private detector join. Retain original rejected grids and tolerances. The simulation is a set of generic circuit checks with no installed protection or device behavior.

For independent validation follow engineering/reviews/D01-B_INDEPENDENT_VERIFICATION.md. Recreate the staged file layout for the R2 checks and report as follows, continuing in the same shell.

```bash
mkdir "$W/cp3" "$W/cp4" "$W/cp7" "$W/r1sim"
cp -r audit "$W/"
cp engineering/power/budget/OPERATING_SCENARIOS.csv "$W/cp3/"
cp evidence/budget.csv "$W/cp4/"
cp ORION-X64-D01B-Thermal-Budget.csv evidence/thermal-limits.csv "$W/cp7/"
cp ORION-X64-D01B-Simulation.zip "$W/simulation/R1/Transient-Plates.pdf" "$W/r1sim/"
mkdir "$W/sim"
cp "$W/simulation/hold.csv" "$W/sim/"
python3 "$S/final_review.py"
python3 "$S/report.py"
```

The packaging tool is for the retained workspace only. With W pointing at the original private D01-B directory, O at its evidence folder and X at its r2 folder, run `python3 scripts/power/budget/package.py`. It creates a new private staging and verification directory without replacing any snapshot. For recovery consult project-management/D01B_RECOVERY.md on work, verify each cp manifest and prefer the sealed 8B delivery. Never regenerate missing supplier evidence from an estimate.
