# C03-C · Private inspection only

This task authorizes the isolated P3737 A05 J3 geometry inspection.
Keep all populated inputs and outputs outside the repository. The
original C03-B contract and production Gate 9 hold remain unchanged.

## Recovered Linux launch configuration

Use this only for the extracted Debian installation in this Cloud workspace.
The system install includes 9.0.2 plugins. Selecting just the 10.0.9
executable allowed the GUI to load an incompatible shared object.
The recovered crash trace entered both libkicommon.so.9.0.2 and
libkicommon.so.10.0.9. KiCad 10.0.9 common/paths.cpp,
GetStockPlugins3DPath, uses APPDIR to find its matching plugin directory.
The tested root yields /workspace/kicad10/usr/lib/x86_64-linux-gnu/kicad/plugins/3d.
Do not change system plugins or global tables.

In a desktop Bash session, define PRIVATE_CONFIG as a fresh private copy
of the pinned configuration directory and PROJECT as a disposable copy
of the inspection project. Never open the preserved run1 for editing.

```bash
source /workspace/kicad10/activate
export XDG_CONFIG_HOME="${PRIVATE_CONFIG:?}"
export PYTHONPATH=/workspace/kicad10/usr/lib/python3/dist-packages
export APPDIR=/workspace/kicad10
export KICAD_STOCK_DATA_HOME=/workspace/kicad10/usr/share/kicad
export PYTHONFAULTHANDLER=1 LIBGL_ALWAYS_SOFTWARE=1
cd "${PROJECT:?}"
/workspace/kicad10/usr/bin/pcbnew ORION-Footprint-Inspection.kicad_pcb
```

These settings are specific to the Cloud installation. Windows users
should use the installed KiCad 10.0.9 application and the ZIP guide.

## Replay under separate private inspection authorization

For the existing package follow [the Windows guide](C03-C_WINDOWS.md).
Use the preserved originals for comparisons only. Build into a fresh
private directory outside Git. Set BASE to that directory, GEO to the
verified C03-B geometry directory, SYM to the frozen C02-C.1 symbol
file and CONTACTS to the private C03-A2 contact comparison CSV.
Start at repository root. The system Python must use KiCad 10.0.9
bindings. The analysis Python needs Shapely 2 and PyMuPDF, the drawing
tool needs Inkscape and DejaVu Sans. Keep all plot scratch data private.

```bash
set -eu
umask 077
source /workspace/kicad10/activate
export APPDIR=/workspace/kicad10 KICAD_STOCK_DATA_HOME="$K/share/kicad"
g=scripts/generation
v=scripts/verification
export PYTHONPATH="$g:$v:$BASE/deps"
native_python() {
  PYTHONPATH="$K/lib/python3/dist-packages:$g:$v" /usr/bin/python3 "$@"
}
test "$(kicad-cli version)" = 10.0.9
name=ORION-Footprint-Inspection
for run in 1 2
do
  dir="$BASE/run$run/$name"
  scratch="$BASE/stress$run"
  native_python "$g/generate_private_connector_footprint.py" --geometry "$GEO" --parent "$BASE/run$run"
  native_python "$v/verify_native_connector_footprint.py" --geometry "$GEO" --symbol "$SYM" --project "$dir"
  native_python "$v/check_connector_plots.py" --geometry "$GEO" --project "$dir" --scratch "$scratch" --stress
  python3 "$v/inspect_connector_web.py" --project "$dir" --scratch "$scratch"
  board="$dir/$name.kicad_pcb"
  layers=F.Cu,F.Mask,F.Paste,User.Drawings
  kicad-cli pcb drc --severity-all --all-track-errors --format json -o "$dir/evidence/drc.json" "$board"
  kicad-cli pcb export svg --mode-multi --page-size-mode 2 --exclude-drawing-sheet --layers "$layers" -o "$dir/evidence/" "$board"
  kicad-cli pcb export pdf --mode-multipage --layers "$layers" -o "$dir/evidence/native.pdf" "$board"
  python3 "$g/draw_native_connector.py" --project "$dir" --geometry "$GEO" --contacts "$CONTACTS"
done
native_python "$v/exercise_native_connector.py" --geometry "$GEO" "$BASE/run1/$name" "$BASE/run2/$name" > "$BASE/controls.csv"
```

For an archive replay use a verified extraction as staging. The packaging
script requires the complete evidence inventory, including original DRC
reports, seven GUI captures and review summaries. New runs require new
evidence and review before packaging. Never represent earlier screenshots
as a new run. The second build in C03-C used the same shared session
evidence with its own native files, plots, readback and drawings.

```bash
(cd "$STAGING" && sha256sum -c SHA256SUMS)
python3 "$g/package_native_connector.py" "$STAGING" "$BASE/new-delivery"
(cd "$BASE/new-delivery" && sha256sum -c SHA256SUMS)
unzip -q "$BASE/new-delivery/$name.zip" -d "$BASE/new extraction"
(cd "$BASE/new extraction/$name" && sha256sum -c SHA256SUMS)
```

Compare full hashes against the matching build. For independent builds
compare UUID-normalized source and the readback and flash ledgers.
UUIDs, dated exports and PDF or ZIP metadata can change. Never infer
acceptance from the number of plotted objects alone.
