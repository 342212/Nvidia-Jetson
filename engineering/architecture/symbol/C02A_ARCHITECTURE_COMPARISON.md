# C02-A · Choosing the module partition

**Use C, the hybrid partition.** A reviewer can inspect a whole UPHY block
without following an assumed protocol across pages. Five ground units and the
primary rails fit together. Each ordinary exclusion stays apart from usable
signals. The cost is two more unit references than the functional layout and
14 more than a regional layout, all under the same U1.

## Experiment

The [planner](../../../scripts/generation/plan_module_symbol.py) partitions the
same commercial rows three ways. A physical pair moves as one object. All
options keep individual returns in five regional banks to isolate the effect
of changing signal ownership. Protocol names are evidence categories only.

- **A · Functional.** Collect PCIe data by family, group SS resources with
  USB, keep multifunction positions in a shared group and merge the CSI banks.
  Maintain a separate clock group and dedicated controls.
- **B · Physical region.** Use connector letters for non-ground positions.
  The positive leg anchors a pair crossing a region boundary. This favors
  lookup from a physical coordinate and deliberately mixes different functions.
- **C · Hybrid.** Retain UPHY blocks, clocks, dedicated sidebands and two CSI
  ranges. Use functional groups for slower buses, controls and power. Keep
  the special exceptions separate from ordinary exclusions.

[Measured results](../../../validation/C02A_architecture.json) use the same
[spacing and width rules](C02A_GRAPHICAL_STANDARD.md) for every alternative.
Widths and heights are independent maxima in mm.

| Option | Contacts / pairs | Units | Most pins | Max W | Max H | Off-group contacts | Extra block locations | Mixed exclusions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 699 / 93 | 28 | 80 | 66.04 | 157.48 | 8 | 3 | 0 |
| B | 699 / 93 | 16 | 49 | 66.04 | 106.68 | 301 | 21 | 9 |
| C | 699 / 93 | 30 | 49 | 66.04 | 88.90 | 0 | 0 | 0 |

Off-group contacts sum each unit's size minus its largest intended subsystem
population. The [proposed target map](unit_registry.csv) supplies this common
classification, so the metric favors C by construction. It estimates review
and cross-sheet pressure. It cannot predict wire crossings, routing or port
counts. Extra locations sum the number of units containing each UPHY block
beyond the first. Mixed exclusions count groups combining reserved and other
categories, excluding the designated special unit with its J62 exception.

## Decision criteria in priority order

Use ordered priorities because no reduction in page count compensates for
losing a physical position or making a forbidden assignment.

| Priority | Criterion | A | B | C |
| --- | --- | --- | --- | --- |
| Mandatory | Contact identity, pair organization, separate review authority | All positions and pairs retained | All retained, P anchors lookup | All retained, P then N within each block |
| Highest | Shared UPHY, exception visibility and independent review | Split block checks across protocol groups | Regional lookup simple but many cross-checks, exclusions mixed | One location per block and dedicated exceptions |
| High | Power, ground and technical readability | Rails together, equal returns, tall data unit | Returns clear, supply audit spans regions | Rails together, equal returns and short functional units |
| High | Sheet fit, debugging and crossing risk | Tallest unit needs A3 headroom | Few units but frequent subsystem transitions | Compact groups with local destinations and central shared resources |
| High | ERC interpretation and maintenance | Mode changes can invalidate protocol labels | Different rules intermixed on one body | Roles remain annotations, future checks can target each group |
| Tie-break | Unit count and navigation | 28 | 16 | 30, indexed by code, suffix and page |

ERC interpretation here describes how a reviewer could locate a future issue.
No electrical rule check was run on a hypothetical component. Even if the
off-group proxy is discarded, C alone keeps each UPHY block intact, has no
mixed exclusions and minimizes maximum body height. See the
[selection](C02A_SELECTED_ARCHITECTURE.md) for the separate ground-bank study.
