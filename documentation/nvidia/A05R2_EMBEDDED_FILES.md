# Offline evidence inventory · 2026-12-26 UTC

All four supplied filenames and byte counts agree with the brief. One original
per expected size was found. No duplicate uploads. The [catalog](A05_SOURCE_CATALOG.csv)
records internal identifiers, applicability and release caveats. NVIDIA branding,
file structure and digest matching establish local consistency only. No independent
publisher signature, official checksum or current-release verification.

| ID | Filename | Bytes | SHA-256 | Revision / date evidence |
| --- | --- | ---: | --- | --- |
| DS | Jetson-AGX-Orin-Data-Sheet_DS-10662-001_v1.81.pdf | 862936 | `052d20bca6e86fe801c897eeb334959a8e847327300eee300ee8ccc8bf878e6f` | 1.81 / 2026-06-01 |
| DG | Jetson_AGX_Orin_Series_Design_Guide_DG-10653-001_v1.81.pdf | 3763814 | `ec8bdadfe7a534cfe7e8eb0cd3a4cf0a103a7df5f5b09b40a2e553c4fa7726a0` | 1.81 / 2026-05 |
| MUX | Orin_Jetson_Series_Pinmux_Config_Template.xlsm | 2333558 | `157112b28fd6c6ce5d1521a9ff0784518b549d74c384c834d7e5cc02fd84fc10` | 2.2 / 2026-10-30 |
| STEP | Jetson_AGX_Orin_Module_3D_STEP_Model.zip | 850660 | `c2e469b0a5b3dacc49fbc80ac719e2f20b7b329ff5f55e5a89f0d3d3463b864b` | 20230131 / UNKNOWN |

## Attachment inspection

pdfdetach and PyMuPDF were available. pikepdf was absent. Both PDFs were
readable without a password. Checked name trees, file specifications and
page annotations. DS had zero files and DG had four named files, four
file specifications and no additional attachment annotations. Section 6.2
of DS p. 47 describes a simplified attachment absent from these bytes.
DG §1.2 p. 2 lists all four items below. Each was extracted directly from
DG into external storage, hashed and opened as OOXML without executing code.

| ID | Filename | Bytes | SHA-256 | Revision / date evidence |
| --- | --- | ---: | --- | --- |
| BRING | Jetson_AGX_Orin_Bringup_Checklist.nvxlsx | 27747 | `8f78abb4db39fbbb480f4c3ecf52c6e6831ec118cb6cafea2b95ffa876359c32` | 20230428 / 2023-04-28 |
| LAYOUT | Jetson_AGX_Orin_Series_Layout_Checklist.nvxlsx | 52440 | `698393c875c799b2a9955fd5c69425798b958fe2783294ee8a1e7f946cb2ece3` | 1.0 / 2023-03-16 |
| PIN | Jetson_AGX_Orin_Series_Pin_Descriptions.nvxlsx | 93663 | `c544f3a26dfaa51cf0fe6e88b5080eeb7967f7c2c11da1d274ced97f247e2682` | 1.5 / 2023-05-01 |
| SCH | Jetson_AGX_Orin_Series_Schematic_Checklist.nvxlsx | 254697 | `dadb2b8525de0ec8ca1a38b773ece41e8feb648e9b5744ed365b92b4842cb25a` | 1.5 / 2023-06-07 |

BRING contains Checklist and FAQ. LAYOUT has nine sheets including General
and interface checklists. SCH has fourteen including Power and signal
termination checks. PIN has revision history, descriptions and matrix.
[Machine inventory](../../validation/A05R2_validation.json) lists every tab.
Attachment identifiers in the catalog combine parent and role for lookup.
The workbooks retain independent revisions. The older SCH entries cannot
replace device ratings.

## Connector audit

Compared Jetson_AGX_Orin_DG column C rows 2–700 with the populated
Jetson_AGX_Orin_Pin_Matrix cells B2:L66, using row numbers from A and
header letters A B C D E F G H J K L. Positions A, B, K and L are absent
at 1, 2, 64 and 65 in the matrix. These sixteen blank intersections are
outside its contact set. No sequential numbering was synthesized.

**699 unique positions in each view, zero duplicates and zero missing positions.**
695 current labels agree literally. A3/L63 add ground-loop aliases to
presence signals. J62 includes a grounding instruction and L53 distinguishes
JAO reserved from JAOi SV. Verify the explicit J62 exception in DG p. 112
and PIN row 395. Two views of one source are a consistency check.
The guide's mirrored carrier orientation (p. 9) still needs the manufacturer
drawing. Neither pin type placeholders nor a complete identity list certify
electrical behavior for a specific FAB. No pinout or vendor sheet is republished.

## Retention

PDF notices (last pages) require NVIDIA's prior written approval for
reproduction and additional conditions. MUX Customer-Readme B38 provides
disclaimers, without a verified redistribution grant. Treat the STEP archive,
PDF attachments and workbook internals as controlled. MUX contains a VBA
project, no detected external relationships. STEP contains only the two
members in the [inspection](../../mechanical/A05R2_MODULE_MODEL_INSPECTION.md).
Originals remain outside Git. For strict replay use an authorized external
directory containing source IDs with lowercase extensions, including DS.pdf, DG.pdf, MUX.xlsm, STEP.zip and
BRING.nvxlsx, LAYOUT.nvxlsx, PIN.nvxlsx and SCH.nvxlsx from DG. The current
session used /workspace/a05/evidence with extracted bytes in /workspace/a05/r2.
Availability in later sessions is unconfirmed.
