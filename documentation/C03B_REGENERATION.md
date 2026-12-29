# ORION-X64 · C03-B reference inspection

**Private reference geometry only. No production, fabrication or ordering.**
Keep the populated package and source data outside Git.

## Inspect the private delivery

After extraction run `sha256sum -c SHA256SUMS` in the package root.
Open ORION-X64-Connector-Geometry.html with a browser that allows local HTML.
No network, libraries or workspace paths are needed to view it. If local
HTML is disabled, use the standalone A3 vector PDF and drawings directory.
The engineering summaries, input contract, portable code and scope of
verification are under replay/. The original project repository contains
the wider engineering history and regression suites.

- The front view stays fixed. Select a physical frame for pointer coordinates,
  numerical searches and measurements. Try A3, M:L3 or −28.5,7.7 in H
  (type a normal keyboard minus). Zoom to reveal IDs. Logical A/B matrix
  indices are in the mapping table and have no length units.
- Select a pad, press **Measure two** and select a second pad. Values use
  center coordinates, independent of zoom. Board continuity applies only
  to the clipped top image. A disconnected window does not rule out a
  connection elsewhere. Select regions or full artwork independently.
- mechanical/connector/geometry contains the authoritative isolated model.
  Integer nm are primary. Mask disks are openings. Empty probes are neither
  copper nor holes. No electrical connectivity follows from the geometry.
- analysis contains private per-site comparisons, nearest sites, all minimum
  ties, test mutations and polygon measurements. Region and union WKB files
  use front-local H in mm. Display paths are simplified for viewing only.
  An NA entry denotes unavailable evidence. No paste Gerber was supplied.
- inspection contains offline browser screenshots and checks, rendered
  page previews, vector checks and a stock KiCad margin test. The PNGs
  are review aids. Consult the vector sheets for enlargements.

## Rebuild in an authorized private environment

Use the repository root or the extracted replay/ directory as the working
directory. The reference run used Python 3.12, jsonschema 4.26.0, openpyxl
3.1.5, PyMuPDF 1.26.6, gerbonara 1.5.0, shapely 2.1.2, Inkscape 1.4,
DejaVu Sans, Playwright 1.62.0 and Chromium 156. Set CHROMIUM if the browser
is outside PATH. Use a fresh private output directory outside the code tree.
Record hashes before replay. Keep the delivered files unchanged.

For a full reconstruction supply the following separately retained inputs.
Original licensed files are excluded from the delivery.

- A2 directory with ORION-X64-C03-A2-private.zip, the ten source aliases
  below and the plain text file named `names` containing these same lines.
- A3 directory with ORION-X64-C03-A3-private.zip.
- DG file with the original NVIDIA DG-10653-001 v1.81, including the
  embedded workbook. Exact input hashes are in geometry_manifest.json.

```text
B.xlsx P3737_A05_BOM.xlsx
A.zip P3737_A05_Allegro_layout_ascii_extract.zip
O.zip P3737_A05_ValorODB_database.zip
G.zip P3737_A05_Gerber_files.zip
L.zip P3737_A05_Allegro_layout.zip
C5.pdf 2048430001_sd.pdf
C8.pdf 2034560003_sd.pdf
T.pdf P3737_A05_PCB_stackup.pdf
D.pdf P3737_A05_PCB_assembly_drawing.pdf
S.pdf P3737_A05_Concept_schematics.pdf
```

Set A2, A3, DG and OUT to the corresponding paths before running Bash.

```bash
set -eu
umask 077
g=scripts/generation
v=scripts/verification
args=(--a2 "$A2" --a3 "$A3" --dg "$DG" --out "$OUT")
python3 "$g/build_connector_geometry.py" "${args[@]}"
python3 "$v/validate_connector_geometry.py" "${args[@]}"
python3 "$v/exercise_connector_geometry.py" "${args[@]}"
python3 "$v/compare_connector_reference.py" "${args[@]}"
python3 "$v/check_connector_clearances.py" "${args[@]}"
```

To render without the original sources, copy the verified mechanical/
and analysis/ subdirectories from the package into a fresh OUT instead.
Keep the same g and v definitions. To repeat visual tests, run the
following in the same environment.

```bash
python3 "$g/render_connector_geometry.py" --out "$OUT"
python3 "$g/draw_connector_geometry.py" --out "$OUT"
python3 "$v/check_connector_drawings.py" --out "$OUT"
python3 "$v/check_connector_viewer.py" --out "$OUT"
```

The optional `check_kicad_margin_inheritance.py` probe requires the
10.0.9 pcbnew bindings and stock footprint library. Use the Python
interpreter matching those bindings. It exercises an existing stock
part in memory. C03-B never generates a KiCad footprint. Recheck any
future native serialization and effective apertures independently.
