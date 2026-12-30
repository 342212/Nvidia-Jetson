# C04-A · Mechanical uncertainty and C8 comparison

**The assembly separation d remains unknown.** This screen uses mm
between finished, opposed PCB surfaces. The illustration sets carrier
B at Z0 and module underside at Z=d. It does not select hardware.

Molex 2034560003 PSD 000 A7 and 2048430001 PSD 000 A4 sheet 2 show
the nominal mixed 5.50 + 2.50 = 8.00 case. AS 2028280001 A3 Fig 15
p23 shows height classes. The P3737 A05 BOM K row 1463 confirms the
carrier only. The module occurrence label cannot settle the A05
203456-0002 annotation. AS §2.7 p9 and NVIDIA DG-10653-001 v1.81
§3.3 pp11–12 support a ±0.15 comparison band. DG §3.2's separate
±0.20 illustration would still leave 0.33 upper excess.

| Case | d | d − 8 | Model cover Z | Open shell Z | Interpretation |
| --- | ---: | ---: | ---: | ---: | --- |
| NOMINAL_REFERENCE | 8.00 | 0 | 3.89 | 2.89 | No installed seating evidence |
| MINIMUM_REFERENCE | 7.85 | −0.15 | 3.74 | 2.74 | Compression limit unknown |
| MAXIMUM_REFERENCE | 8.15 | +0.15 | 4.04 | 3.04 | Wipe and retention unknown |
| SUPPORT_MINIMUM | 7.87 | −0.13 | 3.76 | 2.76 | Only 0.02 over lower recommendation before loads |
| SUPPORT_MAXIMUM | 8.53 | +0.53 | 4.42 | 3.42 | 0.38 over upper recommendation before loads |

These are projected Z coordinates. A local component allowance needs
the entire loaded envelope and required spacing at that point.
The [integer model](../../scripts/mechanical/evaluate_vertical_stack.py)
uses a 4.00 ±0.10 cover plus DG example attachment ±0.10, then a
4.20 ±0.13 spacer. Independent endpoints sum to 7.87–8.53. This
0.66 spread exceeds the recommended 0.30 span. The model's 4.11
projection cannot replace the toleranced stack or be added to it.

Use effective support demand d(x,y) = installed cover + spacer +
δmount + δclamp + δbow(x,y) + δtilt(x,y) + δthermal. Compare with
8 + δpart + δseat,carrier + δseat,module including solder collapse
once. Positive difference risks inadequate engagement. Negative
difference risks compression. Both travel and forces require limits.
Do not add PCB thickness to facing-plane separation. Include it in
fastener and underside tooling chains. The AS Fig 17 lateral ±0.15
recommendation is independent of Z travel. See the
[load and support analysis](../../mechanical/connector/C03A3_C8_TOLERANCE_ANALYSIS.md)
for the 32.238 versus 30 corner support screen.

## Dimension and hardware reconciliation

NVIDIA DS-10662-001 v1.81 §7.3.1 p53 lists 16.0 overall. Fig 7-3
p54 gives 15.29 ±0.42 across covers. The modeled planar faces span
11.18 − (−4.11) = 15.29. Including the connector solid gives 15.957,
which rounds to 16.0 at one decimal. Including its open shell gives
16.29. The shell extends 1.00 below the bottom cover. This explains
the measured spans but cannot establish NVIDIA's nominal boundary
definition or the shell's physical role. Retain all surfaces and request
the exact envelope drawing. No rescaling.

A05 MEC14–17 have plated Ø2.750 ±0.050 holes and M2 descriptions with
155-1132-000 in layout. Concept K sheet 37 calls out 155-1235-000.
The supplied BOM has no confirming populated row. Module holes are
Ø3.50 ±0.20. DG §3.4 p13 describes four M3 screws and TDG-10943-001
v1.3 §3.2.1 pp14–15 describes cooler-to-support loading. A support's
board attachment and the upper screw can differ. No verified cross
section establishes this. Do not treat an A05 plated hole as a direct
M3 clearance hole or choose a thread from nominal diameter.

[Datum coverage](../../validation/C04A_datum_coverage.csv) and
[open constraints](../../validation/C04A_remaining_evidence.csv)
govern further work. No assembly, thermal or manufacturing release.
