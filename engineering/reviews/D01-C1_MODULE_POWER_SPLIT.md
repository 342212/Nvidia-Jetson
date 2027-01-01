# D01-C1 · Commercial module power allocation

**INSUFFICIENT_EVIDENCE for a numerical operating split.** The 80/20 value originates in the ORION REV-A [D01-B profile envelope](../power/budget/PROFILE_REVIEW.md), a deliberately synthetic 4:1 partition. Neither contact counts nor module mode labels establish that ratio.

## Source limits and implementation

* NVIDIA Jetson AGX Orin Series Modules Data Sheet DS-10662-001 v1.81 §3.1 p17 and Table 7-2 p49 require HV and MV for this commercial variant. Check 7–20 V and 4.75–5.25 V at the module relative to local return. Preserve all 39 HV and ten MV contacts. SYS_VIN_SV is industrial-only. Verify simultaneous rail waveforms at the module through mode changes and startup.
* DS Table 7-1 p48 lists **stress** currents at specific voltages. EL005 (5.4 A at 20 V) and EL006 (6 A at 5 V) are excluded from operating bounds. Even remaining below both would give no continuous, pulse or simultaneous guarantee. DS Table 1-2 pp8–9 and TB_10749-001 v1.2 p14 describe performance modes. Their values cannot define a rail-current ratio.
* NVIDIA Design Guide DG-10653-001 v1.81 Table 5-1 p16 and §19 p112 plus the p iii revision note govern D37 input-only backup and J62. Keep one PMIC_BBATT contact isolated from the split, 245 GND contacts, J62 separately grounded via the specified 0 Ω path without return credit and L53 reserved. Check ground sharing and leakage separately. No routing decision follows.
* Molex 2028280001 PS 000 A2 §§4.2–4.3 and §5 items 1 and 5 describe fixture conditions. The 0.75 A comparison is a single-site sensitivity. It cannot qualify the installed group. Measure hot site currents and drops, including unequal planes and return distribution.

## Conditional interval

For simultaneous positive main-input demand P at module lands, excluding backup and all carrier loads, let h = αP/Vh and m = (1−α)P/Vm. This constant-power screen is confined to energized rails, 0 < α < 1 and Vh > Vm. It is inapplicable to sequential ramp, OFF and reverse energy. At fixed terminal voltages let H, M and G be independently qualified simultaneous current ceilings for HV, MV and shared return. Then intersect (0,1) with

    max(0, 1 − Vm M/P, (1/Vm − G/P)/(1/Vm − 1/Vh)) ≤ α ≤ min(1, Vh H/P).

Only a nonempty intersection is a candidate. If ceilings were independent of voltage, the lower voltage corners would give the highest branch currents. Also check minimum and maximum pad voltage with distribution, ripple and regulation errors. With only the verified voltage windows, **no narrower operating interval is established**. The retained rational model returns unknown for absent ceilings. A hypothetical 4 A HV and 3 A MV with 10 A common at 60 W, 12/5 V would give [0.75, 0.80]. These test inputs specify no hardware.

## Retained sensitivity results

The original [split sweep](../../scripts/verification/d01c1/split.py) evaluated 7,776 combinations. The table reads back the retained 60 W, 12/5 V, 30 mΩ per site, 1.25× peak sharing, 20 effective returns case. Values refer to two module stages only, including 0.15 W bias each.

| α | HV A | MV A | Highest MV site A | Return peak A | Contacts W | Input W at 85/85% | Input W at 90/80% |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.50 | 2.50 | 6.00 | 0.750 | 0.531 | 0.2223 | 71.150 | 71.406 |
| 0.60 | 3.00 | 4.80 | 0.600 | 0.488 | 0.1681 | 71.086 | 70.504 |
| 0.80 | 4.00 | 2.40 | 0.300 | 0.400 | 0.0914 | 70.996 | 68.740 |
| 0.90 | 4.50 | 1.20 | 0.150 | 0.356 | 0.0689 | 70.969 | 67.879 |

For n sites use one kI/n and divide the remainder evenly. Sum I²R by site. Apply common loss to h+m once and apportion by current. At 0.80 the MV path peak drop comparison is 21 mV including the common path. Changing α from 0.80 to 0.60 doubles MV current. A similar total input can conceal a large change in converter and contact stress. Unequal conversion efficiencies also change upstream demand. The reference fixture alone gives a lower comparison boundary of 0.50 at the tabulated voltages. This is **not** an operating interval.

Keep both regulators, current limits and adapter sizing open pending G01–04, G09–10 and G15. Obtain applicable assembly, BSP, load traces and per-stage efficiency curves including standby. No C1 review can authorize components from the split.
