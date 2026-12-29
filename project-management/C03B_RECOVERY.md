# C03-B recovery · work

Baseline 11e30ad83f30d6651a7715834f1b6f80c16358a2 matched origin/work.
KiCad CLI, Python bindings and libraries resolve to 10.0.9. All ten A05
and drawing sources, both private archives, DG, DS, SCL, TDG, STEP and
preview archives were available and verified. No paste Gerber is supplied.
Retain the original private inputs under /workspace/a2 and /workspace/a3
and /workspace/c03a/DG.pdf. The run directory is /workspace/c03b/delivery.
Use the [geometry contract](../mechanical/connector/geometry/README.md).
Use `git log --oneline -- project-management/C03B_RECOVERY.md` and
compare the tip with origin/work before continuing.

1. Exact nm model conventions and frame algebra prepared. Next derive
   the sequence and membership from the frozen ledgers and populate
   only the private model. No native footprint or PCB work.
