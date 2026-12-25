# A05 · prioritized acquisition queue

All 26 requirements remain open. Links below are official entry points supplied by the owner or cited by NVIDIA. The cloud proxy denied them before HTTP. No live vendor landing page or file behind these links was verified. The [NVIDIA wiki](https://github.com/NVIDIA/edk2-nvidia/wiki/Combos) was reachable and points to the Jetson Linux archive. The data sheet search link is embedded in TB PDF page 4.

Use the commercial Jetson AGX Orin 64GB production variant unless marked **kit**. Confirm the ordering code, assembly and applicable revisions first. Search the indicated host for the linked title or topic. The descriptions are requests, not claims of separate publications. Reuse a single controlled file where it covers multiple items.

Save authorized originals outside Git under `/workspace/a05/incoming/<group>/` using the group in the table. Keep original names, revision and license. Upload files here only if permitted. For restricted material provide the official document ID, revision, permitted section references and access route. Do not share credentials.

P0 gaps prevent full A05 acceptance. P1 and P2 gaps constrain later engineering. The final column names the work that depends on each item. Source acquisition does not authorize that work.

## P0 · mandatory

| ID | Official search destination and scope | Group / expected format | Risks | Dependent work and reason |
| --- | --- | --- | --- | --- |
| SRC-001 | [Jetson AGX Orin Series Data Sheet — Module data sheet](https://developer.nvidia.com/embedded/downloads#?search=Jetson%20AGX%20Orin%20Module%20Data%20Sheet) | DS / PDF | R01 R02 R03 R07 | Match production P/N, assembly, revisions, DRAM units and limits |
| SRC-002 | [Jetson AGX Orin Series Product Design Guide — Product design guide](https://developer.nvidia.com/embedded/downloads) | PDG / PDF | R01 R02 R04 | Confirm applicable controlled release and all electrical rules |
| SRC-003 | [Production connector contact list or data sheet appendix](https://developer.nvidia.com/embedded/downloads) | PIN / XLSX/PDF | R02 R06 | Require every contact, voltage domain and NC rule including disputed pins |
| SRC-004 | [Jetson AGX Orin pinmux configuration spreadsheet](https://developer.nvidia.com/embedded/downloads) | MUX / XLSX/XLSM | R02 R06 | Confirm workbook version, defaults, pad voltages and BSP match |
| SRC-005 | [Jetson AGX Orin Series Product Design Guide — Power and sequencing](https://developer.nvidia.com/embedded/downloads) | PDG / PDF | R01 | Require mandatory rails, tolerances, peaks, absolute limits and timing |
| SRC-006 | [Jetson AGX Orin module mechanical drawing](https://developer.nvidia.com/embedded/downloads) | MECH / PDF/CAD | R03 | Check stack height, tolerances, load and keepouts |
| SRC-007 | [Jetson AGX Orin thermal design guide](https://developer.nvidia.com/embedded/downloads) | THERM / PDF | R03 | Confirm temperature definitions, interface and pressure limits |
| SRC-008 | [Molex mating pair drawings and application specification](https://www.molex.com/) | CON / PDF/CAD | R02 R03 | Identify exact mating pair from NVIDIA before using manufacturer data |
| SRC-009 | [Hardware errata and product change notices](https://developer.nvidia.com/embedded/jetson-agx-orin) | CHANGE / PDF/HTML | R01 R02 R03 R10 | Reconcile notices against ordering code, lot and FAB |

## P1 · implementation

| ID | Official search destination and scope | Group / expected format | Risks | Dependent work and reason |
| --- | --- | --- | --- | --- |
| SRC-010 | [Jetson AGX Orin developer kit carrier reference design files — Carrier schematic](https://developer.nvidia.com/embedded/downloads) **kit** | REF / ZIP | R01 R02 R06 | Obtain native or PDF reference for exact carrier revision |
| SRC-011 | [Jetson AGX Orin developer kit carrier reference design files — Reference design package](https://developer.nvidia.com/embedded/downloads) **kit** | REF / ZIP | R02 R04 | Match design package and module variant |
| SRC-012 | [Jetson AGX Orin developer kit carrier reference design files — Carrier BOM](https://developer.nvidia.com/embedded/downloads) **kit** | REF / ZIP | R02 R03 | Check matching BOM and connector references |
| SRC-013 | [Jetson AGX Orin developer kit carrier reference design files — Reference layout and stackup](https://developer.nvidia.com/embedded/downloads) **kit** | REF / ZIP | R03 R04 | Confirm whether stackup is released and applicable |
| SRC-014 | [Carrier hardware review checklist or design guide appendix](https://developer.nvidia.com/embedded/downloads) | CHECK / PDF/XLSX | R01 R02 R03 | Locate official review criteria including PDG appendices |
| SRC-015 | [Jetson AGX Orin Series Product Design Guide — UPHY](https://developer.nvidia.com/embedded/downloads) | PDG / PDF | R04 | Reconcile lane alternatives and controller restrictions |
| SRC-016 | [Jetson Linux Developer Guide — Adaptation and bring-up](https://docs.nvidia.com/jetson/) | BSP / HTML | R04 R06 | Verify supported modules, selected release and board configuration |
| SRC-017 | [Jetson Linux Developer Guide — PCIe](https://docs.nvidia.com/jetson/) | BSP / HTML | R04 | Verify root and endpoint modes, sidebands and DT nodes |
| SRC-018 | [Jetson Linux Developer Guide — USB and Type-C](https://docs.nvidia.com/jetson/) | BSP / HTML | R04 | Confirm lane mapping, companion ports and role control |
| SRC-019 | [Jetson Linux Developer Guide — Ethernet](https://docs.nvidia.com/jetson/) | BSP / HTML | R04 | Verify RGMII and MGBE modes, clocks and MDIO |
| SRC-020 | [Jetson Linux Developer Guide — MIPI CSI](https://docs.nvidia.com/jetson/) | BSP / HTML | R05 | Verify lane and VC limits with DS and PDG |
| SRC-021 | [Jetson Linux Developer Guide — Display](https://docs.nvidia.com/jetson/) | BSP / HTML | R05 | Check PHY versions, MST and supported modes |

## P2 · engineering support

| ID | Official search destination and scope | Group / expected format | Risks | Dependent work and reason |
| --- | --- | --- | --- | --- |
| SRC-022 | [Jetson AGX Orin module mechanical model](https://developer.nvidia.com/embedded/downloads) | MCAD / STEP/ZIP | R03 | Match physical revision and controlled drawing |
| SRC-023 | [Jetson AGX Orin developer kit carrier mechanical model](https://developer.nvidia.com/embedded/downloads) **kit** | CCAD / STEP/ZIP | R03 | Confirm reference carrier revision and datum system |
| SRC-024 | [Jetson Linux Developer Guide — Power management](https://docs.nvidia.com/jetson/) | BSP / HTML | R01 R07 | Match nvpmodel profiles to SKU and software version |
| SRC-025 | [Orin signal integrity models and associated routing guidance](https://developer.nvidia.com/embedded/downloads) | SI / Model/ZIP | R04 R05 | Verify released models, stackup and routing constraints |
| SRC-026 | [Jetson AGX Orin Series Data Sheet — Reliability and environment](https://developer.nvidia.com/embedded/downloads#?search=Jetson%20AGX%20Orin%20Module%20Data%20Sheet) | DS / PDF | R03 R07 | Confirm commercial limits and qualification evidence separately from Industrial |

For SRC-005 also check SRC-001. For SRC-015 and SRC-017 through SRC-021 reconcile the hardware guide with the release-specific Linux guide. The [R36.4.3 release notes](https://docs.nvidia.com/jetson/archives/r36.4.3/ReleaseNotes/Jetson_Linux_Release_Notes_r36.4.3.pdf) are a JP index lead, not a selected BSP. Obtain the [NVIDIA archive](https://developer.nvidia.com/embedded/jetson-linux-archive) support matrix and check the exact module and flash configuration. For SRC-009 obtain both historical and current notices. No absence of errata is implied.
