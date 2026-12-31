# C04-B2 replay

Reference inputs remain private. Start at repository root with a **new**
private run directory W outside Git. Set I to a separate folder holding
the four Molex PDFs. B is the retained C04-B1 root with Controlled inputs
and evidence subfolders, including the original three verified archive
trees. Verify B/SHA256SUMS first. POLICY is the C02-V electrical policy
CSV. Keep the pin-level outputs private. No genuine supplier model is
present. CAD metadata unit tests use fields only.

Use Python 3.12 with PyMuPDF, ReportLab and DejaVu Sans. Use the system
interpreter for the FreeCAD 1.0 copy readback. Keep assertions enabled.

```bash
set -eu
umask 077
source /workspace/kicad10/activate
export W I
export B=/workspace/c04b1 POLICY=/workspace/sv/policy/electrical_policy.csv
export O="${W:?choose a new private directory}/evidence"
mkdir -p "$O"
(cd "$B" && sha256sum --quiet -c SHA256SUMS)
export PYTHONPATH=scripts/verification
python3 -m c04b2.source
python3 -m c04b2.electrical
python3 -m c04b2.catalog
PYTHONPATH=/usr/lib/freecad/lib /usr/bin/python3 scripts/verification/c04b2/native_load.py
python3 -m c04b2.mechanical
python3 -m unittest test_c04b2 -v
python3 -m c04b2.report
python3 -m c04b2.package
(cd "$W" && sha256sum --quiet -c SHA256SUMS)
```

Use the [C04-B1 suite environment](../c04b1/README.md) for full discovery
and production guards. The packaging check independently verifies serialized
electrical arithmetic, force and moment equilibrium, PDF page bounds and
hashes after fresh extraction. A rerun can change ZIP metadata. Review all
PDF pages visually. Source and report assumptions are pinned to these
documents. Requalify any new revision separately.
