# C03-A2 · J3 carrier-top registration

**Resolved for P3737 A05. Production placement remains unapproved.**
Use NVIDIA DG-10653-001 v1.81 p9 Fig 3-2 together with Molex
2034560003 PSD A7 sheet 2 (main board to mating board map),
2048430001 PSD A4 sheet 2 and the [J3 evidence](../../engineering/reviews/C03-A2_REFERENCE_DESIGN_INTEGRATION.md).
Keep the NVIDIA name on the electrical contact.

## Three frames

Let r be the zero-based position in ABCDEFGHJKL and c the one-based
column. With screen Y increasing down, the NVIDIA module face is (c,r).
Its matching NVIDIA carrier top is (c,10−r). The numerical J3 identifier
is unchanged because NVIDIA already renamed the mirrored footprint.
The Molex carrier layout on sheet 2 has A above L. Its terminal under
NVIDIA (r,c) is (10−r,c), consistent with the A7 A↔L, B↔K, C↔J, D↔H,
E↔G, F↔F mating map. Do not reflect the J3 pad numbers again.

In Allegro board coordinates, X right, Y up, the package origin O is
the SYM placement, coincident with ODB++ CMP 0. For Y, use
**Y = Oy − 0.200 + 1.500(r−5) mm**. Reflect about the array midline,
which differs from the placement origin. For X start with the measured
C1 abscissa. Add 0.200 mm for odd r, then 0.900 mm per column interval
plus 0.400 mm for each wider interval crossed. Those intervals follow
columns 12 through 36 in steps of four for even r, shifted two columns
right for odd r. The stagger changes sign locally. Do not use one
uniform pitch or apply a flat grid transform to physical X.
The private ledger retains absolute X, Y and the placement translation.
Never instantiate A/B/K/L × 1/2/64/65. Their comparison coordinates
are logical test probes only.

## Falsification checks

- Recomputing all 699 centers gave zero discrepancy at the 0.001 mm
  source grid. ODB local centers plus O agree. PDF vector checks
  clustered 699 circles into 11 rows on each Molex sheet 2. With row
  reversal and unchanged column order, extrema-normalized center
  residuals were below 0.005 mm equivalent on both drawings. This is
  a graphical check only. Numerical dimensions come from callouts.
- The same occupied shape survives row reversal. Quarter turns and
  diagonal reflections exchange the 65 and 11 axes and fail the
  labeled spans. Against commercial non-reserved functions, the actual
  J3 IDs give 661/661 matches after stripping only numbered rail/ground
  suffixes. Reversing columns gives 127, reversing rows 291 and reversing
  both 121. Singleton examples include A4 vs L4 and A62, C23 and G60.
  Concept sheets 4–5 preserve different functions, and Allegro and
  ODB++ match the corresponding nets. A3 goes to ground while L63
  goes to presence sensing. Ground repeats alone cannot prove parity.
- All eight C03-A landmarks resolve. A3/A63 are lower left/right and
  L3/L63 upper left/right on carrier top. C1/C65 are below J1/J65.
  The four outer power sites confirm extents, without distinguishing
  orientation independently. A7 lists a mating pattern with abbreviated
  middle columns. The two layouts, NVIDIA numbering and actual labeled
  connections supply the additional evidence.

The assembly uses 0° and no CAD mirror on the top. A library's zero
angle, a supplier STEP origin and a placement machine's rotation still
need individual registration. No KiCad footprint or PCB changes follow.
