# C02-B · Contact conservation

**699 unique commercial positions, 699 single owners, zero lost or added
contacts.** Names are the verified module names. Repeated names on supply,
return and reserved positions retain separate pin numbers, instance UUIDs
and endpoints. See [C02-A ownership](../architecture/symbol/C02A_SELECTED_ARCHITECTURE.md)
for the complete functional inventory and [per-unit dimensions](../../validation/C02B_visual_validation.json)
for the observed counts.

## Evidence chain

The five original hashes and seven controlled snapshot hashes in the
[C02-SV register](../../validation/C02SV_controlled_regressions.json)
matched the restored private data. The existing connector, architecture
and policy validators passed, including PIN 1.5 from DG 1.81, DS 1.81 and
MUX 2.2. The [manifest builder](../../scripts/verification/verify_orin_preview_manifest.py)
also checks the separate independent extraction and pair records.
The graph trace preserves 3,419 historical links and verifies the 3,417
corrected links in the current connector and policy. Only the two
previously corrected management rate edges differ.

Before any actual native generation the ordered, populated manifest was
frozen outside Git at SHA-256
`099fa933123d47668bc9466e24107eaebfe46168044ae59728500f1812ea4ba7`.
It joins the A06-C commercial registry, A06-V baseline and independently
extracted fields, pair polarity, C02-A owners and sections, C02-V reviewed
types, source locations, approval states, obligations, restrictions and
finding IDs. The documented L53 commercial exception remains explicit.
The E26/E27 direction discrepancy does not reverse the physical pair.

## Conservation checks

| Inventory | Result |
| --- | --- |
| Main supply bank | 49 visible contacts, two separated input groups |
| Ordinary ground | 245 individual contacts, five banks of 49 in reviewed matrix order |
| Other positions | 405 visible positions including the separate RTC and strap obligations |
| Differential pairs | 93 complete P/N pairs in one owner each, 186 contact positions |
| Restricted | 279 boxed positions including 55 quarantines |
| Unit identity | U1A through U1AD, one logical U1, 30 locked placements, one root |
| Protocol and electrical assignments | None |

The [native verifier](../../scripts/verification/orin_native_evidence.py)
compares both definitions to the manifest, checks all instance UUIDs and
pin locations, then cross-checks XML membership, name, electrical type and
singleton net partitions. Native PDF position checks are independent of
the SVG inventory. The private per-contact register, original sources and
populated application data stay outside Git. Only aggregate evidence and
reproduction code are published.
