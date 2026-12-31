# C04-B3 | Support architecture and A05 drill disposition

## Feasibility in millimetres

Use NVIDIA DG-10653-001 v1.81 §3.3 Table 3-1 and Molex 2028280001-AS A3 §2.7 p9 and Fig 15 p23 with the [C04-B1 datum qualification](C04-B1_TOLERANCE_ANALYSIS.md). This applies the recommended direct standoff comparison to an effective gap for the conditional 8 mm pair. It supplies no permitted connector compression. Retain the distinction between the drawing example and the simplified 4.11 mm bottom stack.

Independent worst case d = B + S, B = 4.00 ± (0.10 + 0.10), S = 4.20 ± 0.13. All eight corners give extrema 7.87 and 8.53 versus 7.85–8.15. Lower margin +0.02, upper margin −0.38. The midline bias +0.20 and half-width 0.33 are separate. Recentring alone leaves 0.18 each side. No RSS or probabilistic credit.

| Option | Necessary dimensional condition | Implementation and failure boundary |
|---|---|---|
| A · Tighten supports | Exact H ≥4.05 and ≤3.95 simultaneously. With ±0.13, nominal H ≥4.18 and ≤3.82. **Infeasible alone.** | Gauging the spacer cannot remove B variation. Forced closure risks board loads. |
| B · Change datum | If B is bypassed completely, direct reference 8.00 ±0.15 total. At ±0.13 only 0.02 remains. | Prove accessible bearing faces, flatness and one load path. A competing hard stop can overload the board. |
| C · Sort and shim | Measure B first. With residual error u, pitch ≤2(0.15−u). At u=0.13, 0.04 pitch and 10 settings from 3.82 to 4.18 just cover the band. | Requires a short enough base, matched metrology, retention and prevention of swapped sets. Adding material to the high stack cannot solve it. |
| D · Adjustable | For band entry cover at least [3.95−u,4.05+u]. For nominal targeting cover [3.80,4.20] before lock error. Correcting measured full example demand to 8.00 requires −0.53…+0.13. | Gauge under load and verify locking shift, access and drift. Four unconstrained settings can skew the assembly. |
| E · Compliant | To reach the band, original high corner needs 0.38 relief. Centered example needs ±0.18 dimensional accommodation. | Neither number is available mechanical travel. No qualified force law, fatigue life, compression, torque, engagement or preload limit. |
| F · Revise architecture | Center the demand and reduce independent spread by ≥0.36 from 0.66 to ≤0.30. At ±0.13 support retain ≤0.02 for all other contributors. | Requalify stiffener, cooling, attachment, thermal growth and structural response. Check bending and load redistribution. |

For measured B=b, permissible nominal S is [7.85−b+u,8.15−b−u], where u includes each remaining error once, including measurement, locking and local tilt. At u>0.15 no robust setting exists. The minimum range is 0.10+2u. A centered discrete grid needs at least ceil((0.10+2u)/pitch)+1 settings when endpoints can be placed freely. Touching boundaries has zero contingency. Use the private CSV for assembly implications, evidence and risks. No option selected. First obtain installed limits and a common four-station datum survey.

## Mounting evidence beyond B1

Retain the [B1 correction](C04-B1_MOUNTING_INTERFACE.md). New checks on the P3737 A05 exports narrow the issue.

* Gerber fab.art TOP to BOTTOM drill chart visually shows four plated 2.750 ±0.050 and four non-plated 6.000 ±0.080. fabnotes.art notes 12 and 15 identify finished sizes, allow removal of duplicates within 0.03 and identify dash as mechanical drilling. Coincidence satisfies the distance condition. It does not resolve whether unlike features count as duplicates or select the survivor. Note 8 concerns change approval.
* nctape.log and nc_tools_auto.txt show both auto-generated tools. Of ten drill programs only ncdrill-1-10.tap hits these stations. Both T10 and T22 hit each once. ncroute.log concerns 25 oval slots. No controlled depth follows from tool order.
* ODB++ matrix row 34 DRILL has blank layer endpoints. Its attributes show top2bottom, depth 0 and blank backdrill stop. These fields supply no usable stepped depth. Tools 20 and 25 are STANDARD with equal drill and finish entries for each size. Other layer-pair programs do not carry these hits.
* ODB++ top components identify MEC25 with A02 mounting holes, package type no-pop2 and four unnumbered un_1…4 records coincident with MEC14–17. Those four standoff records reference M2 155-1132-000. A package classification cannot delete a physical drill command. Concept K sheet 37 still conflicts at 155-1235-000. NVIDIA DG §3.4 and TDG-10943-001 v1.3 §3.2.1 top M3 hardware may use another interface.

Two export operations are confirmed. Two finished full-depth bores cannot coexist. Even Ø5.92 removes the Ø2.80 wall with 1.56 mm nominal-axis radial excess. Neither a counterbore nor an optional build is established. Require fabrication revision, signed duplicate or ECO disposition, CAM traveler, cross-section and as-built first article, MEC25 applicability, populated BOM and both hardware drawings before fixing hole, plating or hardware.
