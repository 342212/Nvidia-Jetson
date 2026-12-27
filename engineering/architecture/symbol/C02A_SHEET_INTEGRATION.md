# C02-A · Fitting U1 to the existing hierarchy

**Select hybrid distribution across 20 existing subsystem pages.** There
are 50 native pages including the root, eight group pages and 41 subsystems
(19 A3 and 22 A4). The remaining 21 subsystems have no primary U1 unit.
Secondary references in the [registry](unit_registry.csv) indicate review
dependencies only. No additional page is needed for the planned bodies.

## Placement alternatives

| Strategy | Traceability and debugging | Hierarchy, review and capacity |
| --- | --- | --- |
| 1 · Central module sheets | Easy reference and inventory audit. Subsystem debugging requires page changes for almost every interface. | Most signals would require hierarchical crossings. Total reserved area 148,348.09 mm² exceeds two usable A3 areas even before packing losses. SUB-01 alone cannot accommodate the units. |
| 2 · Fully distributed | Local signal context helps interface debugging and keeps local pairs together. | Reduces crossings for dedicated functions. Dispersing power and exceptions complicates return audits. Shared resources have no justified protocol destination. Requires global unit tracking. |
| 3 · Hybrid | Review rails and returns together, shared resources at the module, dedicated pairs with the interface. | Cross-sheet ports will still be needed for shared resources and supervision. Retain a single annotation register with explicit unit numbers. All proposed envelopes fit. |

## Primary locations

[Machine-readable map](unit_sheet_mapping.csv) joins stable unit ID, file,
UUID, hierarchy path, instance page, top-left envelope origin and dimensions.
The validator checks A06-P identities against the existing files and their
group instances. Page numbers are navigation aids. Resolve by path and UUID
again after any hierarchy change.

| U1 suffixes | Subsystem(s) in order | Page(s) in order | Scope |
| --- | --- | --- | --- |
| J–N | 01 | 3 | Identification, exceptions, reserved, physical UPHY blocks |
| A–F | 02 | 4 | Primary inputs and all five ground banks |
| G, H, I | 03, 11, 04 | 5, 14, 6 | Standby, sequencing, reset |
| O, P | 13, 14 | 17, 18 | Reference clocks and sidebands |
| Q–R | 26 | 33 | Two CSI ranges |
| S, T, U | 25, 19, 17 | 32, 25, 22 | Display, USB2 and dedicated Ethernet |
| V, W, X, Y, Z | 30, 31, 32, 28, 33 | 38, 39, 40, 36, 41 | Serial, SPI, I2C, CAN, GPIO |
| AA, AB, AC, AD | 34, 35, 37, 38 | 43, 44, 46, 47 | Audio, SD, debug, thermal |

## Capacity and future handoff

Start the grid at (20.32, 71.12) mm below the existing notes. Reserve the
border and footer. Keep x/y extents within 399/245 on A3 and 275/163 on A4.
Usable grid widths are 378.46 and 254.00 mm. Reserve W + 25.40 by H + 15.24
per unit, allowing each side 5.08 for pins and 7.62 beyond the endpoints,
plus 7.62 above and below. The envelope origin is distinct from the body
origin. Place units in index order on each sheet, wrapping only as needed.

The tightest row ends at x = 396.24 on page 4. Its six envelopes occupy
375.92 × 104.14 mm. Page 3 ends at x = 360.68. Page 33 ends at x = 142.24.
The greatest A4 bottom coordinate is 134.62. No envelopes intersect.
This proves body capacity only. External circuits, wider warnings and
eventual routing may require reevaluation.

At implementation review, cross-probe each unit back to the same U1 and
one physical device. Prevent independent reannotation or swapping. For an
approved cross-page signal map its physical ID through matching child
hierarchical labels and parent sheet pins. Carry both polarity names and
the physical lane together. Check every intermediate path and return path.
An alternate role cannot create another terminal, port or assignment.
No ports, nets, symbols or sheet edits are part of this plan.
