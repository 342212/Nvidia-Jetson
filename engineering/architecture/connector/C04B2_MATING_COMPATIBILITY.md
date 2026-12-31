# C04-B2 · Applicability matrix

Molex PS A2 p2 §2.1 covers 202828, 209311, 204843, 204358, 203456
and 206306. It gives no ordering-suffix or installed-mate table.
Consult [C03-A3 pair cases](C03A3_MATING_COMPATIBILITY.csv) for all
combinations. Lengths below in mm. AS denotes 2028280001-AS A3,
family guidance. A height class is a mated contribution.

| Manufacturer and MPN | Series / contacts | Class / free drawing side dimensions | Illustrated mate → board gap | Drawing / PS / AS | Supplier STEP | Commercial module and confidence |
|---|---|---|---|---|---|---|
| Molex 203456-0003 | 203456 / 699 | 5.50 / 7.65 and 7.91 | -0001 short → 8, same tall → 11 | 2034560003 PSD 000 A7 / PS A2 family / AS A3 | unavailable here | High for A05 J3, commercial mate unknown |
| Molex 204843-0001 | 204843 / 699 | 2.50 / 4.65 and 4.91 | -0003 tall → 8, same short → 5 | 2048430001 PSD 000 A4 / PS A2 family / AS A3 | unavailable here | High for illustrated pairs, conditional module candidate |
| Molex 203456-0002 per graphic only | 203456 prefix / unknown | unknown | none established | no drawing, PS series match only, AS applicability open | unavailable here | Low, annotation only |

Both customer drawings sheet 1 notes 3–4 reference this PS and respectively
2034568300 and 2048438300 PDD 000. Sheet 2 identifies the mates. The
NVIDIA SCL (20220316 p1) lists the first two as carrier options. Neither
the 65 × 11 grid nor the shared series warrants a full-grid contact count
or suffix substitution. DG-10653-001 v1.81 p10 covers 5 and 8 only.

P3737 A05 BOM K row 1463 and the [reference integration](../../reviews/C03-A2_REFERENCE_DESIGN_INTEGRATION.md)
establish J3 as -0003 with NVPN 080-1489-000. A05 ASCII lines 368538–39
repeat that NVPN alongside a *mating* -0002 label. Repetition is not an
independent population record. The simplified SKU0 occurrence
080-1502-000_4 has no proven order code. The 699-position suffix drawings
and new PS supply no substitution history. Require a controlled NVIDIA
assembly/FAB and AML crosswalk plus Molex drawing and lifecycle disposition
for -0002. No mating pair is selected.
