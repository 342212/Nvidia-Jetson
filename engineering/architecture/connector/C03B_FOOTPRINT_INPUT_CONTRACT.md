# C03-B input contract · Gate 9 held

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
