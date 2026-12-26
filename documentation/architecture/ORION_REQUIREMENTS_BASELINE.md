# ORION-X64 · Preliminary requirements baseline

REV-A · NVIDIA Jetson AGX Orin 64GB commercial production module · A06-P

[Offline dashboard](ORION_Requirements.html) · [Database and rebuild](../../engineering/requirements/database/README.md) · [Traceability matrix](../../validation/A06P_traceability.csv) · [Review](../../engineering/reviews/A06-P_REQUIREMENTS_REVIEW.md)

**164 commercial records are available for review. No requirement is approved for design.**
The complete inventory contains another four JAOi-only references and one
SKU0 CAD measurement. Commercial status is 118 preliminary, 45 blocked and
one requiring review. That last record preserves the unusual negative
lower entry for backup current in DS Table 7-1 without interpreting it as
a charging capability.

| Type | Commercial | All records |
| --- | ---: | ---: |
| Mandatory | 36 | 36 |
| Conditional | 77 | 77 |
| Recommended | 9 | 9 |
| Optional | 2 | 2 |
| Project target | 1 | 1 |
| Derived | 6 | 6 |
| Reference only | 33 | 38 |

A verified citation establishes what the document says. Feature support,
approved implementation and physical verification require separate evidence.
The database preserves 207 verified, nine partial and seven conflicting
citation links. The 223 links span [ten sources](../../validation/A06P_source_coverage.csv).
153 records have verified evidence, nine partial and seven conflicting.
A05 qualification remains [6/26 requests, including 4/9 P0](../../engineering/requirements/SOURCE_COVERAGE.csv).

## How to use the evidence

- Review EL012 and EL013 at the module connector. DS Table 7-2 gives
  HV 7 / 12 / 20 V and MV 4.75 / 5 / 5.25 V (min / typical / max).
  EL001–EL011 are stress limits. EL005 and EL006 cannot size a supply.
  The 60 W module ceiling provides no rail transient or inrush profile.
  L53 remains reserved. D37 backup is optional and input only.
- Retain the seven figure readings EL046–052 for review. The notation on
  EL049 cannot justify a numeric minimum. Check fault and normal sequences
  separately, including both supplies at L55 and back-drive on power-down.
- Treat connector labels as module identities. Do not copy the AN comparison
  as a pinout. The six disputed MUX entries remain reserved. Validate mating
  orientation before a symbol or footprint. J62 has a specific grounding rule.
- Respect UPHY block alternatives, USB recovery and role restrictions,
  DP2 AUX versus I2C6 and DMIC2 GPIO sharing. A documented mode creates no
  assignment. Six CSI inputs and 16 virtual channels per link establish no
  aggregate sensor count. Separate SPI initiator from target timing.
- Keep nominal module height, cover span and full simplified-model bounds
  separate. The plate temperature range cannot establish ambient limits,
  preload, enclosure clearance or cooling performance.

## Sheet-level readiness

[All 41 sheet counts](../../validation/A06P_subsystem_coverage.csv) derive
from the native hierarchy. The 214 associations cover 146 distinct commercial
records. Another 18 commercial records are cross-cutting or lack a direct
leaf. A requirement linked to two sheets counts once on each. A blocked
count reflects direct holds only. Always review the [dependency list](../../validation/A06P_open_dependencies.csv).

| Permitted review scope if separately assigned | SUB numbers | Sheets |
| --- | --- | ---: |
| Preliminary document and interface checks on unblocked items | 01–05, 08–09, 11, 13–14, 17, 19, 24–26, 28, 30–33, 35–38, 41 | 25 |
| Gap review only | 20 Type-C, 21 USB PD, 34 audio | 3 |
| No direct requirement evidence | 06 DC input, 07 input protection, 10 auxiliary power, 12 power monitoring, 15 NVMe, 16 wireless, 18 Ethernet connector, 22 USB hub, 23 Type-A, 27 camera power, 29 RS-485, 39 temperature monitoring, 40 indicators | 13 |

No circuit, component, footprint, lane assignment or routing decision follows
from this inventory. All 41 sheets remain unimplemented. No physical test,
production release, purchase or manufacturing authorization has occurred.
