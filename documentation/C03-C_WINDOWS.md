# ORION-X64 REV-A · J3 private KiCad inspection

**PRIVATE ENGINEERING INSPECTION · REFERENCE GEOMETRY ONLY**
**NOT PRODUCTION QUALIFIED · NOT FOR FABRICATION**

This is the editable P3737 A05 C8 reference for Molex 203456-0003.
Keep this package private. No commercial mate, wiring, ordering, assembly
or manufacturing is approved.

## Windows 11 · KiCad 10.0.9

1. Use **Extract All**. Keep the project, fp-lib-table and .pretty
   directory together. Keep an untouched copy. Use a duplicate for edits.
2. Open ORION-Footprint-Inspection.kicad_pro in KiCad 10.0.9. Use the
   installation's normal libraries. No global registration is needed.
3. In the project tree double-click the matching .kicad_pcb. Move the
   pointer over the PCB Editor canvas and use Ctrl+Home to frame J3.
   Expect 699 pads, zero tracks, vias and nets.
4. Select J3 and press Ctrl+E for Footprint Editor. Choose **Open in
   library** to inspect ORION_PRIVATE_FOOTPRINT. The board instance
   and library file are separate editable copies.
5. Hover over the lower-left A3 pad and press E. Choose the pad if
   prompted. Cancel after inspection. Use sheet 02 for NVIDIA IDs and
   sheet 09 for the separate Molex numbering.
6. Confirm circular SMD, front copper, 0.500 mm diameter, no net.
   Local A3 is (−28.500, +7.700) mm. Board A3 is (71.500, 82.700) mm.
7. Inspect F.Mask and F.Paste in Appearance. Select the pad and scroll
   Properties to Overrides. A3 mask expansion is +0.050 mm, F31 is
   +0.025 mm. Paste distance and ratio must both stay explicitly zero.
   The dialog may show a blank field. Check the sidebar and native
   fields. Keep the board minimum mask web at zero. Sheets 03–05 and
   evidence/native.pdf show effective layers.
8. J3 is front, 0°, at (100, 75) mm. The local axes cross at (0, 0).
   The array center lies 0.200 mm below this pivot. Do not recenter.
   User.Drawings carries reference markings only.
9. Inspect the design rules report in evidence/final.json. Expect an
   absent outline error and missing courtyard warning. Do not waive
   either or add invented geometry. The trial used KiCad defaults.
   drc.json and run2.json preserve the two original runs.
10. Keep all pads isolated, including 38 reserved sites. Do not assign
    nets, import schematics, route, add production libraries or connect
    this fixture to a production project. Gate 9 remains on hold.

The drawings directory contains the ten-sheet vector PDF, SVGs and
high-resolution PNGs. Validation includes per-site readback, actual
flash dimensions, stress cases and negative tests. Files in evidence/gui
document a disposable Linux GUI session. Windows steps are guidance.

Verify SHA256SUMS before opening a working copy. In PowerShell from
the extracted project folder, this reports missing or mismatched files.

```powershell
Get-Content .\SHA256SUMS | ForEach-Object {
    $digest, $file = $_ -split '  ', 2
    if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $digest) {
        Write-Error "Mismatch in $file"
    }
}
```
