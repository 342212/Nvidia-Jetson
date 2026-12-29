# C03-A · Mating views and handedness

**Drawing correspondence established. Carrier copper orientation withheld.**
See [view comparison](figures/02-frames.svg), [landmarks](C03A_ORIENTATION_LANDMARKS.csv)
and [calculation](../../validation/C03A_orientation_results.json).

## Population

Independently extracted NVIDIA DG 1.81 pp5–7 Tables 2-2 and 2-3 by
printed cell occupancy, excluding two continuation lines for L53 and J62.
Compared all cells with the embedded Pin Descriptions 1.5 matrix, then
compared occupied keys with both its C2:C700 list and the corrected
SQLite registry in read-only mode. All 715 cells agree. Rows A B C D E F
G H J K L and columns 1–65 give 699 occupied locations including 38 reserved.
Voids are A1 A2 A64 A65, B1 B2 B64 B65, K1 K2 K64 K65 and L1 L2 L64 L65.
Never delete populated reserved positions. The SCL confirms count and
format. Exact Molex terminal positions and numbering remain unverified.

Run from the repository with PyMuPDF 1.26.6 and openpyxl against the
controlled originals. Only the aggregate output belongs in Git.

```bash
python3 scripts/verification/check_c03a_orientation.py "$DG_PDF" "$CORRECTED_DB" > "$PRIVATE/results.json"
diff validation/C03A_orientation_results.json "$PRIVATE/results.json"
```

## Coordinate conventions

For discussion let +Z point out of the carrier component side toward
the module. Looking down means sight along −Z. These axes describe the
stack. NVIDIA supplies views and landmark dimensions without a universal
PCB coordinate system. The local indices below are analyst-defined.

| Frame | View and evidence | What remains open |
| --- | --- | --- |
| Module top | Looking down at TTP. DS Fig 7-2, TDG Fig 3-4. Page right and down are drawing axes. | Registration to keyed underside in actual FAB |
| Module bottom | Looking up toward stiffener. TDG Fig 3-5 and DS Fig 7-4 show connector near upper end. | Page flip axis relative to top must follow datums |
| Module mating face | Exposed underside, looking up. DG Fig 3-2 upper illustration has A above L, 3 left of 63. | Exact supplier face and origins |
| Carrier mating face | Exposed top, looking down. DG Fig 3-2 lower illustration has L above A, 3 left of 63. | Key to terminal mapping |
| Carrier PCB top | Looking down. DG §3.1 ties upright illustration to layout. | Copper numbering, placement origin and angle from P3737 |
| Carrier PCB bottom | Looking up. Holding page up fixed would reverse X. | No bottom drawing registration or independent flip authorized |
| Manufacturer land view | Viewing side, arrows, pin origin and axis conventions UNKNOWN | Read recommended PCB view separately from mating and solder views |
| KiCad front copper | Future board top, editor +X right, +Y down, mm. | Component local origin, rotation and handedness unassigned |

## Index experiment

Let x = numeric label − 1 and y = row index starting at A = 0, increasing
down the module diagram. Express drawing-to-drawing coordinates as
`q = M p + t` for column vectors. The translation keeps the bounding
indices nonnegative. No pitch or physical origin is implied.

| Mapping | M (row vectors) | t | DG Fig 3-2 matches / 4 |
| --- | --- | --- | ---: |
| Identity | (1,0) (0,1) | (0,0) | 0 |
| Left/right | (−1,0) (0,1) | (64,0) | 0 |
| Top/bottom | (1,0) (0,−1) | (0,10) | 4 |
| 180° | (−1,0) (0,−1) | (64,10) | 0 |
| 90° clockwise | (0,−1) (1,0) | (10,0) | 0 |
| 270° clockwise | (0,1) (−1,0) | (0,64) | 0 |
| Transpose | (0,1) (1,0) | (0,0) | 0 |
| Anti-transpose | (0,−1) (−1,0) | (10,64) | 0 |

The first four preserve the entire unlabeled population. The last four
exchange extents and fail in the fixed 65-wide drawing. Only the Y flip
maps A3, A63, L3 and L63 to the four labeled locations. The two distinct
presence contacts distinguish diagonals that repeated grounds could hide.
C1, C65, J1 and J65 are predictions from this model, with no independent
carrier measurement. Index reversal changes the drawing location, never
the contact identifier.

DG Fig 3-1 marks Molex A3 at upper left and mirrored carrier-symbol A3 at
lower left. DG §3.1 explicitly cautions about the mirror. Embedded NVIDIA
Schematic Checklist 1.5 High_Priority C25 and Pins_EMI_ESD C24 repeat
that warning. These related documents cannot independently establish
supplier PCB viewing direction. Avoid a second mirror if the source land
pattern already accounts for it.

## Independent mechanical constraint

In simplified SKU0 coordinates the connector is near the +Y end. Both
end recesses span Y = 66.56…68.06 mm. Their midpoint lies 0.95 mm toward
−Y from the housing bounding center. This asymmetric feature reconciles
DS Fig 7-4 numerically. It constrains the housing side but supplies no
label-to-terminal association. Check the actual notch, housing keys,
the four labeled corners and the four predictions against a common
module datum, Molex termination drawing and P3737 as-fitted copper,
then reconcile all occupied and void positions. No physical transform
is approved before independent agreement.
