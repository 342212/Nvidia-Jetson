# ORION-X64 · Private preview reproduction

The current generator produces `ORION-AGX-Orin-Preview-C02-C.1.zip`.
The C02-B.1 manifest and symbol library are unchanged. C02-C.1 moves sheet
captions and rows clear of the default A1 worksheet. Use matching
generator, checker and evidence versions. For historical C02-B inspection
use all tooling and instructions from `37dafa75abb1548fc918a20933e2af495b3025dd`
in a separate checkout. Preserve the original archive and its checksums.

This procedure is for the authorized owner's isolated inspection only.
No production table, circuit, PCB, firmware or manufacturing changes.
Keep all populated files outside the repository. Do not redistribute.
Run from the project repository on branch `work` with KiCad 10.0.9,
Python 3.12, PyMuPDF 1.26.6 and the controlled regression dependencies.

## Preconditions

Use the project preflight in VALIDATION.md, including the explicit
binding path. Activation alone does not redirect the system Python binding.
Use an owner-only workspace and no concurrent modifications. The parent
must be a trusted writable /workspace. Use a fresh identifier for each run.
The preview commands accept only direct private children with the specified
prefixes followed by 1 to 32 alphanumeric characters. Existing output
directories and aliases are refused.

Restore the authorized historical and corrected datasets following
hardware/pinmux/electrical_policy/README.md and
engineering/architecture/symbol/README.md. The command below assumes a
previously restored tree at /workspace/sv. Supply its equivalent if needed.
The historical snapshot belongs under history/source, the pinned A06-V
extracts under history/review and the corrected checkout under current.
Keep private architecture, policy and originals in architecture, policy
and files respectively. Never substitute historical links for current links.
The five original and seven snapshot hashes in the C02-SV regression
register and the supplemental independent extracts must match. A mismatch
requires review. Never update the pins automatically.

## Run in one Bash session

```bash
set -e
umask 077
git status -sb
test "$(git branch --show-current)" = work
source /workspace/kicad10/activate
v=scripts/verification
python3 "$v/check_environment.py"
test "$(which kicad-cli)" = /workspace/kicad10/usr/bin/kicad-cli
test "$(kicad-cli version)" = 10.0.9
PYTHONPATH=/workspace/kicad10/usr/lib/python3/dist-packages /usr/bin/python3 -c 'import pcbnew; print(pcbnew.__file__); assert pcbnew.GetBuildVersion().startswith("10.0.9")'
for dir in "$KICAD10_SYMBOL_DIR" "$KICAD10_FOOTPRINT_DIR"; do
  test -d "$dir"
  zcat "/workspace/kicad10/usr/share/doc/kicad-${dir##*/}/changelog.Debian.gz" | head -1 | grep 10.0.9
done
export C02B_SOURCES=/workspace/sv
d=$C02B_SOURCES
export A06C_FILES="$d/files" C02A_REVIEW="$d/history/review"
export C02A_PLAN="$d/architecture" C02V_POLICY="$d/policy"
db="$d/current/hardware/pinmux/connector/orion_connector.sqlite"
req="$d/current/engineering/requirements/database/orion_requirements.sqlite"
python3 "$v/check_preview_containment.py" --guard-production
python3 "$v/validate_connector_db.py" --files "$A06C_FILES" --out "$d/current"
python3 "$v/validate_symbol_architecture.py" --review "$C02A_REVIEW" --private "$C02A_PLAN" --database "$db"
python3 "$v/validate_electrical_policy.py" --files "$A06C_FILES" --review "$C02A_REVIEW" --architecture "$C02A_PLAN" --private "$C02V_POLICY" --database "$db" --requirements "$req"
id=$(python3 -c 'import uuid; print(uuid.uuid4().hex[:16])')
export C02B_MANIFEST=/workspace/c02b-manifest-$id
export C02B_NATIVE=/workspace/c02b-native-${id}A
native=/workspace/c02b-native-$id
evidence=/workspace/c02b-evidence-$id
dest=/workspace/c02b-package-$id
python3 "$v/verify_orin_preview_manifest.py" "$d" "$C02B_MANIFEST"
for run in A B; do
  python3 scripts/generation/generate_orin_private_preview.py "$C02B_MANIFEST" "$native$run"
  python3 "$v/orin_native_evidence.py" "$C02B_MANIFEST" "$native$run" "$evidence$run" --capture
done
diff -r "${native}A" "${native}B"
python3 "$v/package_orin_preview.py" "$C02B_MANIFEST" "${native}A" "${native}B" "${evidence}A" "${evidence}B" "$dest"
python3 -m unittest discover -s "$v" -v
python3 "$v/validate_kicad_structure.py"
python3 "$v/check_preview_containment.py" --guard-production
git diff --exit-code de9d95a0eee2f56709fc11a340c399fa0c69418b -- hardware manufacturing
git diff --check
echo "$dest"
```

Omit --capture only to verify existing private evidence. The packaging
step audits both builds, checks every archived digest, extracts the ZIP,
relocates its four native files together and replays all native operations
from that copy. Require a successful portability.json before delivery.
Verify the extracted archive using `sha256sum -c SHA256SUMS` in its root.
Open index.html locally. If file URLs are disabled, serve only the private
extracted folder temporarily on loopback in the authorized environment.
Never expose this viewer as a public site.

Native library, project, table and schematic hashes must match exactly.
Export dates, temporary source paths, capture hashes and ZIP metadata can
change. Retain the original reports. ERC exit 5 and strict source exit 1
are expected only for individually reconciled opens under this profile.
Any new diagnostic, missing hold, altered source, failed guard, assignment
or unverified mapping prevents qualification. Re-run the independent
checks after changes. Never relax the synthetic C02-G contract to load
this module. No electrical or manufacturing release is granted.
