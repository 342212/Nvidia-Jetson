# C02-A · Graphical planning standard

All dimensions are millimetres in a proposed schematic drawing. See
[unit dimensions](unit_dimensions.csv) for the longest name, label allowance,
minimum body and rounded body per unit. These previews have no pad geometry.

## Layout contract

- Draw a rectangle with an 8 mm title band, fixed unit suffix, unit code and
  pin/pair counts. Use only left and right pins. Number each side from the
  top. Keep the exact official label inside and the position above the pin
  outside. Show separators at vertical gaps and a bracket at each pair.
- Use a 2.54 mm electrical grid and a 1.27 mm secondary alignment guide.
  Secondary alignment is for graphics only. A 5.08 mm pin spans two steps.
  From the top-left body origin each endpoint lies at x = −5.08 or W + 5.08.
  First row y = 12.70. Pitch is 2.54. Insert another step at group changes
  or after eight rows, deferring a break until the pair is complete.
- Sort whole pairs together, positive above negative on the same side.
  Within a group use numeric lane, natural name and numeric position order.
  Candidate inputs favor the left, outputs and open collectors the right.
  Balance flexible groups and divide long runs only between complete items.
  Disputed direction and drive get no directional preference. Side conveys
  no electrical authorization.
- Keep blocked pins red and other isolated pins amber, with a second cue in
  the interactive drawing (square or diamond). Teal means preliminary only.
  The inspector gives the reason, source and finding IDs. Preserve readable
  warnings at page scale and present a complete hold schedule separately.

## Sizing and clearance

Target native text height is 1.27. Until native font measurement, reserve
1.55 per name character. Let L and R be the longest exact label lengths on
their respective sides, using zero for an empty side. Allow 12.70 additional
mm for inside margins, markers and separation. Round `1.55 × (L + R) + 12.70`
up to the next 2.54 multiple, with minimum W = 35.56. The longest label
has 18 characters on U1I. Its left and right allowances of 27.90 and 23.25
give 63.85 minimum and 66.04 rounded. For three-character pin numbers,
`3 × 1.32 + 1.00 = 4.96` fits within 5.08 including boundary clearance.

For each side add seven grid steps to the number of pins and blank rows.
Use the greater side total or ten steps, whichever is largest, times 2.54
for H. The largest by area is U1A at 45.72 × 88.90. U1B–F share this
height. The widest unit is U1I at 66.04 × 25.40. Add 10.16 to body width
for both pin lengths before allowing any future wiring space.

## Inspection scope

The vector PDF scales each body for review and uses Courier at scaled
1.56 and 1.45 em sizes for signal and number text. The SVG uses browser
font metrics. Check exact strings, bounds, pair positions and clearances
in both outputs. The [PDF results](../../../validation/C02A_visual_validation.json)
and [browser results](../../../validation/C02A_browser_validation.json) apply
only to these renderers. At a future authorized native stage, measure KiCad
glyphs, overbars, number clearance, warning visibility, reference/value
fields, sheet annotation and printed legibility again. Enlarge and recheck
[placement](C02A_SHEET_INTEGRATION.md) if needed.
