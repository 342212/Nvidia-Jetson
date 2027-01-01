# D01-C1 · C1 root port and the disputed UPHY0 assignment

**UNRESOLVED_MAPPING.** Quarantine physical assignment of C1 RX21/TX21 and any decision depending on it, including coexistence with USB P1. Retain the logical x1 controller in architecture comparisons. No net, pinmux setting, device-tree change, symbol correction or lane swap is authorized. Do not count C1 as an available production link.

## Conflicting interpretations

```text
                        MODULE BOUNDARY                     SoC UPHY0
                     ┌───────────────────┐
 PCIe C1 x1          │ RX21  B32− B33+   │──┬── DG 7-1, 7-4 ─── lane 3
 local lane 0        │ TX21  G34− G35+   │  │   PIN / MUX       HS_UPHY0_L3
                     └───────────────────┘  │
                                            └── DG 7-16 ─────── lane 1  ?
                                                                  ╳
                     ┌───────────────────┐                        │
 USB P1 / SS recovery│ RX1   C22− C23+   │───── DG 7-1, 7-4 ─── lane 1
                     │ TX1   G22− G23+   │      §18.1           HS_UPHY0_L1
                     └───────────────────┘
 Alternative source interpretations only. The cross marks a collision.
```

The [conflict matrix](../../validation/D01C1_interface_conflicts.csv) records the disputed field, distinct connector positions, source locators, direction and disposition. Printed pages are used. The DG PDF ordinal is printed page + 14 for these chapters.

* NVIDIA DS-10662-001 v1.81 §5.14 p40 gives aggregate capability and sends the reader to the design guide. It cannot resolve the index. DG-10653-001 v1.81 p34 Table 7-1 explicitly names SoC lanes. Table 7-4 p37 binds the same RX21/TX21 identifiers to C1 and L3 in both options. Table 7-16 p48 explicitly says **SoC UPHY0 Lane 1** twice under the C1 root-port heading. This is a conflict in the same physical namespace. The likely labeling error has no verified correction.
* The embedded PIN workbook v1.5 rows 306–307 and 354–355 links the four module contact IDs to HS_UPHY0_L3. In MUX v2.2 rows 395–398, column D names L3 while G names PEX1_RX0 or TX0 with polarity. The 1 in PEX1 identifies a controller, the 0 indexes its single logical lane and 21 names a module pair. None renumbers a physical lane. Physical pair 1 is a **different set of contacts**. MUX rows 387–390 and DG §18.1 p108 corroborate USB P1 and recovery use.
* DG §7.2 p45 allows lane reversal and polarity inversion. Reversal changes order within a link. A one-lane link has only one order. Polarity exchange changes sign within a pair. Neither operation connects two different pad sets. The documented mux options do not offer C1 on the USB P1 pair. A controller number, connector label, reference net suffix, BPMP setting and device-tree PHY index are distinct identifiers.
* DG pp45–48 Tables 7-14 to 7-16 associate C1 with PEX_CLK6 and PEX_C7 controls. D9/B9 names carrying PEX_C1 instead refer to controller 0. Pin descriptions give B36 a general bidirectional role while the RP table specifies reset output. Retain the B36/B37 mode review. Never assign direction, pulls or initial state by suffix.

## Independent reference checks

Rechecked NVIDIA P3737-A05 Concept K sheets 5 and 15 against both layout exports. J3 RX21 P/N reaches J505 41/43 directly. J3 TX21 P/N passes through C588/C589 to 35/37. Clock P/N reaches 47/49, CLKREQ reaches 53, reset reaches 52. The 26 tested component-pin records match by refdes and pin across Allegro S records and ODB++ component-side TOP indices resolved through the EDA net table. Two exports of one reference layout establish connectivity, not production population, SoC programming or an independent vendor correction.

[Controlled trace](../../scripts/verification/d01c1/trace_c1.py) checks the actual DS, DG, embedded workbook, cached XLSM cells without macros, concept PDF, raw archives, A06-V independent join and C02-V policy. Run from the controlled workspace with a new private output path. The 14 checked module positions include the neighbouring pairs and six clock/control contacts. All 699 hardware releases remain denied, 279 isolation records, 55 template quarantines and 38 commercial reserved contacts remain unchanged. This new review hold does not add four entries to the historical pinmux count.

The [Jetson Linux AGX Orin adaptation chapter](https://docs.nvidia.com/jetson/archives/r36.4.4/DeveloperGuide/HR/JetsonModuleAdaptationAndBringUp/JetsonAgxOrinSeries.html) was unavailable (HTTP 403 including the permission retry). No matched BSP, official software mapping or applied configuration was recovered. No numeric ODMDATA or PHY selection is inferred.

## Closure evidence

Obtain an NVIDIA correction explicitly reconciling Tables 7-1, 7-4 and 7-16 for the exact commercial module order code, FAB and revision. Match the effective design guide, schematic checklist, pinmux and Jetson Linux release. Check selected UPHY option and BPMP lane ownership against boot configuration and live PCIe and XUSB device trees. After separate hardware authorization verify clock, reset, enumeration, negotiated width and rate, concurrent USB P1 operation and USB0 recovery including the SuperSpeed option. Require an independent review before lifting the hold.
