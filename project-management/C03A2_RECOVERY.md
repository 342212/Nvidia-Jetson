# C03-A2 recovery · work

Latest verified starting commit 58978b048c51e16a673f1bdffdd3e15c17f23088.
For the containing checkpoint use `git log -1 --format=%H -- project-management/C03A2_RECOVERY.md`
and compare with origin/work. Each entry records the last verified SHA before its commit.

1. Recovered a clean baseline, KiCad 10.0.9, all [ten files by name and hash](../validation/C03A2_sources.json),
   retained DG, DS, SCL, TDG, STEP and 699-row SQLite (integrity ok).
   No listed inputs missing. [J3 identification](../engineering/reviews/C03-A2_REFERENCE_DESIGN_INTEGRATION.md)
   completed. Private working copies in /workspace/a2 (names maps aliases),
   /workspace/c03a and /workspace/sv/current/hardware/pinmux/connector.
   Resume at ASCII J3 PIN and ODB++ CMP 0 extraction, then Gerber, net mapping,
   orientation, stackup, drawing comparison, private diagrams and readiness.
   No C03-B or production changes.

2. Verified 055b46d3f68ff97e480cac1712ed7aad3d843af7 on origin/work.
   Physical extraction and stack comparison complete in the reference review.
   Private extract.py produces pads.csv, outlines.csv, stack.csv and impedance.csv.
   All 699 copper and mask sites agree across exports using the NVIDIA mask override.
   Resume with Concept sheets 3–5, DG matrices and SQLite, then orientation,
   Molex tolerances, diagrams and Gate 9. No additional upload needed to continue.

3. Verified 885b194953ebce18f2bcc0c21492ba511de6020e on origin/work.
   Mapping complete in mechanical/connector/C03A2_ORIENTATION_TRANSFORMATION.md,
   validation/C03A2_contact_comparison.csv and reference review. Private contacts.py
   joins all 699 records, groups.py checks common buses. 38 reserved holds.
   Resume at M01–M18 reconciliation, private visualizations and contract update.
   No missing assignment input. Production qualification evidence remains separate.

4. Verified e9d60863ed70779ea31073b1ed1c2f575f7745d1 on origin/work.
   Finished [Molex reconciliation](../engineering/reviews/C03-A2_MOLEX_RECONCILIATION.md),
   [18 dimensions](../validation/C03A2_dimension_reconciliation.csv),
   [Gate 9](../validation/C03A2_footprint_readiness.json), contract and tracking.
   Private ORION-X64-C03-A2-private.zip and ORION-X64-C03-A2.pdf in
   /workspace/a2. Hashes in the Gate 9 record. Three SVGs, contact, stack
   and impedance data and replay scripts remain outside Git.
   No unfinished C03-A2 engineering operations. Stop here. Future separately
   authorized review starts with target assembly/FAB and supplier PS/AS,
   then the mating suffix conflict and process margins. No C03-B.

**Latest verified engineering commit** · 6623948f2e5b60576ec83ee768b252ab9da02c39
matched origin/work after milestone 4. The following bookkeeping commit
records this receipt and updates TASKS.csv. No C03-A2 work remains.
