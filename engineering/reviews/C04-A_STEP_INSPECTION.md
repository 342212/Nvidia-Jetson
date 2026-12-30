# C04-A · Native module inspection

The supplied p3701-sku0-simplified.stp represents Creo assembly
245-13701-0000-000_ASM, exported 2023-01-31 12:31:37. Its README describes
a TTP adjustment. The AP203 formation label 1 / LAST_VERSION and internal
600-63701-BASE-A06 label cannot establish commercial module revision or FAB.
Schema CONFIG_CONTROL_DESIGN plus GEOMETRIC_VALIDATION_PROPERTIES_MIM.
The SI length contexts use millimeters. The raw digest matches the
[controlled record](../../validation/A05R2_step_validation.json).

FreeCAD 1.0.0 / OCCT 7.8.1 read the unchanged file without an explicit
healing or scaling step. The compound and all 19 solids pass isValid.
33 shells include ten open shells. There are 2,021 faces, 5,531 edges
and 3,540 vertices. Topological validity does not establish a watertight
assembly. The restricted inspection.json contains every solid bound, major
plane, open shell and all 21 child-to-parent placements across 15 products.
The reader follows STEP occurrence, representation and axis references
separately from the kernel import. Feature indices below are zero-based
for this hashed export only.

* The root M has the large PCB-like faces at Z 0 and 1.57. The four
  cylindrical axes of radius 1.75 in solid 1 have X 1.50 / 80.50 and
  Y −4.25 / 87.75. Count coincident half cylinders once. The rectangle
  is invariant to a half turn. The offset connector breaks that symmetry.
* Solid 2 has opposing notch faces 22/24 and 115/128. The two 0.60-wide
  wall pairs run between Y 66.56 and 68.06. Their in-plane centers are
  (8.95,67.31) and (73.05,67.31). Project their midpoint to the board
  face. It coincides to kernel precision with the 080-1502-000_4 occurrence
  origin (41,67.31,0) inside the identity-placed PCB assembly. The solid
  bounding center has Y 68.26. Centering by bounds would shift Y by 0.95.
  The local axes are X, −Y, −Z. There is no labeled 699-terminal datum
  set or verified commercial mating part number.
* Solid 4 face 16, area about 8,654 mm², is the TTP-side outer plane
  at +11.18. The 320-1885-000-LIDLESS_ASM occurrence is displaced −0.018
  in Z and includes the plate, spreader and memory parts. The bottom
  outside of solid 10 is −4.11. The connector solid reaches −4.777
  and its separate four-face open shell 3 reaches −5.11. Global bounds
  (−2.50,−8.25,−5.11) to (84.50,91.75,11.18) give 87 × 100 × 16.29.
  Values reported to drawing resolution describe this model only.

## Inputs and limitations

The private source register matched 21 hashes including the four
requested packages, the uncompressed STEP, C03-A2 archive and ten A05
and supplier inputs, Molex AS A3 and NVIDIA DS, DG, TDG and SCL.
See [A05 sources](../../validation/C03A2_sources.json) and the
[predecessor inspection](../../mechanical/A05R2_MODULE_MODEL_INSPECTION.md).
No standalone 203456-0003, 204843-0001 or 203456-0002 STEP was found
in the supplied material. The network proxy refused the Molex product
requests with 403 including retry. Availability elsewhere is unknown.
Do not translate a STEP product label into an order code.
