# C04-B1 verification

Use a fresh private directory outside Git, restricted to the engineer. This
is a reference audit for the pinned data set. Use normal Python with
assertions enabled. Rebuilding a study is a separate operation from
checking the delivered ZIP. For the latter, extract into an empty private
folder and run `sha256sum -c SHA256SUMS` there. The ZIP includes the
independent checks and measured data but no original CAD or vendor PDFs.

## Inputs

Set I to a private directory containing disposable copies of all 21 files
listed in C04-A sources.json (including the extracted STEP), base.zip
(the C04-A Mechanical archive), and reference.csv (the C03-D physical
reference). Compare with input-digests.json before execution. Extract
trusted copies of the C04-A, C03-B Geometry and C03-C Footprint Inspection
packages under I/base, I/model and I/artwork. Keep the latter's
ORION-Footprint-Inspection directory. Verify all three SHA256SUMS files
in their own directories. O must be an empty evidence directory in a new
private run folder. Native scratch copies and the ZIP are written in its
parent. Nothing should be run against the canonical files.

## Replay in this cloud environment

Use Python 3.12 with CadQuery 2.7, OCP 7.8, NumPy, openpyxl, ReportLab,
DejaVu Sans and PyMuPDF. Use system Python separately for FreeCAD 1.0
and activated KiCad 10.0.9. Starting at the repository root with I and O set,

```bash
set -eu
umask 077
source /workspace/kicad10/activate
export I O
v=scripts/verification
s=$v/c04b1
python3 "$s/inspect_step.py"
python3 "$s/registration.py"
PYTHONPATH=/workspace/kicad10/usr/lib/python3/dist-packages /usr/bin/python3 "$s/kicad.py"
PYTHONPATH=/usr/lib/freecad/lib /usr/bin/python3 "$s/native.py"
python3 "$s/frames.py"
python3 "$s/drills.py"
python3 "$s/tolerances.py"
PYTHONPATH=/usr/lib/freecad/lib /usr/bin/python3 "$s/clearance.py"
python3 "$s/retry.py"
PYTHONPATH=/usr/lib/freecad/lib /usr/bin/python3 "$s/witness.py"
PYTHONPATH=$v python3 -m c04b1.controls
PYTHONPATH=$v python3 -m unittest test_c04b1
python3 "$s/report.py"
PYTHONPATH=$v python3 -m c04b1.package
```

The report is specific to these reviewed results. Check dimensions and
source assumptions if any input changes. New native save timestamps and
ZIP metadata can change hashes. The script checks the expected limitations
of the original Boolean run. Review changes in kernel behavior before
reinterpreting any result. The regression entry point uses an unpopulated
summary fixture. The private invocation applies the same controls to the
measured evidence and validates all cycles. These are computational checks.

For the full repository suite with the retained private prerequisites,
use these environment bindings after activation from the repository root.

```bash
export C02B_SOURCES=/workspace/sv
export A06C_FILES="$C02B_SOURCES/files"
export C02A_REVIEW="$C02B_SOURCES/history/review"
export C02A_PLAN="$C02B_SOURCES/architecture"
export C02V_POLICY="$C02B_SOURCES/policy"
export C02B_MANIFEST=/workspace/c02b-manifest-Frozen
export C02B_NATIVE=/workspace/c02b-native-C02C1B
PYTHONPATH=scripts/verification:scripts/generation:/workspace/c03b/deps \
  python3 -m unittest discover -s scripts/verification -p 'test_*.py' -v
python3 scripts/verification/check_preview_containment.py --guard-production
python3 scripts/verification/validate_kicad_structure.py
```
