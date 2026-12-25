# Migration note review · DA-11926-001 v1.2

The shared connector and envelope do not establish pin compatibility
(B p. 1). The table below records how each comparison affects interpretation
of the Orin evidence. All page numbers are printed numbers.

| Table | Pages | Orin evidence and limits |
| --- | --- | --- |
| 1 · Features | 4–6 | Separates sparse and dense peaks, onboard storage and interface counts. The Orin virtual-channel cell is blank. The TTP note defines the temperature measurement point. |
| 2 · Module power | 7 | MAXN up to 60 W. The throttling footnote concerns the other module. |
| 3 · Supplies | 7 | Common HV, MV, SV and D37 rows. The two-main-supply description and Figure 1 do not explain SV. See C008. |
| 4 · Mechanical | 8 | Common size, plate and thermal mounting holes. Figure 4 separately identifies Orin spring screw access. No carrier hole pattern follows from this. |
| 5 · UPHY | 9–10 | UPHY0 lane 0 changes from USB P0 to PCIe C0. UPHY1 retains C5. UPHY2 changes from MGBE on lane 4 to C7 x8. Controller totals need reconciliation (C007). |
| 6 · Display | 10–12 | A single multimode interface. D52/D51 module DP2 labels map to SoC display group 0. H48 has inconsistent reserved labels (C010). UPHY rows do not add displays. |
| 7 · Audio | 13–14 | Four I2S interfaces. C59 shows I2S3 versus DAP4 naming. H16/H17 remain UPHY labels. Avoid mapping by numeric suffix. |
| 8 · DMIC | 14 | Two stated. C61/B62 have DMIC3 labels. H53/J54 Orin cells are empty. Leave the other pair unresolved. |
| 9 · I2C | 15 | Count includes AUX (p. 14). J52/J53 illustrate reuse. E19/E18 carry PCIe clock labels. This table cannot establish all eight pairs. |
| 10 · SPI | 16 | SPI1 and SPI3 show two chip selects each, SPI2 one. The SPI5 comparison rows show miscellaneous GPIO on Orin. |
| 11 · UART | 17 | UART3 is debug. UART1/4 include strap labels and UART2 includes DDRCODE names. UART4 RX/CTS conflict with Table 14. |
| 12 · PWM | 18 | Up to four pins including a fan PWM row. GPIO35 has only GP115 in the Orin SoC column. No PWM number inferred. |
| 13 · CAN | 18–19 | Two controllers. D59/F58 and H61/B61 show CAN0 and CAN1 pairs. FSI comparison rows do not establish extra buses. |
| 14 · Connector differences | 20–27 | 221 distinct module pin labels counted in the difference list. Only changed entries are in scope. No common, omitted or blank pin is classified here. |

## Table 14 cross-check

The eight pages contain 23, 33, 33, 32, 32, 33, 32 and 3 entries respectively.
Examples include A14/A15 UPHY receive (p. 20), B3 supply naming (p. 21),
D52/D51 display (p. 22), E19/E18 clocks (p. 23), H16/H17 transmit
(p. 24), H6 RGMII_RD2 (p. 25), L48/L49 UART4 (p. 26) and L6 GPIO02
(p. 27). Table 11 instead labels H6 and L6 UART4_RX and UART4_CTS.
Neither mapping is approved. Do not generate a symbol from these comparisons.

## Thor only · excluded from target data

T5000's Blackwell GPU, external NVMe storage, Gen5 PCIe, four 25 Gb/s
XFI interfaces and 32-camera VC claim belong to B Table 1 pp. 4–5.
Its 130 W MAXN and throttling note are in Table 2. Its missing spring
screw access is illustrated on p. 8. The DP AUX pull-up note on p. 14
addresses T5000. None of these defines an Orin electrical requirement.
