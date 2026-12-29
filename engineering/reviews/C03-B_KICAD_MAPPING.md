# C03-B · KiCad 10 inspection input

**Reference geometry only. Production Gate 9 held.** The
[machine-readable input contract](../architecture/connector/C03B_KICAD_INPUT.json)
is for a separately assigned private inspection. No native footprint,
library registration, symbol change, PCB edit or production plot here.

## Verified representation

Inspected stock 10.0.9 libraries under KICAD10_FOOTPRINT_DIR, generator
10.0, file version 20260206. The stock examples demonstrate syntax only.

| Source | Future representation | Evidence and limits |
| --- | --- | --- |
| One record per occupied NVIDIA ID | Quoted pad number, smd circle, size 0.500 × 0.500 mm, layers F.Cu, F.Mask and F.Paste | Package_BGA.pretty/BGA-68_5.0x5.0mm_Layout9x9_P0.5mm_Ball0.3mm_Pad0.25mm_NSMD, A1. Keep 38 reserved sites. No inferred ball property, nets, drill or merged contacts |
| H in integer nm | Divide each local coordinate by 1,000,000 for at in mm, zero angle, front side | J3 placement pivot provisional. Positive X right, Y down. No extra carrier flip. Mechanical pick angle unavailable |
| Mask openings | Local solder_mask_margin +0.050 or +0.025 mm by ID | EPC_BGA-4_0.9x0.9mm_Layout2x2_P0.45mm in Package_BGA.pretty demonstrates a pad override. Preserve 456 / 243 membership |
| Paste | Target effective solder_paste_margin 0 and solder_paste_margin_ratio 0 | Diode_SMD.pretty/D_SOD-882 and Package_SON.pretty/Texas_PWSON-N6 demonstrate separate fields. Opening must remain Ø0.500 |
| Reference graphics | Future inspection annotations on a non-production user drawing layer only | Distinguish O, U and Molex A3. F.Fab body/indicator provisional, F.CrtYd unavailable. No inferred keys, model transform or manufacturing marks |

### Tested precedence

[Read-only library probe](../../scripts/verification/check_kicad_margin_inheritance.py)
loaded an existing 0.250 mm stock A1 pad into an unsaved in-memory board
using pcbnew 10.0.9+1. It read effective expansion on F.Mask and paste
vector on F.Paste. No ORION board or library object was loaded or saved.

| Overrides in mm and fractional ratio | Effective radial mask | Effective paste X and Y |
| --- | ---: | ---: |
| Board +0.023, −0.012 and +0.04 | 0.023 | −0.002 |
| Footprint +0.031, −0.019 and +0.02 | 0.031 | −0.014 |
| Pad +0.025, zero paste distance, ratio unset | 0.025 | +0.005 |
| Pad +0.050, zero paste distance and ratio explicitly set | 0.050 | 0 |
| Pad all explicit zero | 0 | 0 |
| Clear pad and footprint fields with None | 0.023 | −0.002 |

Unset fields inherit independently. An explicit distance of zero leaves
the inherited ratio active. Ratio acts on the corresponding full pad
size in this probe. Confirm persistence after future file write and reload.
The production skeleton has pad_to_mask_clearance 0, disallows mask
bridges in footprints and treats solder_mask_bridge as an error. Neither
those settings nor a library text field prove the plotted openings.
Board mask expansion, minimum web, nearby copper, rule overrides and
absolute or relative paste settings warrant independent export review.

## Future verification under separate authorization

1. Require a fresh private location outside Git, the checksum-verified
   isolated inputs and an inspection-only banner. Exclude output from
   manufacturing, BOM and placement flows. Never load routed artwork
   as footprint copper. Keep all electrical restrictions.
2. Read the native representation back independently in KiCad 10.0.9.
   Compare every ID, size, layer, position, exception, margin, zero-angle
   orientation and the 16 omissions with the ledger. Check for missing,
   inherited or dropped zero settings after serialization.
3. In an isolated fixture vary board margins and ratio independently.
   Check effective per-pad values and parse private comparison plots for
   the two exact mask memberships and equal copper and paste diameters.
   Check minimum webs, polarity and any automatic aperture merging.
   Inspect all diagnostics without suppression. No such native round
   trip or plot has been performed for J3.
4. Keep all [release blockers](../../validation/C03B_remaining_blockers.csv)
   open until the corresponding evidence and reviews are complete.
