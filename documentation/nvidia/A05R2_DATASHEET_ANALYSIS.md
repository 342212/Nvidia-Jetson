# Commercial JAO 64GB · DS-10662-001 v1.81

The 57-page file identifies itself as *NVIDIA Jetson AGX Orin Series Modules
Data Sheet*. Its cover says September 2025. History p. 3 dates v1.8 to
September 29, 2025 and v1.81 to **June 1, 2026**. PDF creation June 2 UTC
is consistent with that entry. Use the history date with the discrepancy
retained until NVIDIA confirms the release. Printed DS page numbers align
with PDF indices starting at 1. The final notice is unnumbered.

## Applicability and performance

- Pages 7–14, Tables 1-1 to 1-3 identify commercial JAO 64GB, with 12
  Cortex-A78AE cores, Ampere, 64 GB LPDDR5 and 64 GB eMMC 5.1.
  Industrial JAOi also has 64 GB but supports ECC and has distinct power
  and thermal limits. Commercial 32GB including MAXN_SUPER is separate.
  Kit configuration and emulation cannot identify a production module.
- No assembly-to-ordering crosswalk, commercial order code or supported
  hardware revision list was identified. P3701-0005 remains unconfirmed.
  Do not substitute the STEP header or carrier REV-A. See the
  [target matrix](../../engineering/architecture/TARGET_MODULE.md).
- Chapters 2 and 4 cover module partitioning, compute, accelerators, media,
  memory and USB. Table 1-3 p. 12 and §4.10 p. 30 support the bandwidth
  check. 3200 MHz × 2 transfers per cycle × 256 bits / 8 gives a theoretical
  204.8 GB/s. The implied 6400 MT/s is a calculation. Reject literal
  6400 Gbps per pin from TB p. 10. This says nothing about sustained bandwidth.
- Chapter 5 distinguishes controller capability from physical mapping.
  Use Tables 5-2/5-3 pp. 33–34 for SPI timing by role and Tables 5-4/5-5
  pp. 42–45 for CSI combinations. The [conflict matrix](../../engineering/reviews/A05R2_CONFLICT_MATRIX.csv)
  reconciles protocol versions, alternate pins and shared resources.
  Check actual software features separately as required on p. 9.

## Electrical boundaries

The [limits register](../../engineering/requirements/A05R2_ELECTRICAL_LIMITS.csv)
preserves source conditions and classes. Blank means unspecified, never zero.
VDD is the applicable pad supply. Match the pad class and mode before applying
CMOS or open-drain thresholds. A maximum rating gives no continuous load guarantee.

| Commercial supply | Recommended at connector, V | Absolute stress, V | Current entry in absolute ratings |
| --- | --- | --- | --- |
| HV | 7 / 12 / 20 | −0.5 to 22.5 | 5.4 A at 20 V |
| MV | 4.75 / 5 / 5.25 | −0.5 to 6 | 6 A at 5 V |
| Optional RTC backup | 1.85 / 3.3 / 5.5 | −0.3 to 5.5 | −0.3 to 50 µA as printed |

DS §§3.1–3.2 p. 17 and Tables 7-1/7-2 pp. 48–49, DG Table 5-1 p. 16
and PIN row 406 scope SV to JAOi. **Commercial L53 is reserved.**
D37 is input-only. DG excludes rechargeable cells and supercapacitors.
Check C016 before using any checklist values. DS p. 9 lists 15, 30 and
50 W modes and up to 60 W. Do not sum stress entries or infer a peak load
profile. Obtain per-rail load, transient, inrush and release-specific mode data.

DS §§3.2–3.3 pp. 17–18 describe ON, SC7 (DRAM self-refresh and selective
wake) and OFF. DG pp. 16–23 and 27–28 refine the sequence.

1. MV stabilizes before HV ramp, with at least 1 ms separation. The 20 ms
   SV condition concerns Industrial. Hold MODULE_POWER_ON low initially.
2. DG Table 5-1 requires both rails valid before releasing open-drain
   VDDIN_PWR_BAD_N to the module pull-up. Review the 50 ms minimum in
   Fig. 5-2 against the drawing's HV-stable edge before power-on. The figure does not establish a 50 ms
   delay measured from the VDDIN_PWR_BAD_N rising edge.
   The 80 ms supervisor example in Tables 5-3/5-4 uses a different origin.
3. CARRIER_POWER_ON permits the related carrier supplies. Fig. 5-2 labels
   the reset interval 17–50 ms. Hold PERIPHERAL_RESET_N low if carrier
   rails are late. Review SC7 independently under §5.6.
4. Distinguish software, button and fault shutdown in Figs. 5-3 to 5-5.
   Prevent back-drive at carrier power deassertion. Check MV below
   100 mV before restart. Discharge main rails below 0.6 V for handling.

## Pin, environment and mechanical scope

Sections 6.1–6.2 pp. 46–47 refer to pad configuration and a 699-contact
interface. The [attachment audit](A05R2_EMBEDDED_FILES.md) locates the
actual pin list in DG. DG §3 pp. 8–13 identifies Molex Mirror Mezz, requires
a mirrored mating view and refers to the Supported Component List.

Commercial TTP surface range is −25 to 80 °C (pp. 8, 11 and 48).
Do not transfer the Industrial range or infer ambient or junction limits.
Table 7-3 p. 49 distinguishes warehouse storage from limited transport.
Table 7-6 pp. 50–52 reports commercial environmental tests including
thermal cycling, vibration, shock, humidity and reliability estimates.
Test excursions and predicted MTBF are separate from operating specifications
and product qualification. Exclude Industrial Table 7-7. See the
[mechanical review](../../mechanical/A05R2_MODULE_MODEL_INSPECTION.md)
for §§7.3–7.3.2 and the different thickness references.
