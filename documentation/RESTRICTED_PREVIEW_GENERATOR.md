# C02-G · Reproduce the disposable synthetic preview

Run from the repository root on `work`. The [contract](../engineering/architecture/preview/PREVIEW_CONTAINMENT_CONTRACT.md)
fixes one synthetic profile. The [generator](../scripts/generation/generate_restricted_preview.py)
takes only an output path. It reads the hash-pinned synthetic inventory.
The [checker](../scripts/verification/check_preview_containment.py) has its
own native grammar, coordinate rules, ownership checks and allowlist.
Keep the review inputs separate from generated data. Never substitute a
module mapping or register the inspection library in a design.

## Toolchain

Use [KiCad setup](KICAD_SETUP.md) if the isolated installation is absent.
This run used Python 3.12 with PyMuPDF 1.26.6 (`fitz`). The generator uses
only the standard library. The native steps use the CLI. The separate
binding probe needs the explicit Python path below. A bare system Python
can import KiCad 9 even after activation.

```bash
set -e
umask 077
git status -sb
test "$(git branch --show-current)" = work
source /workspace/kicad10/activate
python3 scripts/verification/check_environment.py
test "$(which kicad-cli)" = /workspace/kicad10/usr/bin/kicad-cli
test "$(kicad-cli version)" = 10.0.9
PYTHONPATH=/workspace/kicad10/usr/lib/python3/dist-packages /usr/bin/python3 -c 'import pcbnew; print(pcbnew.__file__); assert pcbnew.GetBuildVersion().split("+")[0] == "10.0.9"'
for dir in "$KICAD10_SYMBOL_DIR" "$KICAD10_FOOTPRINT_DIR"; do
  test "$dir" = "/workspace/kicad10/usr/share/kicad/${dir##*/}"
  test -d "$dir"
  zcat "/workspace/kicad10/usr/share/doc/kicad-${dir##*/}/changelog.Debian.gz" | head -1 | grep 10.0.9
done
python3 -c 'import fitz; print(fitz.VersionBind)'
kicad-cli sch erc --help
kicad-cli sch export --help
kicad-cli sym export svg --help
```

## Build, qualify and inspect

Use a writable, trusted `/workspace` parent with no concurrent edits.
Choose fresh direct children with the exact prefixes and 1–32 alphanumeric
ID characters. Existing destinations are refused. Leave both input trees
closed in the editor. Capture operates on a temporary copy to contain
KiCad user state. Use this block in the same shell as preflight.

```bash
run=$(python3 -c 'import uuid; print(uuid.uuid4().hex[:16])')
first=/workspace/c02g-preview-${run}A
second=/workspace/c02g-preview-${run}B
evidence=/workspace/c02g-evidence-$run
kit=/workspace/c02g-package-$run
log=$(mktemp -d /workspace/c02g-log-XXXXXXXX)
v=scripts/verification
python3 "$v/check_preview_containment.py" --guard-production
for project in "$first" "$second"; do
  python3 scripts/generation/generate_restricted_preview.py --out "$project"
done
diff -r "$first" "$second"
python3 "$v/check_preview_containment.py" "$first" --evidence "$evidence" --capture > "$log/first.json"
python3 "$v/check_preview_containment.py" "$second" --evidence "$evidence" > "$log/second.json"
cmp "$log/first.json" "$log/second.json"
python3 "$v/qualify_preview_mutations.py" "$first" "$second" "$evidence" > "$log/mutations.csv"
cmp "$log/mutations.csv" validation/C02G_mutation_results.csv
python3 "$v/package_restricted_preview.py" "$first" "$second" "$evidence" "$kit"
python3 -m zipfile -t "$kit/Synthetic-699-Preview.zip"
python3 "$v/validate_kicad_structure.py"
python3 "$v/check_preview_containment.py" --guard-production
git diff --exit-code 9388efbabd80b67f4d5d40d09323b9a131c2da14 -- hardware manufacturing
git diff --check
echo "$kit"
```

The checker returns 0 only for containment or a passing standalone guard.
On failure, inspect the first violation and the rules left NOT_RUN. Unit and
pin are null for objects without a corresponding unit or terminal. Source
inspection alone cannot qualify. Capture expects ERC exit 5 and export
exits 0. C02-S runs strictly and must retain REVIEW_REQUIRED for the
expected errors. See the [native commands and hashes](../validation/C02G_export_results.csv)
and [per-error ledger](../validation/C02G_erc_dispositions.csv). Fresh export
timestamps, absolute scratch paths, archive dates and capture hashes can
differ. Compare the two sets of **native input** hashes in the [determinism record](../validation/C02G_determinism.json).

Extract the full ZIP into a separate disposable folder. Start with
`index.html` and use contact search or the status filter. If the browser
blocks local files, serve just the extracted folder on loopback with
`python3 -m http.server 8000 --bind 127.0.0.1` from that folder.
The overview, four detail PNGs and PDF come from the schematic export.
All 30 SVGs come from the library. Open `native/Preview.kicad_pro` in
KiCad 10.0.9 only for private inspection. Editing invalidates the result.
The [review](../engineering/reviews/C02-G_CONTAINMENT_REVIEW.md) defines
the manufacturing boundary.

## Complete repository regression

The synthetic run needs no controlled data. For repository discovery use
the authorized private directories below, or restore their equivalents
with the [controlled rebuild instructions](../hardware/pinmux/electrical_policy/README.md#rebuild).
Keep historical review and corrected policy inputs separate. Never copy
them to the inspection kit. Missing inputs produce skips.

```bash
export A06C_FILES=/workspace/sv/files
export C02A_REVIEW=/workspace/sv/history/review
export C02A_PLAN=/workspace/sv/architecture
export C02V_POLICY=/workspace/sv/policy
python3 -m unittest discover -s scripts/verification -v
```
