# C03-D · Independent carrier orientation

## Datum and view chain

1. Molex 2034560003 PSD 000 A7 sheet 2 shows the recommended PCB
   layout with A above L and increasing columns to the right. Its
   main-board to mating-board table exchanges A and L, B and K, C and J,
   D and H, E and G, retaining F and column indices. Use the named PCB
   view. A connector seen from its mating face is not a second PCB view.
   The drawing supports the 1.50 mm row spacing, 0.20 stagger,
   0.90 / 1.30 horizontal pitches and Detail A lands. It does not
   define the NVIDIA placement pivot.
2. NVIDIA DG-10653-001 v1.81 printed p. 9, Figure 3-2 and caution,
   shows module A3 above L3 and upright carrier L3 above A3. PRSNT0
   and PRSNT1 distinguish the two diagonally opposite contacts from
   ground. Use NVIDIA IDs on both sides of the mating interface.
   Translate the Molex row convention once. No second board flip.
3. P3737 A05 ASCII J3 SYM records no mirror, zero rotation, placement
   (39.500, 71.565) mm. ODB++ CAD top CMP confirms it. Each TOP toeprint
   minus its PKG PIN offset returns this same pivot. These exports
   share a design. The comparison checks extraction and convention,
   not independent fabrication. With X right and KiCad Y down the
   measured transform is **xH = xE − 39.500, yH = 71.565 − yE** in mm.
   The separate inspection board adds (100, 75) mm on the front at 0°.
4. Bounds of centers are [−30.300, +30.300] and [−7.300, +7.700] mm.
   The pivot is 0.200 mm above the bounding midpoint. Row spacing,
   both horizontal pitch sequences and every same-column offset were
   measured from the native file. The 77 longer intervals alternate
   phase between rows. Recentring would corrupt registration.

## Falsification

The independent reader in scripts/verification/c03d/physical.py
uses J3 labels from source records before consulting the C03-B ledger.
Both native representations match all 699 labeled sites. Tested four
signed permutations of X,Y and four of Y,X about the fixed pivot.
Only the intended transform matches 699 sites and 12 landmarks. Two
diagonal reflections incidentally each retain one site. All seven
alternatives score zero landmarks. See [scores](../../validation/C03D_independent_geometry.json).

Checked A3, A4, A63, C1, C23, C65, G60, J1, J65, L3, L4 and L63
against the actual symbol, stripping only numeric instance suffixes
from repeated A05 supply or ground names. A4 and L4 distinguish the
row order. C23 and G60 distinguish interior placements. Corner returns
alone cannot prove orientation. All 715 logical locations were checked,
including the 16 corner voids and 38 occupied reserved sites.

ASCII center fields resolve 0.001 mm, reference Gerbers use 4.5 metric
and new plots use 4.6 metric. Exact integer conversion preserves stated
values without adding metrology precision. Nominal equality implies
no placement, fabrication or stack tolerance qualification.
