# C03-D · Native editor and DRC observations

Debian GNU/Linux 13, KiCad 10.0.9 with session-local APPDIR, stock
data and configuration as described in the [launch guide](../../documentation/PRIVATE_FOOTPRINT_REGENERATION.md).
The GUI used a disposable extraction in a path containing spaces.
The pre-existing editor was left alone. The global table digest passed.

PCB Editor showed 699 pads, zero tracks, vias, nets and unrouted
connections. F31 at board (98.9, 75.2) mm was a circular 0.500 mm SMD
at 0°, F.Cu with F.Paste and F.Mask. Opened embedded J3, then the actual
project library via Open in library. The Properties sidebar showed F31
and F32 with +0.025 and +0.050 mm mask expansion respectively, both
with paste distance 0 mm and ratio 0. Saved, closed, reopened the board
and followed the library link again. The board stayed byte-identical.
The library changed only in UUIDs. Saved library SHA-256
`1fbf7f80d5b768ac6438a083d865b5cf3e600a031e17feb24a9fdbe36b2852f3`.
These are Linux observations. No Windows GUI or physical testing.

Fresh CLI DRC used --severity-all --all-track-errors --format json on a
disposable board. Its unmodified report SHA-256 is
`68c536a975af8330599b8048941684c29ba4925a5b2167ad37c5b3d7f06b7fa9`.
Against C03-C final.json only the time and board object UUID differ.

| Finding | Disposition | Reason |
| --- | --- | --- |
| invalid_outline · error | INSPECTION_FIXTURE | No carrier outline belongs to the isolated fixture. |
| missing_courtyard · warning | UNRESOLVED_MECHANICAL_EVIDENCE | The production envelope, keepouts and process allowances remain open. |

No additional violations, exclusions or unconnected items appeared.
Retain both findings. No parity claim, mechanical waiver or release.
