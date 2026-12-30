# C04-A · Reference registration decision

**PASS_WITH_RESTRICTIONS for preliminary private inspection. Gate 9 HOLD.**
The rigid XY solution registers the supplied SKU0 model to the reference
carrier. It cannot establish a seated production module. No supplier
connector body, carrier outline, mounting holes, wiring or 3D association
was added to production.

## What the evidence supports

1. [Source inspection](C04-A_STEP_INSPECTION.md) found 19 valid solids,
   33 shells, 2,021 faces and 5,531 edges. The extra projection below
   the cover belongs to surface geometry. The TTP side is identified
   provisionally by its placement hierarchy and the outer planar face.
2. [Registration](C04-A_COORDINATE_REGISTRATION.md) fixes the reference
   position and yaw with four axes and holds out the connector origin.
   The occurrence is 0.005 mm below J3 in B Y. The wall-derived value
   is −0.004999990 mm. The small difference reflects STEP coordinates.
   No translation adjustment was applied.
3. A direct triad check independent of the SVD tested nine transforms
   at d = 0 and five study heights. Maximum round trip 1.78 × 10⁻¹⁵ mm.
   The GLB reproduces 165,252 body triangles and 699 projected centers.
   The largest component difference from the exported mesh or projected
   centers after conversion back from meters was 0.000003726 mm. This
   measures numeric transport only. Engineering dimensions use the
   B-rep, source coordinates and drawings.
4. The [stack analysis](C04-A_MECHANICAL_UNCERTAINTY.md) shows a 0.38 mm
   upper excess. Physical Z, roll, pitch and clearance under load remain
   unknown. The indicative surface heights do not qualify contact,
   interference, fasteners or cooling.

## Corrections and validation

* Initial recovery contained four parameter settings without individual
  save tests. Added native groups, a separate thermal face and five
  edit/save/reopen cases. All 3,540 translated vertices agree to the
  nearest nanometer and the 699 fixed circle centers agree individually.
  Actual disposable copies rejected a shifted projection and loss of
  topology. The headless graphics context produced a blank thumbnail.
  Replaced only the thumbnail with a CAD view. Other ZIP members of
  the FCStd were byte-compared after replacement.
* The preliminary viewer lacked direct support presets, camera reset,
  fit and thermal surface visibility. Added and exercised them offline.
  All five settings moved the solids, shells, thermal marker and notch
  together with no change in the three fixed layers. Tests included
  measurement, explosion, camera projection, navigation and visibility.
  Managed Chromium blocked direct file URLs. Chromium 156 with SwiftShader
  rendered the HTML bytes in a network-disabled page. No network request
  or page error occurred. Direct opening on other machines remains untested.
* Compared all ten illustrated pages visually. Corrected a leader pointing
  between the two open shell traces and a plane caption crossing a leader.
  Distinguished the oblique detail from an isometric view. The SVG sections
  and datum plan parse without external references. PDF content is in bounds.
* 227 repository tests passed, including all 203 baseline tests, one
  valid registration control and 23 negative cases. Zero failed, skipped
  or unavailable repository tests. No false acceptances or false rejections
  in those controls. No physical mating, mechanical loading, thermal test,
  supplier terminal comparison or independent human sign-off.

## Evidence needed before any C04-B integration

Use the [13-item evidence register](../../validation/C04A_remaining_evidence.csv).

* **Identity** — Obtain the exact commercial 64GB assembly and FAB,
  installed mate BOM/AML or NVIDIA confirmation, matching module model
  or controlled equivalence, and a disposition for 203456-0002. The
  STEP occurrence label 080-1502-000_4 cannot identify the installed MPN.
* **Datum chain** — Obtain revision-matched supplier STEP models and
  drawings for both verified halves. Require axes, seating planes,
  indicator, post-reflow ball geometry and at least three non-collinear
  terminal references. Check the complete map where available.
* **Loaded stack** — Obtain Molex 2028280001 PS 000, travel, wipe,
  compression, force, coplanarity and angular limits. Resolve support
  height spread and corner proximity, M2/M3 hardware, PCB bow, clamp,
  cooler, stiffener and TIM loads. Establish keepouts and clearance
  through insertion, service and removal. Review tolerances and verify
  physically before release.

See the [acceptance matrix](../../validation/C04A_acceptance_matrix.csv)
and [private reproduction guide](../../documentation/C04A_REPRODUCTION.md).
C04-B requires a separate assignment. No procurement or build approval.
