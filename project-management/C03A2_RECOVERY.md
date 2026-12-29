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
