# C03-D · Independent audit on work

1. Confirmed 883830846c35233eab9aea938e69e0c00d1c12eb locally and
   remotely. Original C03-C downloads in /workspace/c03c/resume/downloads
   are unchanged. Matched the two requested hashes and all six delivery
   hashes, internal manifests, embedded files and semantic digest.
   Verified all ten C03-A2 source digests, AS A3, both symbol archives,
   C03-A2/A3 private ZIPs and both C03-B archives. No missing audit input.
   Preserved private hashes in /workspace/c03d/input.sha. Extracted the
   actual ZIP into original/ there. Source files stay out of Git.

   Checkpoint 1 ran scripts/verification/c03d/physical.py with /workspace
   and a private directory containing original/ as arguments. See
   /workspace/c03d/qualified/physical for all sites, residuals, pairs,
   minimum ties and nearest neighbors. Inventory and orientation passed.
   Next inspect live plots, routed copper, DRC and GUI on disposable copies.

2. Resume confirmed 6c8559bb30a3c9394344a997e3483084cd618085 on work.
   All input.sha entries passed. Preserved GUI Test, launch recipe,
   live log, unsuppressed drc.json, experiments and edge.csv under
   /workspace/c03d and in inspection-backup.tgz (SHA-256
   ceb3bb35885c8a9c2ef64b254d676e0a8e714dd5276f0082a2ded6be67f5b794).
   GUI evidence includes the actual saved files and in-session views.
   No separate C03-D GUI PNGs. The saved library and board compare
   exactly after excluding UUIDs. Eight private export cases finished.
   Recovered the completed copper union at 64 and 192 segments per
   quadrant. Next reconcile the 292 smaller flashes with original via
   records, finish checkpoint 2, then contacts, controls and handoff.

3. Recovered GUI and artwork checkpoint verified at
   03e0da82a8a8197c7e7b0fc8501ade2172ed1100. Checkpoint 2 matched
   the 292 concentric via flashes to A05 TOP via records. All layer,
   edge and plot cases reconciled. See edge.csv, vias.csv, layers.csv,
   experiments/web*.csv and drc.json in /workspace/c03d. The nominal
   footprint requires no change. Next compare symbol policy by contact,
   freeze targeted controls and assess integration restrictions.

4. Verified checkpoint 2 at 3d5cacae1b46f0a65f4a0812dc75214845a3f145.
   Checkpoint 3 used the frozen C02-C.1 manifest, actual native symbol,
   hashed registry and policy databases and both C03-C files. The private
   contacts/ directory has 699 individual results, all 93 pair locations
   and control results. Git retains only group totals. Eighteen outcomes
   frozen before testing in expectations.json, all detected as expected.
   No canonical correction required. Next prepare the private audit PDF,
   run the full regression and finalize the C04 handoff without integration.

5. Verified checkpoint 3 at 384e7783fc8866bdf415803ee62e729d02f90622.
   Checkpoint 4 completes the [review](../engineering/reviews/C03-D_INDEPENDENT_FOOTPRINT_REVIEW.md),
   [acceptance matrix](../validation/C03D_acceptance_matrix.csv) and
   [mechanical handoff](../engineering/architecture/connector/C04_MECHANICAL_INTERFACE_CONTRACT.md).
   Full suite passed 203/203 in suite.log. Containment, KiCad structure,
   global library table and input hashes passed. Canonical delivery
   unchanged. All detailed evidence stays private under /workspace/c03d.
   The five-page ORION-X64-C03-D-Audit.pdf has SHA-256
   `f08491c9f8b8d32d6e4465ee56f13c350babdb29a3cb7fc901c9c549757cbbde`.
   See report.py and proof.jpg for generation and page review.

## Recovery after completion

Use `git log -1 --format=%H -- project-management/C03D_RECOVERY.md`
at the final handoff and compare to `git ls-remote origin refs/heads/work`.
The private pushes file records each verified remote SHA including the
closing commit. Preserve the original archives, GUI Test and all audit
outputs. Check input.sha from the repository root before reuse. The
physical and qualified/physical CSVs agree byte for byte. Use the
qualified JSON for the added stagger and orientation labels. Git
contains aggregate results only.

The original nvidia.log preserves the first copper classification failure.
Use edge.log for the corrected outcome and vias.csv for the Allegro join.
The env-resume check uses the default Python 3.12. To check pcbnew use
the separate /usr/bin/python3 invocation in [KiCad setup](../documentation/KICAD_SETUP.md).
The binding reported 10.0.9+1, CLI 10.0.9. Symbol and footprint paths
both resolve under /workspace/kicad10/usr/share/kicad.

The readers in scripts/verification/c03d consume controlled evidence.
For a separately requested replay use KiCad 10.0.9 and the C03-B Python
dependencies. Give each reader the workspace root and a fresh private
audit root containing original/ORION-Footprint-Inspection. Run physical.py
first. Preserve a separately saved GUI Test copy under the same project
name. Run artwork.py with third argument nvidia and then experiments,
followed by reconcile.py. Give interface.py a new private third path
for its contact records. Keep original records immutable.

## Recheck of the same C03-D assignment

Verified the fourth checkpoint at `e07a004099dd506ce6d6a8d073a69e65ca56148d`
on origin/work before replay. The assignments match byte for byte.
The private replay lives under /workspace/c03d/recheck-PMu3NurD.
Use per_site.log for the completed indexed copper calculation. The
redundant whole-region replay was stopped after comparison against the
preserved original edge.csv. Physical records, contacts, layer comparisons
and via classifications reproduce exactly. The DRC report differs only
in its timestamp and transient PCB object UUID.

After physical.py, run this command from the repository with the activated
KiCad environment, setting AUDIT to the replay root containing original/
and physical/.

```sh
PYTHONPATH=/workspace/kicad10/usr/lib/python3/dist-packages \
  /usr/bin/python3 scripts/verification/c03d/clearance.py "$AUDIT"
```

See ledger-controls.log for exact minima and four rejection cases.
The frozen ledger-expectations.json and check_ledgers.py are private.
See final-suite.log for regression evidence. Retain the original audit
PDF, canonical ZIPs, footprint and GUI inspection. The latest receipt
in pushes identifies the replay commit.

No C03-D work remains. Gate 9 stays held. Await a separate assignment.
Do not start C04 or modify production hardware.
