# C02-C · Graphical review

**PASS_WITH_RESTRICTIONS for C02-C.1.** The original unit artwork is
sound. Its sheet had a reproducible P2 conflict with KiCad's drawing
frame. Use the separately versioned kit for inspection.

## What was inspected

The [unit review](../../validation/C02C_unit_review.csv) covers every
native SVG, U1A through U1AD, and every corresponding PDF region. The
canonical SVGs were rendered individually at 2,400 pixels wide in
Inkscape. The complete landscape A1 PDF was rendered at 8,600 pixels
wide. Visual review of grouped images and page layout was combined with
native label, endpoint and bounding-box checks. Separate plots with the
default drawing sheet revealed defects absent from the delivered PDF.

* All 2,217 SVG stroke labels and 2,857 PDF words within the units
  reconciled. Names and numbers appeared on the expected side and row,
  with no clipped SVG text, intersecting PDF word boxes or overlapping
  unit regions. Titles, counts, two warning lines and horizontal rules
  remained visible. Gaps separated functional runs. Each P/N pair was
  adjacent. The direction tags on unrestricted pins agree with the
  candidate type. A boxed restriction takes precedence on held pins.
* Body width is 106.68 mm, height 33.02–99.06 mm. The 5.08 mm pins
  face outward, with 116.84 mm tip-to-tip span where populated on both
  sides. All 699 tips are distinct on the 1.27 mm grid. Occupied rows
  use a 2.54 mm pitch or multiples for gaps. Endpoint access was
  checked geometrically without attaching anything.
* P3 limitations for reuse. U1Q, U1R and U1AB have considerable unused
  width opposite their single bank. Short units also have spare space.
  Equal widths align the six columns and preserve the warnings. Read
  at unit zoom, especially the 1.02 mm badges and 1.27 mm pin text.
  The U1 headings are static preview artwork. They would become stale
  after reannotation. This library is unsuitable for general placement.
* HV, MV, GND and standby are identifiable by name and group. The
  policy contains 473 nonempty domain fields, including nonnumeric
  references. A badge does not establish signal voltage or tolerance.
  The private policy and source evidence govern these fields. No
  numerical limit or function has been inferred for display.

## P2 · Default A1 worksheet collision

The C02-B PDF export uses `-e`, omitting the worksheet. In Schematic
Editor and the default plot the inner frame runs from Y = 12 to 582 mm.
The title block starts at approximately X = 721, Y = 550 mm. Coordinates
below are millimetres from the page top. Text extents are sampled from
KiCad PDF words. The unit measurement is the outline centerline.

| Conflict | Original | C02-C.1 |
| --- | ---: | ---: |
| Upper line crosses title, top of NVIDIA | 11.23 | 15.04 |
| Lower line cuts quarantine legend, bottom of CANDIDATE | 583.15 | 574.26 |
| U1K covers top of title block, lower edge | 554.99 | 544.83 |

In `generate_orin_private_preview.py`, `generate()` placed the heading
and footer against the page edges, while `layout()` accumulated four
18-grid gaps without allowing for the title block. Moved heading,
byline and footer inward and reduced each gap by two grid steps.
All six columns remain aligned. The matching source checker now tests
the title block. The regression `test_default_worksheet_clearance`
plots the actual sheet with and without the frame on a disposable copy,
reads the native frame and title rectangle and checks the artwork with
a 1 mm margin. It failed on C02-B and passed on C02-C.1. New frame
crops and all 30 corrected unit regions were checked.

## Correction boundary

C02-C.1 retained the C02-B.1 contact manifest, library, table and project
byte for byte. Only the native inspection sheet changed among the four
source files. Rows 2–5 moved vertically, affecting 405 global endpoint
locations on 24 units. Relative pin geometry, original UUIDs, owners,
restrictions and warnings are preserved. All affected graphical exports,
ledgers and ERC locations were regenerated. The private archive was
built from two byte-identical native runs and rechecked after extraction.
No P0/P1 mapping or electrical change was needed.
