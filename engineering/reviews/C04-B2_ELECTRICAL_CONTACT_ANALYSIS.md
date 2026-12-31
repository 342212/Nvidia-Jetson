# C04-B2 · Static contact loading screen

The **MV rail is the sensitive case** at the published stress comparison
points. For 6 A split ten ways the mean is 0.600 A. A 25% peak excess
reaches the 1 oz reference. Losing two sharing paths reaches that same
reference even with equal shares. These are diagnostic comparisons.
No population, route, load profile or thermal capacity is approved.

## Controlled inputs

NVIDIA DS-10662-001 v1.81 Table 7-1 p48 gives stress entries only.
Table 7-2 p49 gives recommended voltages. The positive current entries
below are individual comparisons. Do not sum them, scale HV current to
other voltages, or infer inrush, simultaneous demand or average current
from a module power mode.

| Input | Physical sites | Recommended V min / typical / max | Positive stress comparison |
|---|---:|---|---|
| SYS_VIN_HV | 39 | 7 / 12 / 20 | 5.4 A at 20 V |
| SYS_VIN_MV | 10 | 4.75 / 5 / 5.25 | 6 A at 5 V |
| PMIC_BBATT D37 | 1 | 1.85 / 3.3 / 5.5 | 50 µA (lower entry −0.3 µA as printed) |

These voltages individually fall below PS §4.1. Check actual potential
differences, transients, protection and isolation separately. No change
to [D37 restrictions](../../documentation/nvidia/A05R2_DATASHEET_ANALYSIS.md).
With D37 absent there is no conducting backup path, not a zero-drop source.

Rejoined 699 C03-D records to the C02-V policy and C03-B numbering map
by NVIDIA position. 245 GND sites are identifiers only. No effective
return count assigned. No J62 current or direct tie, preserve its special
fitted series-only 0 Ω obligation. L53 stays open. Preserve A3/L63,
H40/K40, all 38 reserved, 279 isolation dispositions, 55 pinmux quarantines
and the [full C03-D contract](../architecture/connector/C03D_SYMBOL_FOOTPRINT_INTERFACE.md).
Every connection and hardware release remains denied.

Physical outer-row MV windows at L22/23, L26/27, L30/31 and L34/35
have two GND positions on each side. L38/39 has GND and reserved L41
on the right. The corresponding manufacturer row is A. This geometry
does not reproduce the PS item 5 fixture. Some windows share neighbors,
MV is a supply, and actual current directions and conductor conditions
are unknown. No ground usage is assigned by this comparison.

## Path model and checks

Use instantaneous group magnitude I, n effective paths and concentration
k = peak/mean. Equal sharing gives I/n. With n > 1 and 1 ≤ k < n,
one path carries kI/n and each other carries (I − kI/n)/(n − 1).
Use k=1 for a single path. Absent paths carry zero. Currents conserve I.
The model imposes a distribution to investigate unequal feed impedances.
No equal total branch impedance is assumed. For contact contribution R,
drop on path i is IᵢR, loss is Iᵢ²R. Total contact loss for common R is
RI²/n × [1 + (k−1)²/(n−1)] for n > 1. Exclude return, balls outside the
measurement boundary, copper, vias, fuses and regulator tolerances from
this partial result. Different path drops cannot be added in series.

PS §5.1 item 1 uses ≤20 mV and 100 mA for initial LLCR ≤30 mΩ.
20 mV is an excitation limit. Items 7–9 and 11–17 limit change to
10 mΩ from initial. The **40 mΩ sensitivity case** combines both once.
It is no guaranteed hot resistance, nominal value or end-of-life model.
The private CSV sweeps 10, 20, 30 and 40 mΩ with ¼, ½, ¾ and full
stress magnitudes, reduced n and k up to 2. CSV output uses 12 significant
digits from exact rational arithmetic. Each copper comparison is independent.

| 40 mΩ comparison | n | k | Peak A | Peak mV | Peak mW | Sum mW |
|---|---:|---:|---:|---:|---:|---:|
| HV | 39 | 1 | 0.13846 | 5.538 | 0.767 | 29.908 |
| HV | 19 | 1.5 | 0.42632 | 17.053 | 7.270 | 62.242 |
| MV | 10 | 1 | 0.600 | 24 | 14.4 | 144 |
| MV | 10 | 1.5 | 0.900 | 36 | 32.4 | 148 |
| MV | 8 | 1.5 | 1.125 | 45 | 50.625 | 186.429 |
| MV | 5 | 1.5 | 1.800 | 72 | 129.6 | 306 |
| D37 | 1 | 1 | 0.000050 | 0.002 | 0.0000001 | 0.0000001 |

## Copper and temperature

Molex PS §§4.2–4.3 and item 5 give 0.75 A/pin for 1 oz or 1.2 A/pin
for 2 oz Cu, −55 to +105 °C operation, and 30 °C maximum rise in the test.
At 1 oz, six adjacent outer GGSSGG terminals are loaded and the two
middle SS temperatures measured. The 2 oz paragraph does not specify the
same layout or sensing locations. A05 stackup sheet 1 calls out 38 µm
plated outer copper. This cannot qualify a trace coupon or a REV-A stack.
No interpolation, simultaneous capacity, ambient ceiling inferred from
rise, or invented derating. Changing R scales heat linearly at fixed
current. Increasing current raises heat quadratically. Temperature at a
contact depends on its initial temperature and self plus mutual heating.
Thermal impedances, R(T), duty, airflow and reference temperature definition
are missing. Obtain the exact copper, thermal and population limits,
measure actual sharing and loaded LLCR at temperature, then test worst
duty, neighboring returns, transients and degraded contacts.
