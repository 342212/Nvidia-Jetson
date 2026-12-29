# C03-A3 · Mating evidence for the commercial 64 GB module

**J3 is confirmed. The opposite half remains unidentified.** Keep the
8 mm combination as the preliminary reference and the 5 mm option
separate. Neither is approved for REV-A.

## Authority and coverage

Molex *Application Guide for Mirror Mezz*, internal **2028280001-AS**,
revision A3, EC 658778, issue date 2021-07-05 (title blocks). The supplied
filename is `2028280001-AS-000.pdf`. PDF creation and modification on
2021-08-10 do not establish a different publication date. No separate
publication field was found. PDF 1.5, 2,860,228 bytes, 27 sheets, SHA-256
`a95058740c12cb7ddc72814c243ddbf8fc12feb19afce41c96ecbe7839c3ea71`.
All sheets parsed without repair and were visually inspected, including
the contents on pp2–3, image-only stencil table, process illustrations
and dimensional figures. See the [structured review](../../validation/C03A3_mating_results.csv).

NVIDIA DG-10653-001 v1.81 p8 cites this guide. AS §§1.1–1.3 p4 and
§4.1 p22 give family guidance and defer to sales drawings. The applicable
document list names a product specification, routing guide and sales
drawing without assigning orderable suffixes. Here A4 and A7 refer to
Molex 2048430001 PSD 000 A4 (2021-05-19) and 2034560003 PSD 000 A7
(2024-08-13). Both sheet 1 notes 3–4 call up 2028280001 PS 000
and respective packaging documents 2048438300 and 2034568300 PDD 000.
The ten [A05 and drawing sources](../../validation/C03A2_sources.json)
and both C03-A2 private outputs matched their stored hashes. No board
re-extraction was needed. The PS was absent locally. Direct official
PS and 203456-0002 lookup attempts including retry returned proxy 403
before document retrieval. This gives no product lifecycle information.

## Suffix investigation

[Pair matrix](../architecture/connector/C03A3_MATING_COMPATIBILITY.csv)
covers all six unordered pairings. Exact suffix support comes from the
sheet 2 mating views. AS p23 Fig 15 shows height classes only. The mixed
pair supports 8 mm, short/short 5 mm and tall/tall 11 mm. The last lies
outside DG §3.2 p10. No occurrence of any of the three order codes
was found in AS text or figures. A4 and A7 name the short -0001
and tall -0003 but do not identify -0002. A7's revision note about
moving and deleting pin maps provides no supersession crosswalk.

- P3737 A05 BOM K Design row 1463 is the sole match across the three
  MPNs. It specifies one J3, Molex-Japan 203456-0003. The [A05
  review](C03-A2_REFERENCE_DESIGN_INTEGRATION.md) ties that position to
  080-1489-000. No populated module assembly record follows from it.
- ASCII export dated 2023-10-25, lines 368538–39, J3 package
  CON_MIRMEZ_699_BGA_ST_P009_P013_P015_REVERSE, PACKAGE GEOMETRY /
  MECH_DIMENSION, text tags 163012 and 163013. The first labels
  080-1489-000 as mating NVPN, the second explicitly labels **203456-0002**
  as mating MPN. The adjacent texts use the same internal number as J3.
  The binary .brd also yields two strings with that MPN annotation.
  Repeated graphics in related exports supply no second BOM authority.
  No such crosswalk was found in the supplied Concept or assembly text,
  retained module STEP text or DG, DS, TDG and SCL.
- Treating the annotation as a J3 alternate, a module BOM or proof
  of self-mating would misinterpret its role. An old library note,
  revision-specific mate, compatible alternate, packaging variant,
  supersession or error all lack change history. Genuine incompatibility
  is equally unproven. Keep -0002 distinct and unqualified.
- Obtain the commercial module ordering-code to assembly/FAB and PCN
  mapping, installed connector AML/BOM or written NVIDIA confirmation,
  and the J3 library change history. Require a controlled -0002 drawing,
  supplier lifecycle and packaging cross-reference and exact-pair
  qualification if -0002 remains relevant. Do not infer any equivalence
  from height or nominal geometry.

## Alignment and service

AS §§2.10–2.13 pp10–13 Figs 7–10 illustrate a standard grid and two
flip conventions. A3 meets the opposite last row column 3. The generic
peg holes and pin profiles do not amend A4/A7 or the [A05 transform](../../mechanical/connector/C03A2_ORIENTATION_TRANSFORMATION.md).
Keep all electrical restrictions. Fig 16 p24 shows entry gather in X
1.0 (0.7 min) and Y 1.2 (1.0 min), interpreted in mm. Do not double
these callouts or budget them as final offsets. Fig 17 p25 limits
rigid X and Y offset to ±0.15 mm per illustrated axis. No simultaneous
maximum angle, combined diagonal or axial travel is guaranteed.

Use guides and marked pressure points with smooth parallel insertion.
AS §2.14 p14 allows a fixture within ±3° converging to parallel.
DG §3.4 p13 requires the tighter ±2° for Orin. Bolt both boards.
Ensure finger access, remove all four fasteners and disengage gradually
within ±3° rock. These are transient procedures. No steady tilt, contact
normal force, life or allowable installation load follows from them.
