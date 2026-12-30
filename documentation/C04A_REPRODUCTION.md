# ORION-X64 REV-A · C04-A private inspection

**Provisional alignment. Gate 9 HOLD.** This inspection depends on a simplified
NVIDIA SKU0 export. It cannot determine the installed module connector, axial
contact engagement, thermal load, production fit or safe component heights.
No hardware, attachment to KiCad, purchase or fabrication is approved.

## Open and measure

Extract the entire private ZIP into an empty local directory. On Linux,
run `sha256sum -c SHA256SUMS` there. Keep the archive and all extracted
geometry private. All measurements below use millimeters.

1. Open ORION-X64-C04A-Mechanical-Inspection.FCStd in FreeCAD 1.0.0.
   Select the first item, **Adjust separation (mm)**, internal name
   Study. In Data → Reference set **Separation**. Recompute after
   changing it. Try 7.85, 7.87, 8.00, 8.15 and 8.53. Restore 8.00 for
   nominal comparison. Save experiments to a separate copy.
2. The original geometry moves with its module frame M, occurrence S and
   upper reference T. Toggle the original geometry off to see the projected
   lands. Toggle the thermal face separately for inspection. B and A share
   the lower left reference axis. F and the conceptual C origin coincide
   with J3. The axes and projected footprints never follow the module.
   No macro or original STEP is needed to edit the inspection document.
3. Open ORION-X64-C04A-Viewer.html in a local WebGL2 browser that permits
   local HTML. Three.js and the GLB are embedded. No network dependency.
   Drag to orbit, right-drag or Shift-drag to pan, scroll to zoom.
   Reset camera returns to isometric. Fit assembly preserves the viewing
   direction. Select a separation preset or drag the slider.
   Compare B center to PCB, J3 to S, MEC17 to MEC16 or any pad IDs.
   Distances use analytical coordinates. For J3 to S the Z difference
   equals d, so read the Y component for the −0.005 lateral offset.
   The exploded view adds a display offset of 24 mm only. Turn it off
   when comparing the measured line with the rendered length.
4. The standalone GLB is a nominal rendering in meters with Y up,
   mapping B millimeters to (X,Z,−Y)/1000. The carrier plane and disks
   are mathematical overlays. Use the native B-rep and recording tables
   for engineering measurements. The plate book has ten sheets. A–A
   and B–B are true cuts at the indicated M coordinates. Values are
   dimensioned, independent of page printing size.

## Reproduce in a fresh private directory

Use the repository's scripts/mechanical on branch work. The four main
input paths below are external, authorized, hash-checked files. Use the
supplied module p3701-sku0-simplified.stp, P3737_A05_ValorODB_database.zip,
the private C03-D qualified/physical/reference.csv and the directory of
the unpacked Three.js npm package version 0.160.0 (MIT license embedded).
Do not download an alternate module or regenerate the footprint.
The reference.csv SHA-256 is
`c745f35a1a1be727ef6ab00b07afbb9bb74252be11738b3d6027407df0d4be58`.

Use Python with NumPy, Pillow, ReportLab, PyMuPDF and Playwright with
Chromium. The separate FreeCAD interpreter needs FreeCAD 1.0.0, OCCT
7.8.1, NumPy and FreeCADGui. On Debian set CAD_LIB to the FreeCAD lib
directory, CAD_PART to its Mod/Part directory, CAD_PY to /usr/bin/python3
and FONTS to a directory with DejaVuSans.ttf and DejaVuSans-Bold.ttf.
Run from the repository root, with ROOT set to a new absolute private
path and STEP, ODB, LEDGER and THREE set to the four inputs above.

```bash
set -eu
umask 077
S=scripts/mechanical
P=ORION-X64-C04A
O="$ROOT/delivery"
mkdir -p "$O" "$ROOT/staging" "$ROOT/profile"
cad_python() {
  PYTHONPATH="$CAD_LIB:$CAD_PART:$S" FREECAD_USER_HOME="$ROOT/profile" \
    QT_QPA_PLATFORM=offscreen "$CAD_PY" "$@"
}
cad_python "$S/inspect_module_step.py" "$STEP" "$O/inspection.json"
python3 "$S/solve_rigid_registration.py" "$O/inspection.json" "$ODB" "$O/$P-Coordinate-Frames.json"
python3 "$S/evaluate_vertical_stack.py" "$O/stack.json"
cp "$O/"*.json "$ROOT/staging/"
cad_python "$S/generate_private_inspection.py" "$STEP" "$LEDGER" "$ROOT/staging" "$ROOT"
cad_python "$S/finish_assembly.py" "$ROOT/staging/$P-Mechanical-Inspection.FCStd" "$ROOT/grouped.FCStd"
python3 "$S/build_viewer.py" "$ROOT" "$O" "$THREE"
python3 "$S/render_views.py" "$O" "$(command -v chromium)" "$ROOT/plates" all
cp "$ROOT/plates/browser.json" "$ROOT/plates/$P-Controls.png" "$O/"
python3 "$S/native_preview.py" "$ROOT/grouped.FCStd" "$ROOT/plates/$P-Isometric.png" "$O/$P-Mechanical-Inspection.FCStd"
python3 "$S/draw_registration.py" "$ROOT" "$ROOT/plates" "$O" "$FONTS"
cad_python "$S/check_native.py" "$O/$P-Mechanical-Inspection.FCStd" "$STEP" "$LEDGER" "$ROOT/Native tests"
cp "$ROOT/Native tests/native.json" "$O/native-validation.json"
python3 "$S/validate_registration.py" "$ROOT" "$O" "$LEDGER"
```

Headless Qt can report a missing OpenGL framebuffer. The thumbnail tool
replaces only the blank preview with the rendered CAD isometric. All
engineering and GUI records in the document remain byte-identical.
The managed browser disallowed direct file navigation during validation.
The harness loaded the HTML bytes into an offline Chromium tab and checked
for zero requests. This verifies the embedded application. Local browser
policy and GPU support still govern direct opening.

For a new package, verify the authorized source digests against sources.json
and the original repository records, then include that provenance file
and this document as README.md. Add fresh test evidence and current
constraints. Run `python3 scripts/mechanical/package_private.py "$O" "$ROOT/ORION-X64-C04A-Mechanical.zip" "$ROOT/Portable test"`.
Run check_native.py on the extracted FCStd with a fresh test directory,
and render_views.py on the extracted folder with a new output directory
and mode test. Keep all outputs outside the repository. Archive ordering
and timestamps are fixed. FreeCAD document metadata, mesh ordering and
graphics drivers can affect regenerated bytes. Compare the calculated
datums, topology, triangle buffers, test results and dimensions for each
build. Use SHA256SUMS to check the delivered artifact itself.
