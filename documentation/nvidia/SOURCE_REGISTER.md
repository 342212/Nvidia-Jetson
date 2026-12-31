# A04 source register

The following two NVIDIA uploads are the sole technical sources for this extraction.
Retain originals outside Git subject to NVIDIA redistribution terms.

## A · TB_10749-001 · revision 1.2 · July 2022

NVIDIA Jetson AGX Orin Series — A Giant Leap Forward for Robotics and Edge AI Applications.
Technical brief by Leela S. Karumbunathan, 21 PDF pages.
`nvidia-jetson-agx-orin-technical-brief.pdf`

SHA-256 `6b9fe50c2d00a4e3fc5354da9f703e8033ed031f21b7c07381a2d043d2bab83c`

Use Table 1's 64GB and common cells plus applicable series text.
Exclude the 32GB column and developer kit pp. 17–18. In particular, Table 3's
32GB memory and carrier headers describe the kit. Revision history p. ii
removes UFS despite residual mentions.

## B · DA-11926-001 · revision 1.2 · September 10, 2025

Jetson T5000 and Jetson AGX Orin Series Interface Comparison and Migration.
Application note, 32 PDF pages.
`Jetson_Orin_Thor_Migration_AN_DA-11926-001_v1.2.pdf`

SHA-256 `e056abab4bbd3f99732fc12834774778f1c4262b21bb068d78a1b5c6161805ac`

Page 1 defines Orin as AGX Orin 64GB unless stated otherwise. Use Orin
columns, explicitly common merged cells and applicable text. Blank cells
supply no evidence. The migration direction is toward T5000. Revision 1.2
explicitly warns about pin incompatibility.

## Reading the records

[Requirements](../../engineering/requirements/) use the document ID above.
For Arabic printed pages add 2 for A or 4 for B to get the one-based PDF
page. Printed ii is PDF page 2. Section names locate prose outside tables.

| Prefix | CSV | Scope |
| --- | --- | --- |
| M | [Module](../../engineering/requirements/module_specifications.csv) | Compute, memory, storage and video |
| I | [Interfaces](../../engineering/requirements/interface_capabilities.csv) | Capabilities and mapping examples |
| P | [Power](../../engineering/requirements/power_requirements.csv) | Modes, rails and backup |
| H | [Mechanical](../../engineering/requirements/mechanical_requirements.csv) | Envelope, mating and thermal constraints |
| C | [Conflicts](../../engineering/requirements/document_conflicts.csv) | Open questions, with comparison references in notes |

HIGH / SOURCE_CHECKED means a direct transcription or normalization of an
explicit claim. MEDIUM / REVIEW_REQUIRED marks disputed, ambiguous or incomplete
evidence. Confidence concerns extraction only. A direct claim may still have
a related C record. Neither status authorizes implementation.

Layout-preserving text was checked against raw PDF text for numeric value
tokens and printed page references. Rendered spot checks included A p. 4
and B pp. 5–7 and 9–10 for column boundaries, signs and merged rows.
Page-level matching alone cannot resolve contradictory source statements.

## A05 update · controlled acquisition blocked

The A04 source history above remains intact. The [A05 catalog](A05_SOURCE_CATALOG.csv)
uses TB for A and AN for B. New software sources provide supporting evidence
only. See the [acquisition report](A05_ACQUISITION_REPORT.md) for date,
integrity checks, metadata conventions and access restrictions. Follow the
[applicability review](A05_DOCUMENT_APPLICABILITY.md) before reusing a claim.

## C04-B2 · Supplier cross-reference for SRC-008

Molex Product Specification for Mirror Mezz, **2028280001 PS 000 A2**,
EC 641902, 2020-08-18, 6 sheets. Supplied 2028280001-000.pdf, 386116 bytes,
SHA-256 `9ca9361b59aa853a5299cf73b6eb591b09bded2aff666e01c14f35605d8c6a20`.
Currency unverified. [Scope and evidence](../../engineering/reviews/C04-B2_MANUFACTURER_QUALIFICATION.md).
This receipt updates the PS gap in C03-A3. The remaining assembly and
supplier gaps still apply. No NVIDIA source ID or release status changes.
