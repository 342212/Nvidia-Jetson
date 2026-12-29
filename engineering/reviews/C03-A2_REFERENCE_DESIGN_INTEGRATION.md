# C03-A2 · P3737 A05 reference integration

## Identification

**J3 is C8, Molex 203456-0003.** The P3737 A05 design BOM
(699-13737-0000-500, K Design, effective 2023-10-11, exported 2023-10-23)
has one J3 occurrence across 2,908 rows of NvidiaMultiLevelBOMWithAML.
Row 1463 gives “Interconnect (SMD)  MIRROR MEZZ 7PX11R 5.5mm HEIGHT”,
quantity 1, Molex-Japan Co., Ltd. No alternate J3 AML entry is listed.
The abbreviated title cannot establish array size. The layout uses
65 × 11 less 16. The BOM height describes the connector half, not the stack.

Valor CAD comp_+_top/components CMP 0 and its properties tie J3 to NVIDIA
080-1489-000, CVM_CONNECTOR, fixed placement, parent CON_B2B_699_CVM_65X11_MIRROR.
The ASCII package is CON_MIRMEZ_699_BGA_ST_P009_P013_P015_REVERSE.
Assembly 142-13737-1000-A05 sheet 1 and Concept P3737-A05 sheets 3–5
support populated design intent. No specific assembled unit was inspected.
C5 (204843-0001) is the other candidate, absent from this J3 BOM entry.
ORION-X64 selection remains open.

## Evidence custody

[Ten original file fingerprints](../../validation/C03A2_sources.json)
bind filenames to SHA-256 and byte counts. Private copies matched uploads
byte for byte. Five PDFs parsed without repair. All ZIP and XLSX members
passed CRC checks, including a separate gzip test on the inner Valor
616-13737-1000-A05.tgz. The A05 layout binary has an Allegro database
signature. Native Cadence reopening and equivalence to the supplied ASCII
export remain untested. Revision keys are P3737 A05, Molex 2034560003
PSD 000 A7 (2024-08-13) and 2048430001 PSD 000 A4 (2021-05-19).
The later A7 issue supports comparison today, without establishing the
issue used for the historical layout. File integrity does not certify provenance.
