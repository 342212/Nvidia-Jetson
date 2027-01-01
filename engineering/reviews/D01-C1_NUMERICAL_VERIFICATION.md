# D01-C1 · Independent DC power verification

**2C · PASS_WITH_RESTRICTIONS.** The 1,068 static sensitivities reproduce the recorded arithmetic. The 54 load proxies still lack measured continuous and peak values. All 1,068 physical demands remain unknown. No contact rating, supply, dynamic performance or hardware release is qualified.

[Case errors](../../validation/D01C1_numerical_comparison.csv) · [Statistics, probes and challenges](../../validation/D01C1_numerical_summary.json) · [Storage](D01-C1_STORAGE_RECONCILIATION.md) · [Module limits](D01-C1_MODULE_POWER_SPLIT.md) · [Resource defects](D01-C1_INPUT_VALIDATION_DEFECTS.md)

## Independent channels and acceptance criteria

* The original reviewer froze a [Newton implementation](../../scripts/verification/d01c1/flow.py) and forecasts before comparison. Its four hash-bound [D01-B inputs](../power/budget/) are the engineering assumptions, consumer register, operating scenarios and simultaneity matrix. No D01-B calculation functions are imported. A fresh freeze including the 58-digit predictions matched v2 byte for byte. The original v1 and revised v2 plans, implementations and failed comparison remain identifiable by [hash](../../scripts/verification/d01c1/forecast_lock.json).
* The lead [reconstructed the ledger](../../scripts/verification/d01c1/numerical.py) from all 1,953 associations and checked all 93 scenario/tier combinations against the candidate rows. [Checkpoint 1](D01-C1_LOAD_INVENTORY_REVIEW.md) provides independent activation and ownership evidence. These checks share the frozen inputs. An incorrect common engineering assumption can pass both.
* The [analytical reviewer](../../scripts/verification/d01c1/roots.py) used a rationalized current solution and cumulative drops. All 19 feed fields per case passed against the Newton forecast at 10⁻⁴⁸ × max(1, |reference|), including the second root and intermediate nodes. Storage checks use applicable bus power and explicit absent fields. The largest analytical current difference was 7.45 × 10⁻⁶⁵ A or less.
* The pre-existing forecast limit is |difference| ≤ 10⁻¹² SI + 10⁻¹² |forecast|, tighter than the project protocol. Internal ledger checks use 10⁻²² × max(1, |x|, |y|). Relative error divides by absolute forecast. Identical zeros contribute zero and an observed nonzero against zero fails the supplementary guard. Case keys, class, plane, feed, unknowns and applicability require exact matches.

## Numerical results

29 adapter snapshots × 3 tiers × 3 source voltages × 4 temperatures give 1,044 rows. Two storage snapshots × 3 × 4 give 24. All 62 original fields checked on every row. 57,384 numerical and 8,832 exact checks passed. Included in the exact checks were 312 inapplicable cells (13 per storage row, including the voltage key) and 1,068 UNKNOWN demands. Missing required values, unqualified arithmetic rows and comparison failures were all zero.

| Unit | Checks | Maximum absolute | Maximum relative | Mean absolute | RMS |
|---|---:|---:|---:|---:|---:|
| W | 45,708 | 2.0931e−42 | 5.7802e−44 | 2.9299e−44 | 1.2081e−43 |
| A | 6,384 | 7.9911e−44 | 7.0763e−45 | 1.3185e−45 | 4.5135e−45 |
| V | 2,088 | 5.1745e−44 | 9.4126e−45 | 1.3060e−44 | 2.0770e−44 |
| J | 1,068 | 4.9235e−21 | 4.6703e−28 | 1.7205e−22 | 7.4836e−22 |
| s | 1,068 | 0 | 0 | 0 | 0 |
| Efficiency ratio | 1,068 | 0 | 0 | 0 | 0 |

Across numerical fields the pooled mean absolute difference was 3.20214e−24 and RMS 1.02094e−22. Pooling SI numbers is a regression statistic with no common physical unit. Each CSV row uses the same convention at 12 significant digits. Worst absolute was energy in S22/mid/19 V/40 °C over 86,400 s (4.92354e−21 J). Worst relative was energy in S29/high/24 V/40 °C (4.67031e−28). The historical budget computes interval energy after leaving the 45-digit solve context, at 28 decimal digits. The residuals are consistent with rounding. Maximum full source closure error was 1.5235e−42 W.

## Equilibrium, conditioning and failure limits

Let Vs be the adapter voltage, R the total loop resistance, I the supply current and U the receiving voltage. With constant bus power P, U = Vs − IR and P = UI. Therefore RI² − Vs I + P = 0 and D = Vs² − 4RP. For Vs > 0, R > 0, P > 0 and D > 0 the two currents are (Vs ± √D)/(2R). Use the smaller current **2P/(Vs + √D)** with U = (Vs + √D)/2. It approaches the ideal-wire and no-load solutions continuously. The other current U/R has receiving voltage IR for the selected I. Its high dissipation precludes treating it as the design branch. At 10 V, 2 Ω, 8 W both 1 A at 8 V and 4 A at 2 V satisfy the equation. The corresponding losses are 2 and 32 W.

The independent predictor solves for normalized receiving voltage by Newton iteration from the high side. With conductance G and constant current C added, (1 + RG)U² − (Vs − RC)U + RP = 0. Normalize by (Vs − RC)/(1 + RG) and use the root product for the low branch. Require positive available voltage and discriminant. The 20 V, 1 Ω, 0.25 S, 2 A, 40 W test gives 11.65421149 V and 2.74578851 V.

* For R = 0 the ideal current is P/Vs. For P = 0 use zero current. With R > 0 the other zero-power solution is a short circuit. The mathematical limit never excuses a missing physical supply or return. Reject nonpositive Vs, negative demand or resistance, nonfinite values and missing applicable inputs.
* P peaks at Vs²/(4R), where I = Vs/(2R). The double root has zero incremental margin. At 24 V and 0.1 Ω reject 1,440 W at the fold and 1,441 W beyond it. Also require I within any independently specified source limit. At 24 V, 0.07 Ω, 187.52 W the exact current is 8 A. A lower ceiling fails. The historical solver imposes no measured current ceiling. Actual available current remains indeterminate.
* dI/dP = 1/√D. Relative sensitivity to P is κ = (Vs + √D)/(2√D). Maximum κ in the grid is 1.08131041 at S13/high/19 V/50 °C. For 2 V and 1 Ω at 1 − 10⁻¹² W, κ is 500,000.5. At 1 − 10⁻²⁰ W it is 5,000,000,000.5 and binary64 rounds the discriminant to zero. The adaptive decimal solution resolves 0.9999999999 A. At 1 − 10⁻⁸⁰ W the frozen 66-digit predictor conservatively rejects an unresolved fold. The analytical solver still separates the roots.
* At 24 V, 240 W and 10⁻³⁰ Ω the subtractive binary64 formula returns 0 A. The rationalized expression gives approximately 10 A. No such loss was seen on the grid. Static solutions establish neither control-loop stability nor transient feasibility.

## Accounting from terminals to consumers

See [assumptions](../power/budget/ENGINEERING_ASSUMPTIONS.csv) G11, G13, G14 and S01–12. Cable loop resistance is 0.040[1 + 0.00393(T − 25)] Ω for the pair. Add 0.010 Ω inlet, 0.012 Ω protection and 0.008 Ω board once each. Only cable resistance varies with ambient. Self-heating and temperature effects on contacts, conversion and loading remain unknown. Each cut loses IR volts and I²R watts. The historical terminal_V field is the receiving voltage, while voltage_V is Vs. Check cable output, protection input, protection output and protected bus separately.

At 19 V and 50 °C the loop is 0.07393 Ω. A terminal output of 240 W implies 240/19 A and **228.203967 W at the bus**. Requiring 240 W at the bus instead gives 13.322163 A and **253.121099 W at the source**. Calibrating a constant current and a resistance to 240 W at 19 V yields 228.203967 W and 218.039891 W at the bus respectively. There is no established load law for all consumers.

* Sum enabled carrier, external and module loads once. INPUT is direct. AO and IO are accounting groups. Each energized regulated group takes (load + allocated contact loss)/η + 0.15 W at the bus, with η = 0.95, 0.90 or 0.85 for low, mid or high. Bias was counted 1,068 times for AO, 732 for IO and 1,032 each for HV and MV. No direct-path bias increment. Disabled dynamic loads imply no measured bound on leakage or live controller bias. Confirm efficiency curves exclude separately added bias.
* Commercial module HV/MV watts follow the unverified 80/20 sensitivity whenever active, at 12 V and 5 V. One site carries 1.25 times the group mean and the remaining sites share the balance. Sum 0.030 Ω times each squared site current for 39 HV, 10 MV and 20 assumed effective common returns. Sum HV and MV currents **before** squaring for the return group. Apportion that heat by current once. At 60 W this gives 4 A, 2.4 A and 6.4 A total return, with 0.09137004 W connector heat. No credit for J62, no commercial SYS_VIN_SV. D37 backup remains independent and unknown. No continuous current rating follows. The owner-reported 7,776-case external check with approximately 2.22e−16 W maximum disagreement supports the existing split regression only.
* At the bus, input equals load + contacts + conversion loss + bias. At the adapter, add the four feed losses. Multiply actual modeled source power by interval for energy. Apply the 25% reserve once at the adapter rating boundary. Margin is 240 − 1.25 × adapter W. Expansion is 192 − adapter W. Neither reserve nor available headroom is load or heat. No adapter quantities apply after input loss.
* S12 and S22 high at 19 V, 50 °C need 235.85455 W at the bus and 248.50104 W at the terminals, including 12.64649 W feed loss of which 7.51468 W is cable. External dynamic allocation is 74.5 W. Hypothetical S13 high reaches 341.50301 W at the terminals. Arithmetic success preserves the adverse result and the C1 interface hold.

## Reproduction and challenge scope

Run from the root with a new private destination. The fresh prediction is sealed before reading candidate rows. Only the derived comparison and summary belong in Git.

    source /workspace/kicad10/activate
    export PYTHONPATH=scripts/verification
    folder=$(mktemp -d)
    python3 -m d01c1.numerical /workspace/d01c1/b /workspace/d01b/cp4/budget.csv "$folder/run"
    python3 -m d01c1.challenge

The [frozen expectations](../../scripts/verification/d01c1/challenge_controls.json) cover all 26 requested mutations plus additional controls including the earlier protocol. All 61 matched, with 12 VALID, 44 INVALID, 2 UNSUPPORTED, 2 INDETERMINATE and 1 INSUFFICIENT_EVIDENCE. Zero false acceptances, false rejections or unexpected classifications. The JSON gives individual outcomes and reasons. These probes test the review checks, including explicit SI and evidence contracts. They do not certify the D01-B parser for arbitrary user inputs. Normal and optimized runs reproduced the reports byte for byte.
