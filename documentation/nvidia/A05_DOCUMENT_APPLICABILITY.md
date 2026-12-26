# A05 evidence boundaries · A05-R2

| Source | Current use | Limit |
| --- | --- | --- |
| DS 1.81 | Commercial product table, ratings, operating conditions, screening and module drawings | Date mismatch and absent attachment. No order code or FAB mapping. |
| DG 1.81 | Module functions, sequencing, restrictions, routing and assembly guidance | Software support and manufacturer limits require separate authority. |
| PIN 1.5 | All 699 identities with J62 and L53 exceptions | No manufacturer mating qualification. |
| MUX 2.2 | Visible module static fields only | No recalculation, SKU confirmation or approval of kit choices. |
| SCH 1.5, LAYOUT 1.0 and BRING 20230428 | Review prompts and reference examples | Reconcile older voltage rows with DS and DG. |
| STEP 20230131 | Geometry comparison only | Simplified SKU0. Exact commercial fit unconfirmed. |

Use the [conflict dispositions](../../engineering/reviews/A05R2_CONFLICT_MATRIX.csv)
and [pin cross-check](../../engineering/requirements/A05R2_PINMUX_DISCREPANCIES.csv)
in place of earlier uncertainty over H6, L6, L48, L49 and H48.
Commercial L53 is reserved and D37 optional per DG Table 5-1. No new
evidence establishes Thor compatibility or product approval.

## Historical A05 assessment before the uploads


Use the [target matrix](../../engineering/architecture/TARGET_MODULE.md)
with the [catalog](A05_SOURCE_CATALOG.csv). The original A04 identifiers
A and B correspond to TB and AN. All page references below are printed pages.

| Source | Applicable use | Limits |
| --- | --- | --- |
| TB v1.2, July 2022 | Table 1 p. 4 and profiles p. 14 for commercial target context | Technical brief. History ii removes UFS despite residual text. Tables 1 and 2 disagree on PHY revisions. Kit Table 3 is separate. |
| AN v1.2, September 2025 | Orin column and common cells as defined on p. 1. Tables 1–5 for capability comparisons, 6–14 for difference review | Migration toward Thor. No full contact list, tolerances, release drawings or authorization to wire pins. |
| SDK and JP | NVIDIA release indexes, product family identifiers and links | Mutable. A linked release note has not been read unless separately recorded. |
| GPIO and GUIDE v2.1.13 | NVIDIA compatible strings, header abstraction and PWM prerequisites | No sellable SKU crosswalk. BOARD 1–40 is header numbering, never the module pinout. |
| WIKI and UEFI | NVIDIA release combinations and firmware implementation context | PCIe DT parsing and Tegra234 USB code do not establish board wiring. A generic Ethernet PHY driver does not qualify the carrier. Exclude TH500-specific UPHY logic. |
| DT v6.18 | Upstream Linux compatible strings for kit and Industrial comparisons | Secondary source only. Cannot authorize a production part. |
| LOCAL-ENV | Project tool provenance for R08 | No NVIDIA hardware evidence. |
| NEED groups | See [queue](A05_REQUIRED_DOWNLOADS.md) for intended scope | The descriptions and requested sections are retrieval targets. Actual revisions, sections, access rights and supersession are unknown. |

### R02 · disputed contacts

AN Tables 6, 11 and 14 are the only acquired location-specific evidence.
The following labels reproduce discrepancies for investigation. **All five
contacts remain unassigned.** Table 14 lists only 221 changed positions.

| Contact | AN comparison | Required verification |
| --- | --- | --- |
| H6 | Table 11 p. 17 UART4_RX vs Table 14 p. 25 RGMII_RD2 | Resolve UART versus Ethernet, IO voltage, direction and reset function. |
| L6 | Table 11 p. 17 UART4_CTS vs Table 14 p. 27 GPIO02 with MCLK05 SoC label | Resolve peripheral mux and default state. |
| L48 | Table 14 p. 26 UART4_RX, competing with H6 in Table 11 | Check module versus SoC naming and alternate routes. |
| L49 | Table 14 p. 26 UART4_CTS, competing with L6 in Table 11 | Check availability and active level. No inference from the Thor PWM row. |
| H48 | Table 6 p. 10 HDMI_DP0_TX0_N with RSVD vs Table 14 p. 25 SNN | Obtain explicit reserved/unused treatment. A named net does not prove a display output. |

Match SRC-003 and SRC-004 against the same production revision, apply
SRC-002 unused-pin requirements and SRC-009 changes, then verify orientation
and numbering with SRC-006 and SRC-008. Escalate any unresolved discrepancy
to NVIDIA before creating a symbol. No inferred swaps or aliases.

### Power and mechanical limits

AN pp. 2, 6–7 list HV 7–20 V, MV nominal 5 V and SV nominal 3.3 V.
The diagram and two-main-input prose leave the external SV obligation
unresolved. D37 is described as input-only RTC backup for non-rechargeable
cells. Neither a 60 W MAXN figure nor nominal values establish electrical
limits, transient margins or sequencing. TB's 699-pin Molex Mirror Mezz
description alone cannot identify a mating part or land pattern.

AN p. 8 distinguishes thermal corner mounts from spring screw access.
The −25 to 80 °C figure on p. 6 is measured at the thermal plate. Do not
transfer it to ambient or junction limits. Controlled drawings, thermal
loads and qualification limits are outstanding. See the
[risk evidence](../../engineering/risks/A05_RISK_EVIDENCE.csv).
