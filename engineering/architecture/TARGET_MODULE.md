# ORION-X64 · REV-A target identification

## A05-R3 · current identification

| Field | Disposition |
| --- | --- |
| DESIGN TARGET | NVIDIA Jetson AGX Orin 64GB commercial production module, 64 GB LPDDR5 and 64 GB eMMC 5.1 per DS p. 9. REV-A identifies the carrier. |
| DOCUMENTED ASSEMBLY | P3701 family software evidence. NVIDIA GPIO line 134 confirms the P3701-0005 compatible string. Its association with this commercial product remains an owner lead. Exact production assembly unverified. |
| PROCUREMENT TARGET | No qualified ordering code. 900-13701-0050-000 and 900-13701-0050-0A0 are candidates for document review only. No purchasing authorization. |
| PHYSICAL MODULE REVISION | Unknown. No physical unit record, FAB, lot, hardware revision or supported revision range confirmed. |
| ENGINEERING APPLICABILITY | Use [subsystem evidence boundaries](MODULE_APPLICABILITY.md) for preliminary work. Hold release decisions that depend on the assembly, PCNs or BSP. |

The [identity matrix](MODULE_IDENTITY_MATRIX.csv) keeps product specifications
and compatible strings on separate rows. Preserve leading zeros in the
four-digit board SKU. Board ID and SKU in these rows are parsed from
software names. They are not EEPROM readings. P3737-0000 identifies the
development carrier in these pairs. The shared carrier cannot establish
identical module features. See [ordering review](COMMERCIAL_SKU_ANALYSIS.md)
and [PCN screening](../requirements/PRODUCT_CHANGE_NOTICES.csv).

## Supporting identification evidence

| Identity field | Evidence and disposition |
| --- | --- |
| Product | TB Table 1 p. 4 identifies the 64GB column. AN p. 1 defines its Orin comparison as 64GB. The distinguishing combination includes 12 Cortex-A78AE cores, 2048 CUDA cores, 64 GB LPDDR5 and 64 GB eMMC. |
| Module assembly | P3701 family. **P3701-0005 is a candidate to check**, not a confirmed commercial cross-reference. NVIDIA [GPIO](https://github.com/NVIDIA/jetson-gpio/blob/v2.1.13/lib/python/Jetson/GPIO/gpio_pin_data.py) lines 130–136 list it alongside other P3701 variants with P3737-0000. Lines 423–432 group both RAM sizes and report unknown revision. |
| Commercial ordering P/N | Unverified. The supplied documents and software identifiers lack an ordering table linking the commercial 64GB product to a sellable code. Do not convert a DT string to an ordering number. |
| Compatible revisions, PCNs and errata | Unknown. Obtain the applicable NVIDIA ordering table, production assembly list, hardware errata and effective PCN cut-ins. No evidence of absence. Reconcile the actual module label and EEPROM against those records when available. |
| Compatibility | NVIDIA AN p. 1 explicitly excludes T5000 pin compatibility. Matching envelope, connector family, capacity or BSP compatibility does not establish electrical interchangeability. |

## Applicability matrix

IDs refer to the [catalog](../../documentation/nvidia/A05_SOURCE_CATALOG.csv).
DT is a secondary upstream cross-check. Only NVIDIA evidence can qualify the target.

| Variant | Applicable evidence | Exclusion or open question |
| --- | --- | --- |
| Commercial AGX Orin 64GB | TB 64GB and common cells, AN Orin and shared cells, WIKI/JP family support, GPIO as a lookup aid | DS Tables 1-1 and 1-2 confirm the product. See remaining gates below. |
| Developer kit | TB pp. 17–18 describes a kit including carrier, cooling and supply. DT lists P3737-0000 with P3701-0000. GUIDE covers header pins. | TB Table 3 describes a 32 GB kit configuration. Do not generalize to every kit, adopt its BOM or treat emulation as production qualification. |
| Industrial | GPIO recognizes P3701-0008. DT explicitly names this combination Industrial on the development carrier. | Separate variant. Commercial thermal, reliability and power applicability cannot be inferred from it. Use DS Table 1-1 and explicit JAOi exceptions only. |
| 32GB production | TB Table 1 separate column, including 8 cores and 15–40 W in TB. DS p. 9 separately lists 32GB MAXN_SUPER | Excluded. Do not mix compute or power figures. |
| T5000 / Thor | AN comparison column only | Exclude its pin names, power budget, VC count and lane maps. |

## A05-R2 · identity and remaining gates

DS-10662-001 v1.81 Table 1-1 p. 9 confirms **Jetson AGX Orin 64GB
(JAO 64GB)** with LPDDR5 and 64GB eMMC 5.1. DG-10653-001 v1.81 p. 1
defines family scope. Under DG p. 16 the commercial variant reserves L53.
JAOi uses SV. Capacity alone does not distinguish the two. The workbook
has a family tab. The simplified STEP identifies 245-13701-0000-000_ASM
and references P3701. Neither establishes the commercial assembly suffix.
No commercial ordering code, supported FAB range or P3701-0005 crosswalk
was found. Obtain NVIDIA's ordering table, applicable notices and physical
module identification before freezing any revision-dependent requirement.

## Software applicability

The [NVIDIA firmware wiki](https://github.com/NVIDIA/edk2-nvidia/wiki/Combos)
explicitly lists Jetson Linux 35.x and 36.x for Orin and 38.x for Thor.
Its 36.4.4 combination and the acquired r36.4.4 UEFI source are firmware
references only. NVIDIA's [JP index](https://developer.download.nvidia.com/sdkmanager/sdkm-config/Jetson/Linux/sdkml2_jetson_linux.json)
lists JETSON_AGX_ORIN_TARGETS for JetPack 5.1.7–5.1.8, 6.1,
6.2 through 6.2.3, and 7.2 through 7.2.2 in the acquired snapshot.
The 6.2 entry links R36.4.3 notes. The 7.2 family links R39.2, R39.2.1
and R39.2.2 notes. The wiki's Supported section does not explicitly confirm
39.x for Orin. Treat the index as discovery evidence and verify each release's
supported hardware table, flash configuration, errata and production SKU
before claiming board support. This is not an exhaustive lifecycle list.

See [document applicability](../../documentation/nvidia/A05_DOCUMENT_APPLICABILITY.md)
and the [acquisition queue](../../documentation/nvidia/A05_REQUIRED_DOWNLOADS.md).
