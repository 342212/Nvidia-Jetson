# Evidence needed before implementation

Obtain the current official releases for the exact production ordering code
and module revision. Record document IDs, revisions, sections and applicability
in the [source register](SOURCE_REGISTER.md) when received. These are evidence
requests, not additional sources used for A04.

| Required evidence | Questions to close |
| --- | --- |
| NVIDIA Jetson AGX Orin Series module data sheet and errata | Confirm SKU, memory units, PHY revisions, camera limits, display versions and operating limits (C002–C004, C009, C011). |
| NVIDIA production connector pin list and pinmux spreadsheet | Check every contact, direction, voltage domain, reset state, strap, pull, reserved and unused-pin rule. Resolve UART4, display and incomplete peripheral mappings (C005–C006, C010, C012–C013, C015). |
| NVIDIA Orin Product Design Guide and supported UPHY configuration tables | Confirm controller combinations, endpoint restrictions, UFS status, XFI sharing, reference clocks, sidebands and layout limits (C001, C007, C014). |
| NVIDIA power sequencing and electrical specifications | Resolve SV (C008), supply tolerances, startup order, current peaks, transient duration, inrush, discharge, power handshakes and backup limits. |
| NVIDIA module drawings, thermal guide and Molex mating drawings | Establish ordering numbers, connector orientation, stack height, tolerances, keepouts, mounting datums, clamp loads and cooling conditions. |
| NVIDIA Jetson Linux Developer Guide and release notes for the selected BSP | Verify software-supported lane modes, camera configurations, multimedia codecs, display features, power profiles and pinmux deployment. |

Keep unresolved items open until confirmed by primary evidence or written
vendor clarification. Developer kit headers cannot resolve production pin gaps.

## A05 follow-up

All original evidence requests remain open. Use the
[prioritized queue](A05_REQUIRED_DOWNLOADS.md) and
[coverage table](../../engineering/requirements/SOURCE_COVERAGE.csv)
for the 26 source categories. Do not count a search or software index as
a verified electrical reference.
