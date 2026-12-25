# REV-A validation

[Audit evidence](engineering/reviews/A04-R_REPOSITORY_AUDIT.md) covers the
repository, source extraction and tool behavior. No ORION-X64 ERC, DRC,
simulation or physical test has run. The [A04-R inventory](validation/A04-R_environment.json)
records isolated controls. The empty-board outline error is expected only
on that disposable input.

## Before engineering work

Use the existing work branch. Inspect status and follow [setup](documentation/KICAD_SETUP.md)
if the isolated installation is absent. Stop if any check fails.

```bash
git status
source /workspace/kicad10/activate
python3 scripts/verification/check_environment.py
which kicad-cli
kicad-cli version
PYTHONPATH=/workspace/kicad10/usr/lib/python3/dist-packages /usr/bin/python3 -c 'import pcbnew; print(pcbnew.__file__, pcbnew.GetBuildVersion())'
for dir in "$KICAD10_SYMBOL_DIR" "$KICAD10_FOOTPRINT_DIR"; do
  echo "$dir"
  test -d "$dir" || break
  zcat "/workspace/kicad10/usr/share/doc/kicad-${dir##*/}/changelog.Debian.gz" | head -1
done
```

Require CLI 10.0.9, binding build 10.0.9+1 and 10.0.9 symbols and footprints
under /workspace/kicad10/usr. The checker alone accepts major version 10.
Begin A07 cleanly. Never copy the A03 distribution fixture into the project.

## Repository checks

Check the ten-column [register](project-management/TASKS.csv) for unique IDs,
valid dependencies and consistency with the current handoff. Verify local
links, CSV row widths and JSON parsing. Inspect staged paths and run
`git diff --cached --check`. Keep project test plans under validation/test-plans/
and separate physical results from software checks.
