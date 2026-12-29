# C03-B input contract · Gate 9 held

## C03-B · mathematical inputs verified

The [machine-readable contract](C03B_KICAD_INPUT.json) describes the
isolated P3737 A05 C8 model. [Mapping and checks](../../reviews/C03-B_KICAD_MAPPING.md)
supersede historical unknowns for private reference geometry only.
The J3 origin is provisional. Preserve both per-site mask populations,
all holds and the complete separation of routed copper. Future native
inspection requires a separate assignment. The [remaining blockers](../../../validation/C03B_remaining_blockers.csv)
retain the release conditions below.

## C03-A3 · separate reference and release decisions

[Readiness by operation](../../reviews/C03-A3_C03B_READINESS.md) supersedes
the prior blanket hold **for future private reference work only**.
No implementation is assigned. For A05 reference math the controlling
evidence is the retained C03-A2 ledger plus A4/A7 and the verified transform.
A separate, isolated KiCad inspection could compare these inputs without
PS current ratings. Keep all electrical restrictions. No production
generator, library registration, PCB placement or order is authorized.

| Boundary | Current input and disposition |
| --- | --- |
| Reference geometry | Ready for calculations. Preserve 699 IDs, 16 omissions and 0.001 mm source precision. Top-side NVIDIA numbering already incorporates the mating inversion. |
| Private inspection | Conditional on a separate task. Preserve 456 + 243 mask populations explicitly and nominal Ø0.500 paste. Document the copper context. Never add generic peg holes from the AS example. |
| Production footprint | Held. The 235 full-coverage and 39 partially covered mask-edge cases require review of assembled copper, mask, vias and paste. Confirm the fitted pair, travel, reference datums and independent clearances. |
| Assembly | Held. Verify supports, hardware conflicts, mechanical and thermal load paths, electrical ratings, process and physical acceptance. |

Molex 2028280001-AS A3 is now available. See [mating controls](../../reviews/C03-A3_MATING_QUALIFICATION.md)
and [18 remaining evidence decisions](../../../validation/C03A3_remaining_evidence.csv).
The p9 support recommendation is an equivalent stack screen. Fig 17
specifies lateral X/Y offset only. No axial engagement range is verified.
The C8 reference demand reaches 8.53 mm and exceeds the upper support
recommendation by 0.38 mm. C5 has the same excess. Preserve the historical
snapshots below for provenance.

## C03-A2 supplement · reference inputs only

The [Molex review](../../reviews/C03-A2_MOLEX_RECONCILIATION.md)
and [dimension ledger](../../../validation/C03A2_dimension_reconciliation.csv)
supersede the historical UNKNOWN entries **for reference evidence only**.
The original C03-A snapshot below remains the historical baseline.
No values are released to a generator. A4 means 2048430001 PSD 000 A4.
A7 means 2034560003 PSD 000 A7. Dimensions are in mm.

| Input | Reference evidence | Production release condition |
| --- | --- | --- |
| Part pair | P3737 A05 J3 C8 203456-0003. A4/A7 sheet 2 mixed pair 8.00. A4 short pair 5.00 | Resolve module assembly, FAB, mating annotation and applicable PCNs. Select one approved pair |
| Numbering and position | [Carrier transform](../../../mechanical/connector/C03A2_ORIENTATION_TRANSFORMATION.md), J3 top 0° unmirrored, supplier rows reversed. Preserve all 699 IDs and 16 omissions | Independent frame, key and datum review |
| Pitch | A4/A7 sheet 2, mixed 0.90/1.30 steps, 1.50 rows and 0.20 stagger | Use controlled coordinate evidence after review |
| Copper | A4/A7 sheet 2 round Ø0.50 ±0.05 NSMD, position Ø0.05 C B A | Validate etch and registration |
| Mask and paste | Sheet 2 Ø0.60 ±0.05 mask. A05 Ø0.55/0.60 mask and Ø0.50 paste | Require process and stencil limits before adoption |
| Envelope | A4/A7 sheet 1, 64.70 × 22.00, free heights 4.91/7.91. A05 support axes 79 × 92 | Confirm seated stack, tolerances, model, keepouts and rework |
| Ratings and fit | Reference evidence only | Require supplier PS and AS, electrical and mechanical margins and explicit Gate 9 review |

## C03-A historical snapshot

C03-A handoff for a future assignment. **No footprint generation.**
Source keys follow the [identification register](../../reviews/C03-A_CONNECTOR_IDENTIFICATION.md).
UNKNOWN means no controlled value. The Molex rows name the required
source type. REFERENCE_ONLY values cannot be passed to a generator.
Dimensions refer to source conventions. Keep both stack alternatives separate.

| parameter | value | unit | source_document | revision | drawing_sheet | applicability | verification_status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Installed module MPN | UNKNOWN | code | NVIDIA assembly BOM | UNKNOWN | UNKNOWN | target FAB | UNKNOWN |
| Exact approved carrier MPN | UNKNOWN | code | NVIDIA + Molex pairing | UNKNOWN | UNKNOWN | REV-A | UNKNOWN |
| Candidate set | 204843-0001 and 203456-0003 | code | SCL | 20220316 | p1 | Orin series | NVIDIA_CONFIRMED |
| Physical contact population | 699 on 65 × 11 | contacts | SCL | 20220316 | p1 | both | NVIDIA_CONFIRMED |
| Logical numbering | A–H J K L × 1–65 excluding 16 voids | index | DG | 1.81 | pp5–7 | logical only | CONFIRMED |
| Terminal-to-pad map | UNKNOWN | index | Molex + P3737 | UNKNOWN | UNKNOWN | both | UNKNOWN |
| Contact pitch X | UNKNOWN | mm | Molex layout | UNKNOWN | UNKNOWN | both | UNKNOWN |
| Row spacing Y and stagger | UNKNOWN | mm | Molex layout | UNKNOWN | UNKNOWN | both | UNKNOWN |
| Terminal type and size | UNKNOWN | type and mm | Molex drawing | UNKNOWN | UNKNOWN | both | UNKNOWN |
| Pad shape | UNKNOWN | profile | Molex layout | UNKNOWN | UNKNOWN | both | UNKNOWN |
| Pad dimensions and tolerance | UNKNOWN | mm | Molex layout | UNKNOWN | UNKNOWN | both | UNKNOWN |
| Copper definition and layer | UNKNOWN | profile | Molex layout | UNKNOWN | UNKNOWN | both | UNKNOWN |
| Mask opening and registration | UNKNOWN | mm | Molex application | UNKNOWN | UNKNOWN | both | UNKNOWN |
| Paste aperture and stencil thickness | UNKNOWN | mm | Molex application | UNKNOWN | UNKNOWN | both | UNKNOWN |
| PCB thickness and surface finish | UNKNOWN | mm and process | Molex specification | UNKNOWN | UNKNOWN | both | UNKNOWN |
| Land-pattern view | UNKNOWN | side | Molex layout | UNKNOWN | UNKNOWN | both | UNKNOWN |
| Origin and axes | UNKNOWN | mm | Molex + P3737 | UNKNOWN | UNKNOWN | carrier | UNKNOWN |
| Rotation, mirror and zero direction | UNKNOWN | degree and parity | Molex + P3737 | UNKNOWN | UNKNOWN | F.Cu | UNKNOWN |
| Housing illustration | 64.70 × 22.00 | mm | DG | 1.81 | p8 Fig 3-1 | reference | REFERENCE_ONLY |
| Connector body outline and height | UNKNOWN | mm | Molex drawing | UNKNOWN | UNKNOWN | by suffix | UNKNOWN |
| Courtyard | UNKNOWN | mm | Molex + assembler | UNKNOWN | UNKNOWN | by process | UNKNOWN |
| Fabrication layer body and orientation mark | UNKNOWN | mm | Molex drawing | UNKNOWN | UNKNOWN | by suffix | UNKNOWN |
| Keying, fiducials and locating features | UNKNOWN | mm | Molex drawing | UNKNOWN | UNKNOWN | by suffix | UNKNOWN |
| Assembly clearance and tool access | UNKNOWN | mm | Molex + mechanical assembly | UNKNOWN | UNKNOWN | carrier | UNKNOWN |
| Mechanical datum to terminal array | UNKNOWN | mm | Molex drawing | UNKNOWN | UNKNOWN | both | UNKNOWN |
| Module notch from axes | 39.50 and 20.44 | mm | DS | 1.81 | p55 Fig 7-4 | module | REFERENCE_ONLY |
| Mated PCB separation | 5 or 8 nominal | mm | DG | 1.81 | p10 Figs 3-3/4 | C5 or C8 | CONDITIONAL |
| Seated range and engagement | UNKNOWN | mm | Molex specification | UNKNOWN | UNKNOWN | mated pair | UNKNOWN |
| 3D model alignment | UNKNOWN | mm and degree | Molex CAD + NVIDIA assembly | UNKNOWN | UNKNOWN | exact models | UNKNOWN |
| Manufacturing tolerances and coplanarity | UNKNOWN | mm | Molex + assembler | UNKNOWN | UNKNOWN | by process | UNKNOWN |
| Maximum under-module component height | Components prohibited | rule | DG | 1.81 | p10 | C5 | CONFIRMED |
| Maximum under-module component height | UNKNOWN | mm | mechanical assembly | UNKNOWN | UNKNOWN | C8 | UNKNOWN |

Obtain all applicable inputs for one explicitly approved configuration,
including manufacturer revision and sheet, authoritative terminal map,
independent layout registration, signed stack extremes and process
capability. Verify occupied and void sites, keying, all eight landmarks,
worst-case mechanical tolerances, model alignment, thermal access and
electrical ratings. Record supplier exceptions and reviewer disposition.
No dimension may be reconstructed from a ball diameter, the 65-column
span, the schematic, a screen measurement or the simplified model.
