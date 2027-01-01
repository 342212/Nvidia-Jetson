# D01-B · Independent computational review

**REV-A, commercial AGX Orin 64GB.** Separate automated agent review, resumed for D01-B-R1. Numerical agreement supports a preliminary study. No human approval, hardware test, installed thermal or electrical qualification. Gate 8 FAIL and Gate 9 HOLD remain.

## Source and integration review

* Verified the D01-A ZIP digest against its recovery record, ZIP CRC, 54 internal payload hashes, 22 controlled source hashes and 30 recorded project hashes. Rechecked the sealed CP1–4 manifests and original blind fixtures after interruption. The [applicability matrix](../power/budget/SOURCE_APPLICABILITY.csv) distinguishes the owner's REV-A study inputs from vendor limits. A matching module assembly, change notices, BSP and measured operating envelopes are still missing.
* Before seeing the inventory, enumerated expected functions using the owner brief §3, project subsystem registry and NVIDIA P3737 A05 Concept K s1 and relevant circuit sheets. Compared with 63 unique inventory IDs and consumers across all 41 sheets. The 54 counted sensitivity envelopes, seven stages, one independent RTC entry and one reserve have separate ownership. SUB-11 and SUB-21 share owners. DG-10653-001 v1.81 p15 supports excluding the NVIDIA-specific EEPROM and debug MCU. Residual leakage and RTC drain are unresolved. Zero switched allocation is valid only for excluded demand in that snapshot.
* Checked all 1,953 scenario associations and each stated path against the D01-A transition set. NVIDIA DG v1.81 Tables 7-4…6 p37 allow at most three native SuperSpeed root links. With two separate Type-C links and a Type-A hub uplink, C0 PCIe is unavailable. MGBE removes C7 x8. Four direct PCIe endpoints cannot fit C1/C4/C5. S12 excludes the slot and radio. S13 includes conditional fanout and is hypothetical. No direct DP plus HDMI, dual USB device roles or simultaneous same-port source and sink. Check USB0 and optional SS port 1 for recovery, DG pp38,65,108. Prove actual lane, clock, pinmux, bandwidth and firmware compatibility before release.

## Blind numerical results

[Independent implementation](../../scripts/power/budget/independent.py) consumes the register and activation inputs. It uses 52-digit Decimal arithmetic, individual current vectors, a consolidated conversion with separate bias, and 104 bisections on receiving voltage. The candidate process receives inputs only. Absolute tolerance is 10⁻⁸ SI plus 10⁻⁹ times reference magnitude. Storage uses 10⁻⁹ SI plus 10⁻⁸ relative. Counts, roles and gates require exact agreement. Reported zero difference refers to serialized binary64 values.

| Check | Independent result |
|---|---|
| DC plane and reserve | At 24 V, 8 A, 70 mΩ loop, 187.52 W reaches the bus. Source demand is 192 W and a single 25% reserve gives 240 W. Source adequacy requires every included continuous snapshot to satisfy this at the adapter. |
| Budget sweep | 1,044 adapter and 24 storage rows matched all applicable fields among the ten checked. Collapsed repeated storage predictions only after checking invariance to unavailable source voltage. No adapter credit on loss. |
| Distribution | Three two-conductor resistance cases and four dispersed parallel groups matched. KCL plus equal terminal voltage gives ordinary current I/(n−1+Rordinary/Rspecial). This differs from imposed sharing. At 6 A stress only, ten sites and 1.25× mean, one site reaches 0.75 A. No simultaneous loading guarantee. Keep J62 separate. |
| Storage | Integrated reciprocal current over open voltage with 512 and 1,024 Simpson panels. At 240 W, 20 ms, 24 V open to 16 V loaded, 4.8 J requires 30 mF ideally. At η=0.90, 20 mΩ ESR and 0.5832 available fraction the result is 59.9554 mF. Both five-field comparisons passed. |
| Repetition | S19 high at 25 °C, 40 mF effective, 20 mΩ, 24 V open, 16 V terminal, direct bus demand, 5 A recharge for 20 ms. Independent 64-point Gaussian quadrature and Brent inversion gave 26.0143 ms available, then 14.2313 ms. Maximum difference 3.47×10⁻¹⁸ s. A first pass does not cover a second 20 ms gap. |
| Enclosure | Subtract exported power and cable heat from adapter power. For storage start at the bus and exclude storage losses from this boundary. Across 1,068 rows maximum heat discrepancy was 2.85×10⁻¹⁴ W or less. All TTP-only thresholds matched. |
| Hotspot | Bisected simultaneous plate and die inequalities at each specified inlet rise and workload. All 4,320 thermal limits matched within 1.43×10⁻¹⁴ K/W, including 70 with no positive solution. NVIDIA TDG-10943-001 v1.3 pp5,7–9 distinguishes the 80 °C plate ceiling from the 99 °C recommended die screen. Typical θjp is workload-dependent. No airflow or junction temperature has been measured. |

Identifiers, reference planes, conditions and assumptions follow [REV-A inputs](../power/budget/ENGINEERING_ASSUMPTIONS.csv), [scenario definitions](../power/budget/OPERATING_SCENARIOS.csv) and [transient inputs](../power/budget/TRANSIENT_INPUTS.csv). The controls are synthetic mathematical fixtures. Actual demands remain unknown. The ngspice comparison checks simplified trajectories. The initial hold-up time-step spread exceeded tolerance and required grid refinement under unchanged limits. See [transient evidence](../power/budget/TRANSIENTS.md).

## Discrepancies and adversarial qualification

The original frozen challenge exposed one false rejection. A zero-wire and zero-contact mathematical control retained the 30 mΩ distribution path. The input function rejected the ideal limit. The corrected math path accepts explicit zero. The R1 feed test also requires I=P/V with no second solution when the entire loop is ideal. Both positive physical conductors and length remain mandatory. The exact fold has no incremental margin. The study rejects that operating point and any infeasible one. Static root selection proves no control-loop stability.

| Suite | Correct accept | Correct reject | False accept | False reject | Unsupported | Indeterminate | Errors |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original CP4 | 7 | 11 | 0 | 1 | 0 | 1 | 0 |
| Fresh retest, same fixtures | 8 | 11 | 0 | 0 | 0 | 1 | 0 |
| R1 primary input probes | 10 | 40 | 0 | 0 | 0 | 1 | 0 |
| R1 independent output checks | 4 | 19 | 0 | 0 | 1 | 0 | 0 |
| Additional S12 thermal input probes | 1 | 7 | 0 | 0 | 0 | 0 | 0 |

The 75 R1 cases in [challenge.py](../../scripts/power/budget/challenge.py) cover inventory and role changes, supply assignment, units, stale evidence, forbidden stress inputs, standby, efficiency, physical loop omissions, ideal and near-fold limits, energy, storage, invalid time grids and changed results. Output probes challenge independent physical invariants against deliberate corruptions. They do not count as primary parser rejections. The unsupported case is a request for hardware release from a contact calculation. An unknown load must propagate as indeterminate. A separate S12 check changed copies of the actual CP4 row for omitted export, repeated heat, fan limits, imported cable losses and source identity.

## Reproduction

From the repository root after activating KiCad 10, point E at the private evidence directory and H at the extracted simulation hold.csv. Use separate fresh private destinations. The independent forecasts ignore any candidate answers during generation. Keep originals and failed trials.

```bash
S=scripts/power/budget
D=$(mktemp -d)
python3 "$S/independent.py" freeze "$D"
python3 "$S/independent.py" controls "$D"
python3 "$S/independent.py" sharing "$D"
python3 "$S/independent.py" budget "$D" "$E/budget.csv"
python3 "$S/independent.py" thermal "$D" "$E/ORION-X64-D01B-Thermal-Budget.csv"
python3 "$S/independent.py" hold "$D" "$H"
python3 "$S/challenge.py" freeze "$D/locked"
python3 "$S/challenge.py" run "$D/locked" "$D/run"
```

The retained original controls, forecast, first failure, corrected response and prior implementation are covered by the CP4 manifest. The R1 expectations digest is 150c3cec8bda3168def139f21664f97b882860898d19ec64438e06575c07e7c1. The whole regression suite is separate from the case counts above.

## R2 · Cross-checks for the five review findings

The [R2 review script](../../scripts/power/budget/final_review.py) independently checks the sealed tables and integrates charge without importing the primary power model. The [remaining evidence register](../../validation/D01B_remaining_evidence.csv) links G01–15 to their original closure criteria.

**Adapter plane.** At each voltage and temperature all 29 adapter scenarios retain the full 25% in the middle tier, including hypothetical S13. All 29 low cases also fit. Of the high cases, only S12, S22 and hypothetical S13 exceed 192 W and all three also exceed 240 W. Thus 1,008 of 1,044 adapter sensitivities fit the arithmetic reserve and 36 exceed the ceiling. The 24 stored-energy rows are excluded. No scenario is physically qualified. At 19 / 24 / 28 V the 192 W terminal limit corresponds to 10.105 / 8 / 6.857 A, before any further restrictions on the cable or source. The R2 check sums the signed consumer, bias, conversion, connector, inlet, protection, board and cable terms and compares their sum to measured-plane V × I in every modeled row.

**S19 repeated event.** At 25 °C the 235.855 W protected-bus demand already includes downstream conversion. With effective 40 mF, 20 mΩ ESR, 24 V open initially and a 16 V loaded floor, stored energy falls from 11.520 to 6.752 J in 20 ms. The bus takes 4.717 J and ESR dissipates 0.051 J. The initial 26.014 ms capability would be 27.135 ms with zero ESR. A separate hypothetical 90% stage ahead of the bus reduces it to 23.301 ms. The latter is outside the baseline.

After discharge, 5 A for 20 ms raises the internal voltage from 18.374 to 20.874 V and restores 1.962 J, reaching 8.714 J. Charging ESR costs a further 0.010 J. At this 40 ms repetition period the second event reaches cutoff in 14.231 ms. A single second 20 ms event requires at least 22.460 V internally at its start, or 32.688 ms of recharge after event one. That allows one marginal second event, without sustainable rearm.

For the same constant-power outage and fixed recovery current, the required charge increases as starting voltage declines. The highest feasible starting voltage therefore gives the smallest necessary recharge. The cycle cannot converge to a lower sustainable voltage when that first recharge is insufficient. Returning to 24 V requires C × ΔV / I = 45.0094 ms at 5 A, so the ideal minimum period is 65.0094 ms. Equivalently a 20 ms gap would need at least 11.2524 A at the bank. Neither current is guaranteed. The high running load already exceeds the proposed source. Recharging requires load shedding, a separately validated energy source or a longer interval with available power. No software or SSD shutdown credit follows.

**Thermal grouping.** All 70 nonpositive θpa entries share 50 °C ambient, an unbalanced 0.77 K/W estimate and a junction constraint. The plate limit is positive. These are exhausted temperature budgets under the stated steady assumptions. They do not establish a measured failure or a calculation error.

| Q | Air rise | SoC reference | Maximum plate-to-air K/W | Cases |
|---|---|---|---:|---:|
| 50 W | 10 K | 97 °C example | −0.0300 | 22 |
| 60 W | 5 K | 99 °C recommendation | −0.0367 | 12 |
| 60 W | 5 K | 97 °C example | −0.0700 | 12 |
| 60 W | 10 K | 99 °C recommendation | −0.1200 | 12 |
| 60 W | 10 K | 97 °C example | −0.1533 | 12 |

The 12 recurring high snapshots are S06–10, S12–15, S19, S22 and S25. The 50 W group comprises their middle tiers plus S02–04, S11, S17, S21, S23–24, S27 and S29 high. The private thermal-exceptions.csv preserves mode, state, duration, assumptions, limit and interpretation for each. A short boot or fault interval needs transient impedance and initial temperatures before asserting a physical failure. Even for continuous loads confirm the actual partition, hot spot, plate coupling and local airflow.

**Interface allocation.** S12 removes the slot and radio only from its simultaneous set. S13 reserves demand for a possible switch. Check controller roles, lanes, reference clocks, reset, link rates, throughput, sequencing, power and firmware before considering fanout. No device is selected and the original endpoints stay registered.

**Workbook.** Original LibreOffice import retained an invalid zero at Activation F7. Inspection of the preserved failure and recovered forced-recalculation copy gives 0 versus 0.05 W. The earlier fixed copy contains 10,780 cached formulas. Additional physical input and blank-cell guards require delivery checks in 8B. Spreadsheet caches have no authority over the independent estimates.
