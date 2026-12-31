# D01-A · Preliminary system power review

**REVIEW_REQUIRED · commercial AGX Orin 64GB · REV-A**
The authorized Phase D study establishes a functional architecture. No component, production supply rating, operating profile, timing implementation or net is approved. Gate 8 FAIL and mechanical Gate 9 HOLD remain in effect.

## Engineering disposition

The [A–L decisions](../../validation/D01A_acceptance_matrix.csv) separate architecture coverage from hardware readiness. [Evidence and owner decisions](../power/POWER_ENGINEERING_GAPS.csv) give each open item a closure condition. Start with the [reference reconstruction](../power/REFERENCE_POWER.md) and [module and connector contract](../power/POWER_ARCHITECTURE.md).

| Requirement and source | Study implementation | Required verification |
|---|---|---|
| NVIDIA Jetson AGX Orin Series Modules Data Sheet DS-10662-001 v1.81 §3.1 and Tables 7-1/2 | [Supply projection](../power/MODULE_POWER_REQUIREMENTS.csv) separates operating limits from stress, preserves unknown currents and excludes SV. | Check all operating corners and local returns at the module. Characterize simultaneous rail steps, cold start and recovery. |
| NVIDIA Jetson AGX Orin Series Modules Design Guide DG-10653-001 v1.81 Table 5-1, Figs 5-2…5-5 and §5.2 | [Sequence model](../power/SEQUENCING.md) keeps control alive ahead of switched loads. Observe L55 release and actual L62. Preserve reverse flow at the module. | Resolve EL047–049 against NVIDIA. Capture both rails and control signals during all starts, shutdown types and forced losses. Test the energy sink and isolate external drive. |
| NVIDIA P3737 A05 Concept K sheets 28–36 and design BOM K | Study upstream standby and source arbitration. The reference falling warning occurs below the HV floor in the resistor-only screen. Selected discharge options are absent. | Review full detector dynamics, loss of control bias, bleed pulse ratings and stored energy. Confirm the actual population and firmware before any reuse. |
| Molex Mirror Mezz 2028280001 PS 000 A2 §§4.2–4.3 and §5 items 1 and 5 | Preserve the [C04-B2 restrictions](C04-B2_ELECTRICAL_CONTACT_ANALYSIS.md). Stress-only MV comparison reaches 0.75 A with ten active contacts at 1.25 times mean. | Verify installed mate, site resistance spread, supply and return sharing, copper geometry, thermal rise and voltage under simultaneous dynamic load. |

The [domain register](../power/POWER_DOMAIN_REGISTER.csv) maps all 41 sheets. Monitoring and autonomous control must be available before the MV ramp. Both main rails are mandatory. The MODULE node represents permission, with no incremental power. All 699 contact releases remain denied. The [input comparison](../power/INPUT_ARCHITECTURE_COMPARISON.md) recommends a single regulated adapter study only if the owner accepts its source and outage constraints. A wide input, a negotiated USB-C sink or redundant feeds change the protection and standby design.

## Evidence boundary

All eight A05 reference files, DS/DG v1.81, four embedded workbooks, retained Molex documents and A06-V/C02 inputs used here were available. Private source-hashes.json identifies exact filenames and digests. No restricted originals are included in the delivery. A lookup of the archived [Jetson Linux r36.4.4 guide](https://docs.nvidia.com/jetson/archives/r36.4.4/DeveloperGuide/SD/PlatformPowerAndPerformance/JetsonOrinNanoSeriesJetsonOrinNxSeriesAndJetsonAgxOrinSeries.html) returned HTTP 403. Obtain release-matched power management, nvpmodel profiles and release notes for the selected BSP.

The [notice register](../requirements/PRODUCT_CHANGE_NOTICES.csv) identifies PCN210341, PCN210100, PCN211461, PCN211462 and PCN214041 from index mentions. Full notices, amendments and current hardware errata are missing. The catalog establishes no exact vendor filenames or applicability to an installed unit. Confirm against ordering code, assembly, FAB and lot. Confirm current reference revision and firmware if following the guide's PD or button solution. See [SRC-009 and SRC-024](../../documentation/nvidia/A05_REQUIRED_DOWNLOADS.md).

The [validation record](../../validation/D01A_validation.json) covers hashes, nominal and stress values, exported connectivity, graph checks, synthetic calculations, negative controls and offline navigation. Rendered review covered all ten final plates. The power and control paths on the plates are abstractions. The CSVs preserve case-specific limits. Independent extraction replay reproduced 12 files, including the two input worksheets copied unchanged. Export agreement is evidence of design consistency. No hardware, ERC/DRC of new content or SPICE simulation was performed.

**Stop after D01-A.** Obtain G11–G14 and separate authorization before D01-B. Vendor limits and lab evidence remain necessary independently. No PCB, schematic, library, mechanical, procurement or manufacturing action follows from this review.
