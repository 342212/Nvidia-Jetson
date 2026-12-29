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

2. Verified 52c4918f8c4fc7df59c9d36de6f0018fa1f71b33 on origin/work.
   build_connector_geometry.py generated the private mechanical/connector/geometry
   tree. validate_connector_geometry.py passed on 699 sites and 29 transforms.
   Resume with all-pairs clearance, copper union and aperture analysis,
   followed by independent comparison, drawings, viewer and release review.

3. Verified 23b37be2e009e2384425059f5790b6a15dc10677 on origin/work.
   All-pairs and separate Gerber union results are in private analysis/.
   28 disposable negative controls rejected. Next compare raw ASCII,
   Valor, artwork, drawings and NVIDIA evidence. Build and check the
   private interactive HTML and ten-sheet vector set.

4. Recovery at 9ce15b58dd8efe7889766ce8add4f15603fd4d3c (remote verified).
   Snapshotted the four untracked files and all private C03-B data in
   /workspace/c03b/rescue. Replayed the recovered comparator in recheck/
   against the hash-checked sources. Per-site errors and both aggregates
   reproduced byte for byte. HTML template recovered, no populated viewer
   or drawings yet. Next finish comparison report (4A), viewer and controls
   (4B), sheets (4C), mapping and delivery (5). No native generation.

5. 4A follows verified recovery 6ff9e777115f2543719b64af56c466a6ad428e19.
   Comparison and coverage reports complete. Identical replay at fast/
   and recheck/ for the three models and region-plus-flash control.
   No paste Gerber. Delivery analysis/ now includes regions.wkb,
   region_path.txt and model_comparison.csv. Next integrate renderer
   and complete browser checks. Private drafts in /workspace/c03b.

6. 4B follows verified 4A 55c8c4a2ab5e0372057e0e647a7b3c8ab63e541b.
   Rendered ORION-X64-Connector-Geometry.html privately. Chromium offline
   checks passed for 699 sites, 15 layers, eight readout frames, seven
   pairs and four viewport sizes. The managed browser blocks file URLs,
   so automation supplied the standalone HTML bytes directly with networking
   disabled. Screenshots and measurements in delivery/inspection. Next
   generate and verify ten SVGs and the consolidated PDF, then mapping,
   final tests, private packaging and tracking.

7. 4C follows verified 4B 981f4dbb986466d140244cc63fd139f883ec418f.
   Ten SVGs and the A3 vector PDF rendered and reviewed. Validated
   7,693 plotted instances. Private files under delivery/drawings and
   inspection. Next read installed KiCad 10 formats, document mapping,
   verify regressions and archive portability, close tracking and stop.

8. Final checkpoint follows verified 4C 8fff8cdbac33d4b9be54dff5911346e1567969d8.
   Completed KiCad mapping and six stock margin checks. All 203 repository
   tests passed. Confirmed 28 rejections, exact model and analytical replay,
   byte-identical SVG, PDF and HTML, clean archive extraction, internal
   checksums and standalone offline browser and drawing regeneration.
   [Reproduction](../documentation/C03B_REGENERATION.md) and
   [qualification](../validation/C03B_geometry_summary.json) apply.
   Git records the closing SHA via the commit with subject
   `feat(C03-B): complete mathematical connector footprint preparation`.
   Compare it against origin/work. The local push receipt log is
   /workspace/c03b/pushes. No further C03-B operations. C03-C unassigned.

Private delivery under /workspace/c03b. The PDF and HTML in delivery/
are hashed in the public summary. The two ZIPs have independent manifests.

| File | SHA-256 |
| --- | --- |
| ORION-X64-C03-B-Geometry.zip | `561b059047b95902e9bd84adabf44086c3f8fc5c25d16e7b70660a00420a72b2` |
| ORION-X64-C03-B-Diagrams.zip | `1ac5be58beda9e60653ff45215c45854dec884c922c3c8911702d6febc77c5de` |

Production Gate 9 held. Keep the populated models and licensed sources
outside Git. Do not infer native footprint or manufacturing approval.
