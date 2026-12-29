# Native GUI inspection · C03-C

KiCad 10.0.9 on Linux. See the session-local setup in
[the regeneration guide](../../documentation/PRIVATE_FOOTPRINT_REGENERATION.md).
The recovered desktop save used a disposable project. The board stayed
byte-identical on that first save. The library differed only in UUIDs.
The prior session inspected A3, A4, C1, H6, J62, L53 and L63 and ran
Update Footprints from Library for J3. The separate replacement stress
case also checked the effective apertures under nonzero board defaults.

## Close, reopen and edit

Closed the previous PCB Editor and reopened its saved files under
`GUI Reload/ORION-Footprint-Inspection`. The dynamic loader trace
confirmed libkicommon.so.10.0.9, _pcbnew.kiface and the matching OCE,
VRML and IDF 3D plugins under the extracted KiCad 10 root. No 9.0.2
initialization appeared. Both editors closed normally.

* PCB Editor displayed 699 pads and zero vias, tracks, nets or unrouted
  connections. J3 front, 0°, board origin for J3 at (100, 75) mm.
  A3 showed (71.5, 82.7) mm, circular 0.500 mm SMD with no net,
  F.Cu, F.Mask and F.Paste.
* Tested Rotate then Undo and Save on this disposable instance. Ctrl+E
  opened embedded J3 at local (0, 0). Open in library resolved
  ORION_PRIVATE_FOOTPRINT. Checked the 699 count, reference fields,
  front mask and paste layer views and the inspection exclusions.
* A3 Clearance Overrides displayed +0.050 mm mask. The modal paste
  field appeared blank in this build. Select A3 in Footprint Editor
  and scroll the Properties sidebar to Overrides to see explicit paste
  distance 0 mm and ratio 0. The saved native fields confirm both.
  See the private GUI captures, particularly paste.png.
* The second board save changed UUIDs only. Saved board SHA-256
  `3f9f0503a07d8beca1381273e14f40a7b7771226cf48faf46083586e84eae017`.
  Independent KiCad API reload, source comparison and fresh CLI plots
  restored 699/699 sites with zero radial error. The new three-layer
  flash CSV matched the canonical file byte for byte.

This is a Linux GUI test. Windows 11 remains untested. A separate archive
test covers distribution integrity. No hardware or physical fit was tested.
