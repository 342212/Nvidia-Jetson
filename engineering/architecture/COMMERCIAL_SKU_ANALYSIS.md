# Commercial ordering review · A05-R3

The commercial product is documented. **Neither candidate is qualified for
procurement.** No purchasing authority is granted. The two candidate columns
in the [matrix](MODULE_IDENTITY_MATRIX.csv) preserve the owner's reporting
order without ranking the codes or establishing interchangeability.

## Evidence boundaries

| Lead | What was supplied | What would close the gap |
| --- | --- | --- |
| A | [Jetson Linux R36.4.4 Quick Start](https://docs.nvidia.com/jetson/archives/r36.4.4/DeveloperGuide/IN/QuickStart.html) URL and reported association of P3701-0005 with JAO 64GB | Inspect the actual release's module and configuration table. Record module description, SKU, supported carrier and flash configuration separately. |
| B | Reported NVIDIA Jetson AGX Orin Series Modules Product Marking Specification, DA-11090-001 v2.3, two PNs and two PCN numbers | Inspect the marking legend and affected-product rows, plus the underlying notices. Require an explicit manufacturer bridge to the orderable product if the marking guide lacks one. |
| C and D | DS-10662-001 v1.81 p. 9 and DG-10653-001 v1.81 pp. 1, 16 | Commercial product and variant scope verified. No mapping from either PN to an assembly or FAB established. |

A and B are owner references in the task brief. Neither publication was
available in the offline set. OWNER_B in the [notice register](../requirements/PRODUCT_CHANGE_NOTICES.csv)
denotes this brief only. The [source catalog](../../documentation/nvidia/A05_SOURCE_CATALOG.csv)
contains no acquisition record for either lead. R36.4.4 firmware sources
and the release wiki cannot substitute for the Quick Start table.

## Candidate comparison

| Attribute | 900-13701-0050-000 | 900-13701-0050-0A0 | Evidence needed |
| --- | --- | --- | --- |
| Manufacturing origin | Unknown | Unknown | Manufacturer origin declaration and lot record |
| Label format and package marking | Unknown | Unknown | Marking specification keyed to each complete PN |
| Assembly, FAB and revision | Unmapped | Unmapped | NVIDIA assembly cross-reference and effective changes |
| Memory and storage configuration | Unverified per PN | Unverified per PN | Product table explicitly linked to each order code |
| Electrical compatibility | Open | Open | Revision-qualified pin, supply and sequencing deltas |
| Mechanical compatibility | Open | Open | Controlled mating, height, keepout and thermal drawings |
| BSP compatibility | Open | Open | Release support table, flash configuration and PCN dependencies |

The final three-character fields differ. No source establishes their meaning,
a successor relationship, a manufacturing site or a hardware delta.
Do not translate 0050 into board SKU 0005 or treat 0A0 as a FAB code.

## Change control and unit identification

The JP index mentions PCN211461 and PCN211462 under JetPack 7.2.1 and
PCN 214041 under 5.1.7. Both entries span several module families. The
release labels establish where the identifiers appeared. They do not
identify affected products, dates or minimum supported firmware.
No complete notice was available for these or the two owner leads.
The five leads are an initial screening list. Obtain the full NVIDIA
notice and errata history by product and exact PN, including supersessions.

For each affected lot, distinguish publication date from production cut-in.
Check the prior and replacement PNs, board FAB and revisions, serial or date
ranges and transition rules. Review changes to power, contacts, enclosure,
cooling, boot firmware and OS support. Record required regression checks
before accepting substitutions. For any future physical unit, reconcile
the supplier record and label with board ID, SKU, FAB and revision from
authorized identification data. Keep serial and lot records under appropriate
access controls. A supported family alone cannot identify a delivered unit.
