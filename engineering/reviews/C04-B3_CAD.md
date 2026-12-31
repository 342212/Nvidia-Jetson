# C04-B3 | Connector CAD qualification

## Source boundary

Private inventory.json pins SHA-256, lengths, PDF metadata, page objects, 3D indicators, archive members and the TraceParts identity. B1 and B2 retained manifests were checked before reuse. No CAD payload or populated terminal data belongs in Git.

| Source | Identity, representation and limits |
|---|---|
| Submitted 198369027-659-2034560003.zip | CRC and both member copies verified. TraceParts 90-09042024-064679 v1.0.4 identifies Molex 2034560003, 5.50 mm BGA, 7 pair, 11 rows, 699 circuits. Catalogue version is not a Molex drawing revision. |
| 2034560003.stp | SHA-256 af99d9fe2f479d0eedb352983c0de541384bd5212342aad2131bfb2dcc82b2bd. TraceParts S.A.S., Spatial InterOp, 2026-02-11. AP242 millimetre solid, generic internal product. Sidecar and dimensions support identity for inspection. No supplier certification of release or populated detail. |
| Retained Molex 2034560003 PSD 000 A7 sheet 1 / 2 | 5.5 mm class. Compare outline, A3, height and layout, in mm. Static drawing governs nominal comparison. |
| Retained Molex 2048430001 PSD 000 A4 sheet 1 / 2 | 2.5 mm class, 64.70 × 20.10 mm, 4.65 and 4.91 mm height callouts. Candidate only. No native mate or identified 203456-0002 recovered. |
| Retained NVIDIA p3701-sku0-simplified.stp | SHA-256 eda6573c8bf8d5ee32414e16eee6e923c0a20848174a1fa7307e52e2aaf756ba. Simplified mm solid assembly, commercial revision unestablished. Occurrence 080-1502-000_4 supplies an envelope and notch reference only. |
| Submitted Molex 2028280001 PS 000 A2 and AS 000 A3 | Match prior controls. Family requirements and application guidance in C04-B2 remain applicable within their stated limits. No installed SKU proof. |
| Submitted 2043581506-EE A p1, EC616509 | Different series. 11 mm, 14 differential pairs, analytical HFSS 56-port model, validation pending. Inapplicable to this mechanical stack. |
| 2043581506SP-000.zip | Above 32 MiB attachment transfer limit. No bytes or hash available. EE names 2043581506-SP_RevA_11mm_14pr.s56p. Archive content unverified. Request split original for inventory closure. |

Static PyMuPDF inspection of 49 pages across the five available Molex PDFs found vector paths with occasional images, zero embedded file names and no 3D annotation, PRC, U3D, rich media or STEP signatures in the object and decoded stream scan. No executable content run. [Manufacturer 3D PDF](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/3dcadmodelspdf/203/203456/2034560003.pdf) returned CONNECT 403. Its representation is unknown. No images used as CAD.

## Native import

FreeCAD 1.0 and STEPControl via OCP are separate transfers sharing the OCCT kernel. One root, one valid solid, one closed shell, 16,011 faces (zero invalid in FreeCAD), 48,920 edges, 31,904 vertices, volume 6939.414835 mm³. No separable material stack or named contacts. Exchange frame #46–48 has zero origin and standard +Z/+X. #18 uncertainty 0.000001 mm concerns exchange precision only.

Free bounds span 64.70 long by 22.00 mm overall. Four 0.30 mm deep end walls yield the independent notch reference. Two conical guide features distinguish the sides. Maximum Z minus the −25.00 housing limit gives 7.65 mm. Free extremum to ball tangent gives 7.908742 mm, rounding to A7's 7.91. Neither measurement predicts solder collapse or installed spacing. Class labels do not guarantee separation.

Both readers agree on the 628 spherical patches, two per distinct R0.30 ball. Only 314 centers are present. The mating side has 699 paired R1.00/R1.10 cylindrical bands of width 0.44 mm. These are separate observations. A curved beam cannot substantiate a missing solder termination, internal continuity, wiping action or elastic response.
