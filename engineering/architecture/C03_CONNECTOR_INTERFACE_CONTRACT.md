# C03 · Module-to-carrier connector interface contract

## C03-A3 · current scope

The historical acquisition and geometry gaps below are superseded by
the [A05 evidence](../reviews/C03-A2_REFERENCE_DESIGN_INTEGRATION.md)
and [Molex AS A3 review](../reviews/C03-A3_MATING_QUALIFICATION.md).
[Reference-only readiness](../reviews/C03-A3_C03B_READINESS.md)
allows a future separately assigned mathematical study or isolated
inspection. Production Gate 9 remains held. Retain the earlier release
requirements and all electrical restrictions.

## Historical C03-A disposition

**Evidence readiness — INSUFFICIENT_EVIDENCE.** Updated by C03-A.
No connector or height is selected. No footprint, board transform, pad
geometry, BOM choice or manufacturing authorization is established.
Scope is the commercial NVIDIA Jetson AGX Orin 64GB production module.
Confirm exact order code and assembly revision before applying dimensions.

## C03-A evidence update

The [C03-A register](../reviews/C03-A_CONNECTOR_IDENTIFICATION.md) supersedes
the earlier missing-source status for SCL 20220316 and TDG 1.3. NVIDIA lists
204843-0001 (2.5 mm, 5 mm stack) and 203456-0003 (5.5 mm, 8 mm stack)
as carrier candidates. Neither the installed half nor the chosen pair
has been verified by Molex. The supplied P3737 ZIP exceeded the transfer
limit. Reference copper remains unexamined.

The [orientation check](../../mechanical/connector/C03A_ORIENTATION_ANALYSIS.md)
identifies the drawing reflection only. Both end recesses on the simplified
model reconcile the notch offsets, without establishing pad coordinates.
The [stack analysis](../../mechanical/connector/C03A_STACKUP_CALCULATIONS.md)
preserves separate spacing assumptions and open thermal limits.
Use the [field contract](connector/C03B_FOOTPRINT_INPUT_CONTRACT.md)
for outstanding evidence. C03-B has not begun.

## Controlled facts

References use printed pages of NVIDIA **Jetson AGX Orin Series Modules
Design Guide** DG-10653-001 v1.81 (DG) and **NVIDIA Jetson AGX Orin
Series Modules Data Sheet** DS-10662-001 v1.81 (DS). Source identities
are recorded in the [offline register](../../documentation/nvidia/A05R2_EMBEDDED_FILES.md).

| Evidence | Confirmed information | Constraint on subsequent work |
| --- | --- | --- |
| DG p8 Fig 3-1 and text | 699-contact Molex Mirror Mezz family. NVIDIA directs selection to the Supported Components List. | Family and illustration alone cannot identify either orderable half. |
| DG Tables 2-2/3 pp5–7, embedded Pin Descriptions 1.5, DS §6.2 p47 | 699 occupied positions in an 11 × 65 logical grid. Letters A–H, J, K, L. Indices 1–65. Sixteen voids at 1, 2, 64 and 65 on A, B, K and L. | Preserve every occupied identifier, including reserved contacts. No extra locations or inferred pads in blank cells. Keep the populated map private. |
| DG pp8–9 Figs 3-1 and 3-2 | Upright carrier layout uses a mirrored pinout relative to Molex. Mated numbers correspond. | Verify the actual physical transform against both manufacturer views and NVIDIA layout before any placement. |
| DS §7.3.1 pp53–55 Figs 7-1…7-4 | Nominal module envelope 87 × 100 × 16 mm. Fig 7-2 shows the four module holes on a 79 × 92 mm pattern. Fig 7-4 shows 39.50 and 20.44 mm offsets to the illustrated connector midpoint/notch from the depicted hole centerlines. | Reconcile view, hole datums, notch and outline against the exact assembly drawing. These module offsets do not define a pad origin or carrier drill sizes. |
| NVIDIA module STEP ZIP dated 20230131 | The checked ZIP contains a simplified P3701 SKU0 STEP and a TTP height-change note. Header assembly 245-13701-0000-000. SHA-256 `c2e469b0a5b3dacc49fbc80ac719e2f20b7b329ff5f55e5a89f0d3d3463b864b`. | Secondary geometry comparison only. No confirmation of the target FAB, exact connector or tolerances from the file. |

### Viewing and mating conventions

The following are landmarks as drawn in DG Fig 3-2. They do not define
KiCad X/Y coordinates. Keep the sheet's logical names unchanged.

| Depiction | Upper left | Upper right | Lower left | Lower right |
| --- | --- | --- | --- | --- |
| Module in the figure | A3 | A63 | L3 | L63 |
| Carrier upright / layout | L3 | L63 | A3 | A63 |

Record separately the vendor mating-face view, termination-side view,
recommended PCB view and carrier assembly side. A drawing may already
include the reflection. Derive one documented transform per view with
origin, positive axes, handedness, side, rotation, units and feature
datums. Check all four landmarks, key/notch, asymmetric internal positions
and the full 699-position correspondence against the reference layout.
Require one-to-one agreement, including all 16 voids. A visual overlay
of repeated ground or supply banks alone cannot prove orientation.

### Stack, clearance and tolerances

* DG §3.2 p10 Figs 3-3/4 illustrates 5.5 mm carrier connector height
  with 8 mm nominal board spacing and 2.5 mm with 5 mm nominal spacing.
  For the short option NVIDIA prohibits components under the module.
  Neither case grants unrestricted clearance under the assembly.
* DG §§3.2–3.3 pp10–12 shows ±0.2 mm in the figures and uses ±0.15 mm
  for the connector spacing examples. Tables 3-1/2 use example standoffs
  of 4.2 and 1.2 mm respectively with ±0.13 mm tolerance. Keep these
  contexts separate. Obtain part-specific limits before determining a
  stack. Model connector seating, contact sweep, cover and solder
  variation, spacer/washer tolerances, board flatness, warp and loading.
  Check worst cases for incomplete engagement and excessive compression.
* DG §3.4 p13 requires parallel mating and describes a fixture within
  ±2°, four top M3 screws at 4.5 in-lbf and removal rocking within ±3°.
  These are assembly references. Verify the actual fixture, support
  and load limits separately from pad placement tolerances. Reserve
  tool and removal access, connector insertion sweep, thermal plate,
  under-module, fastener and enclosure clearances.

## Required release evidence after C03-A

Obtain controlled copies with document ID, revision, effective date,
applicability, page or drawing view and checksum. See the
[acquisition queue](../../documentation/nvidia/A05_REQUIRED_DOWNLOADS.md).
The following groups remain incomplete.

1. **NVIDIA Jetson AGX Orin Series Supported Components List** (20220316 obtained, verify current effectivity) and
   commercial ordering-code to assembly/FAB crosswalk, applicable PCNs
   and errata. Establish complete manufacturer part numbers and suffixes
   for the installed module connector and permitted carrier mate for
   each candidate stack. Confirm the exact pairing in Molex documentation.
2. **Molex Mirror Mezz application guide 2028280001-AS-000**, [as
   referenced by NVIDIA](https://www.molex.com/pdm_docs/as/2028280001-AS-000.pdf),
   current applicable revision, plus part-specific product specifications,
   sales/customer drawings for both halves, mating matrix, height and
   engagement limits, mounting and handling requirements. The guide
   number is a document identifier. Exact manufacturer pairing is unverified.
3. **Molex recommended PCB layout / land-pattern drawing for the approved
   carrier MPN**, including contact indexing and view, pitch, locating
   features, tolerances, solder mask and paste guidance, stencil/reflow,
   coplanarity, component outline and keepouts. Verify requirements with
   the intended fabrication and assembly capabilities. Record deviations.
   No pad dimensions may be derived by scaling a PDF or STEP model.
4. **NVIDIA revision-matched module mechanical and interface control
   drawings**, stack and keepout drawings, suitable module and connector
   3D models, **Jetson AGX Orin Thermal Design Guide** (1.3 obtained), mounting loads,
   plate, fastener and service envelopes. Obtain the actual enclosure
   and carrier constraints for clearance checks.
5. **NVIDIA P3737 reference carrier specification and matching design
   package** with native layout, assembly drawing, schematic, connector
   BOM, stackup and revision-matched mechanical data. Use these to
   verify orientation and alignment. Confirm any reference-to-production
   differences explicitly.

Gate 9 remains open until the sources agree, the approved pair and stack
are traceable, and a separate review verifies the contact transform,
datum alignment, worst-case fit, process limits and all keepouts. Any
discrepancy stops physical implementation. No physical design is authorized.
