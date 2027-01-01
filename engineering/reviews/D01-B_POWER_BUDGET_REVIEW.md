# D01-B · REV-A commercial 64GB power budget

**REVIEW_REQUIRED.** The high simultaneous envelope exceeds the proposed source. A 20 ms bridge fails on the second closely spaced interruption. The hot unbalanced load can exhaust the entire cooling allowance. These are failures of defined sensitivity cases. No production performance, hardware test or human approval is established. Gate 8 FAIL. Gate 9 HOLD.

[Acceptance A–R](../../validation/D01B_acceptance_matrix.csv) · [Owner targets](../power/budget/OWNER_REQUIREMENTS.md) · [Evidence and applicability](../power/budget/SOURCE_APPLICABILITY.csv) · [Independent review](D01-B_INDEPENDENT_VERIFICATION.md) · [Open evidence](../../validation/D01B_remaining_evidence.csv) · [Private package recovery](../../project-management/D01B_RECOVERY.md)

## Source boundary and concurrency

**1. Can a 240 W adapter support the project?** Only under a restricted demand contract. For continuous use require Psource ≤ 240 / 1.25 = **192 W** at the DC output terminals. Charge reserve exactly once. Psource = Pbus + I²R, where R includes both cable legs, inlet, protection and shared distribution. Pbus already includes contact loss, stage losses and incremental bias. On the static upper-voltage branch, I = 2Pbus / (Vs + √(Vs² − 4RPbus)). Require positive discriminant and verify minimum receiving voltage, transient operation and source stability separately. At 19 V and 73.93 mΩ, 192 W leaves 184.451 W on the bus. At 240 W only 228.204 W arrives. A 240 W bus would require 253.121 W input.

**2. Which combinations preserve reserve?** All 29 adapter cases at low and middle tiers, and all except S12, S13 and S22 at high, across 19/24/28 V and 0/25/40/50 °C. Of 1,044 adapter rows, 1,008 fit. S22 is intended at 50 °C. Other temperatures are comparisons. Exclude all 24 S19/S20 storage rows. This applies a common arithmetic screen even to short events. No duty-cycle or hardware permission follows. S12 at 24 V and 25 °C needs 137.915 W in the middle case, leaving 54.085 W of additional calculated input. Recompute downstream headroom after losses before allocating it.

**3. Which exceed the ceiling?** The 36 high rows for S12, S22 and S13 exceed 240 W. Only the 12 S13 high rows also exceed 300 W. The table shows 19 V at 50 °C. The final column applies only if sustained.

| Case | Terminal W | Current A | With 25% W |
|---|---:|---:|---:|
| S12 middle, concurrent | 139.595 | 7.347 | 174.493 |
| S22 middle, hot | 146.676 | 7.720 | 183.345 |
| S13 middle, hypothetical | 180.378 | 9.494 | 225.473 |
| S12 or S22 high | 248.501 | 13.079 | 310.626 |
| S13 high, hypothetical | 341.503 | 17.974 | 426.879 |

S12 high includes 60 W module, 48 W USB export, 25 W camera group, 24 W NVMe pair, 13.2 W network and 12 W fans. Its terminal path loses 7.515 W cable, 1.711 W inlet, 2.053 W protection and 1.368 W board. Budget 35.213 W conversion, 0.600 W bias and 0.091 W shared contact heat downstream. S13 adds a 50 W slot allowance, 10 W fanout, radio and extras. These are [load hypotheses](../power/budget/LOAD_REGISTER.csv). The paired tiers intentionally correlate loads with 95/90/85% conversion efficiency. Neither isolated [sensitivities](../power/budget/POWER_BUDGET_METHOD.md) nor coincident extremes constitute statistical bounds.

**4. Is studying 300 W justified?** Yes, as an owner stress target. Neither necessity nor adequacy is proved. It cannot cover the highest hypothetical case. Never credit a peak allowance toward continuous reserve.

**5. What duration is allowed?** Unknown. At baseline B and period T, mean input for a rectangular 300 W event of width t is B + (300 − B)t/T. With buffering behind a 240 W limit, require recovery η(240 − B)(T − t) ≥ 60t joules at the same plane. [Pulse checks](../power/budget/PULSES.md) range from 1 ms to 10 s at periods 2t, 5t, 10t and 100t. Sixty of 144 lack energy. Measure coincident inrush, fan start and endpoint steps. Verify source derating, foldback, output regulation, recovery and rearm with repeated pulses at each voltage and temperature.

**6. Minimum justified rating?** No unconditional production minimum. Require at least 1.25 × maximum accepted simultaneous continuous terminal power **after derating**, then separately meet the measured surge curve. The table gives conditional floors. The S13 stress window does not establish a continuous service requirement. Retain 240 W only if a measured and enforced subset stays within 192 W and overload and recharge tests pass.

**7. Worst cable current?** The default operating sweep peaks at 17.974 A demanded by hypothetical S13. S12/S22 require up to 13.079 A. The separate 300 W bus sweep reaches 17.742 A at 19 V and 117.86 mΩ. At 19 V the 192, 240 and 300 W **terminal** comparisons are 10.105, 12.632 and 15.789 A. None establishes supported ampacity. Measure both conductors and the inlet hot. Verify contact dispersion and current with installed mates. The 0.75 A Molex comparison cannot be multiplied by contact count. [Distribution study](../power/budget/INPUT_POWER_FEASIBILITY.md).

**8. Which interfaces conflict?** Two NVMe endpoints, WLAN and a slot need four direct PCIe controllers. Under the proposed three native USB SuperSpeed links and MGBE use, only C1/C4/C5 remain in the studied configuration. S12 excludes WLAN and slot. S13 preserves all desired functions with hypothetical fanout. Investigate bandwidth, alternate roles, switch overhead, clocks, reset, boot and BSP support. Four Type-A plus two Type-C hosts need aggregation. Do not assume simultaneous direct DP and HDMI, two USB device roles or same-port source and sink. Verify lane, pinmux and port allocations first. Preserve all 279 restrictions, 55 quarantined positions and 38 commercial reserved contacts.

## Thermal and interruption limits

**9. Which thermal cases are infeasible?** All 70 nonpositive limits at 50 °C ambient with θjp = 0.77 K/W exhaust the steady-state allowance. At 50 W, +10 K local rise and 97 °C target account for 22. At 60 W, +5 or +10 K and 97 or 99 °C account for 12 each. See the [five groups and exact snapshots](D01-B_INDEPENDENT_VERIFICATION.md) and private thermal-exceptions.csv. This is an infeasible combination of assumptions. Validate workload and transient impedance before extrapolating to real events.

Require θplate-air ≤ min((80 − Tin)/Q, (Ttarget − Tin)/Q − θjp) using local inlet Tin. At 60 W and 50 °C inlet the plate permits 0.500 K/W. The 99 °C SoC screen allows 0.457 K/W balanced or 0.047 K/W unbalanced. S12 high requires enclosure removal of 166.49 W including module and fans. S13 high reaches 202.81 W. Exclude external power and cable heat. Instrument blocked-inlet and fan-fault runs, local air, plate, junction and converter temperatures. [Cooling method](../power/budget/THERMAL_BUDGET_METHOD.md).

**10. Does the first interruption meet 20 ms?** Yes for S19 high at 25 °C with 235.855 W direct bus demand, 24 V open, 40 mF effective, 20 mΩ ESR and 16 V loaded cutoff. The model gives 26.014 ms. Over 20 ms the initial 11.520 J loses 4.717 J to the bus and 0.051 J in ESR. Remaining energy is 6.752 J at 18.374 V. A separate 240 W, 20 ms bridge needs 4.8 J delivered. Ideal capacitance 2Pt/(Vi² − Vf²) is 30 mF at 24→16 V. With 90% efficiency, ESR and 58.32% availability the integrated estimate is 59.955 mF nominal. No shutdown or storage-flush credit.

**11. Does repetition meet 20 ms?** No. At 5 A for 20 ms, ΔV = IΔt/C = 2.5 V. Stored energy reaches 8.714 J at 20.874 V. The second interruption lasts **14.231 ms**. Eight of 36 trains fail. A second 20 ms event requires at least 22.460 V or 32.688 ms of recharge. In the idealized direct case, restoring a full event at 5 A requires 45.0094 ms between outages, a minimum period of 65.0094 ms. At that limiting rate there is no margin for losses beyond those modeled. A 40 ms period cannot sustain the load at 5 A.

**12. How could recovery improve?** Evaluate shedding, higher effective storage, lower losses, longer rearm or increased controlled recharge. Full recovery in 20 ms would require at least 11.2524 A in this calculation. Charging power competes with live loads. The active high case already exceeds the input ceiling. Test actual droop, recharge and inrush, chattering faults and reverse energy with a partially depleted bank. Inhibit restart below a validated threshold. No device or threshold selected.

## Evidence and handoff

**13. What prevents production qualification?** Close [G01–G15](../power/POWER_ENGINEERING_GAPS.csv). Obtain effective NVIDIA errata and full PCN210341, PCN210100, PCN211461, PCN211462 and PCN214041 with amendments and actual order code, FAB and lot applicability. Match released BSP, nvpmodel, clocks, thermal behavior and the reference population and firmware. The attempted archived Jetson Linux r36.4.4 source remained inaccessible. Capture simultaneous HV/MV demand, inrush and reverse-current envelopes. Resolve ripple, external capacitance, ramp limits, EL047–049 timing, D37 leakage, bias-absent behavior and loss warning. Obtain installed Molex sharing and hot resistance data, selected peripheral envelopes, adapter curves, conversion maps, thermal limits, airflow and real flush times. Developer-kit and stress values cannot close these gaps.

**14. What should D01-C independently verify?** Ready only for separately assigned review. Rebuild the source-to-load map from official evidence, recheck all 41 sheets and 1,953 activation records against roles, 19 states and 64 transitions. Independently challenge 80/20 split, real concurrency, reserve, both roots, common returns, bias, hot losses and export boundaries. Reproduce low-line thresholds, storage energy, charge-limited repetition, 70 cooling exceptions and missing-data handling. Audit rejected cases, simulator tolerances, spreadsheet recalculation and browser outputs against frozen controls. Require physical evidence before any production conclusion. D01-C has not started.

## Verification record

The inventory, transient and independent calculation agents supplied retained work. A spreadsheet QA agent tested edits and restoration. The lead integrated the cross-checks, drawings, offline viewer, archive verification and acceptance. Independent software verification does not supply human signoff.

* 435 tests passed in a fresh process, 352 prior plus 83 D01-B. Zero failures, errors or skips. The 83 include 17 transient and eight thermal tests. Production guard and KiCad structure checks passed. All 83 also passed from fresh private extraction.
* DC and heat comparisons cover 1,068 rows each. All 4,320 thermal limits agree. The 20 original controls include a corrected false rejection. The 75 additional cases yielded 14 correct acceptances, 59 correct rejections, one unsupported and one indeterminate. No remaining false result. Six ngspice fixtures passed three refined grids. The failed coarse trial is preserved.
* [Defect history](../../validation/D01B_defects.csv) retains the stale Excel-format cache, blank input and zero guards, missing inventory witnesses in the first package and engineering failures. [Workbook QA](../power/budget/WORKBOOK_QA.md) covers 20 sheets, four standard variants and seven further recalculations including restoration. Microsoft Excel was not tested.
* Reviewed all 18 PDF pages. Chromium 156 offline verified the extracted HTML content in memory, with 120 cases, 1,275 comparisons and zero resource requests or page errors. Managed browser policy blocked direct file navigation. The largest absolute difference was 1.14 × 10⁻¹³ or less. Both ZIP inventories, CRCs, embedded ledgers and outer checksums passed. [Validation summary](../../validation/D01B_validation.json).
