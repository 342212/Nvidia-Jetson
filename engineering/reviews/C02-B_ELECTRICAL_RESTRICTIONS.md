# C02-B · Isolation and unresolved electrical evidence

**No connections authorized.** The private inspection policy forbids every
attachment. Production obligations remain in the controlled policy and
manifest. The [C02-V decisions](C02-V_PIN_TYPE_DECISIONS.md) and
[remaining engineering requirements](../../validation/C02V_remaining_blockers.csv)
are unchanged. Module identity is commercial 64GB at family level.
Ordering code, FAB, PCNs and BSP applicability remain unverified.

| Classification | Positions | Private treatment |
| --- | ---: | --- |
| Preliminary acceptable | 475 | 420 candidates plus 55 extra template quarantines |
| Supported revisions | 40 | 37 commercial open pin types and three specific passive representations |
| Review required | 178 | Preserve candidate and visible review, mode, strap, ID or limit hold |
| Critical block | 6 | No drive or termination inference |
| Total | 699 | 279 extra restrictions, all permissions denied |

* E26, E27, A61, J60 and L52 retain unspecified electrical type.
  L55 retains the held historical input candidate. All six are visibly
  BLOCK. H40 and K40 retain separate unspecified ID conditions.
* The six legacy positions L41, L42, L44, L45, L47 and L59 remain
  reserved. Commercial L53 excludes the Industrial-only supply. All 37
  commercial opens are visible native no_connect pin **types**. Their
  drawn crosses are intrinsic to KiCad. No schematic markers were placed.
* J62 remains outside the 245 ordinary returns. The boxed 0R TO GND
  annotation describes a mandatory future series path. No resistor,
  ground symbol or bypass is present. A3 and L63 keep the two presence
  loop obligations without a carrier short. Only these three reviewed
  positions are passive.
* D37 remains in the separate standby unit with a voltage-limit hold.
  All 55 quarantines (48 CSI and seven USB2 defaults) remain visible.
  No UPHY allocation, alternate role or pinmux selection is implied.

## Observed diagnostics

Used the [C02-V native open-pin experiments](../../validation/C02V_erc_experiments.json)
to derive expectations from each reviewed type before running ERC.
All 662 pins other than the 37 native open types produced an unconnected
error. All 119 input and 295 power input positions additionally reported
missing drive. All 1,076 findings matched a unique expected contact and
rule, source location and pin UUID. No diagnostic was suppressed or
excluded. Project settings retain factory defaults. The full JSON and
individual dispositions are inside the private kit.

ERC returned 5. The strict C02-S verification returned 1 and
REVIEW_REQUIRED with no other findings. The independent source and XML
checks agreed on 699 isolated terminals. Native simulation, board and BOM
exclusions are present on the definition and units. XML confirmed both
manufacturing exclusions and no footprint. The default BOM contained
only its header. These [containment checks](../../validation/C02B_containment_results.csv)
cannot establish actual driver compatibility, sequencing, configured
behavior or physical performance. No PCB transfer or bench test was run.
