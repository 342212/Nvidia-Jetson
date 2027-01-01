# D01-B · Interruption, pulse and shutdown sensitivities

**REVIEW_REQUIRED.** The owner targets 20 ms of supply interruption. The figures below describe isolated, conditional power paths. No bank, threshold, capacitor rating, source handover, production interface or shutdown interval is selected. Gate 8 FAIL and Gate 9 HOLD remain in force.

## Bridge

See TRANSIENT_INPUTS.csv for independent sensitivity coordinates TR01–08, TR12 and TR19. The tables use SI values internally. The inherited owner anchors are G11b, G11c and G14b in ENGINEERING_ASSUMPTIONS.csv. Each private result row identifies a case, its input basis, measurement plane, conditions and scope. A fixed point in a sweep specifies a single value. Sweep endpoints give no bounds on hardware.

The bank is assumed already charged and isolated from the failed inlet. Its initial **open** voltage is independent of the adapter reading. Determine it after cable, protection, precharge, ripple and regulation effects. A 24 V or 28 V bank cannot feed the 7–20 V commercial HV input directly. The retained load P includes supervision, required conversion bias and retained consumers once. Here η includes the entire conversion overhead. Do not apply it to a number already expressed at the bank. The 240 W delivered trial deliberately stresses the output plane. It exceeds the continuous 240 W adapter equivalent once losses are included.

An ideal isolated reservoir delivers E = Pt. At 240 W for 20 ms this is 4.8 J. With no losses, C = 2E/(V₀² − V₁²), giving 30 mF between 24 and 16 V. The final voltage represents remaining unusable energy. It is not a documented UVLO. In the extended model let x be internal capacitor voltage, y loaded bus voltage, p = P/η, r branch ESR and f the usable capacitance fraction. Then

- I = p/y and x = y + rp/y. Use the high-voltage branch y₀ = (x₀ + √(x₀² − 4rp))/2.
- Require y₀ > y₁ > √(rp). The final internal voltage is x₁ = y₁ + rp/y₁. A fold or insufficient initial voltage invalidates the calculation.
- Since C_eff dx/dt = −p/y, integration gives C_eff = pt / [(y₀² − y₁²)/2 − rp ln(y₀/y₁)]. Nameplate C = C_eff/f. The code independently integrates I²r and checks ΔE = pt + E_ESR. Static branch feasibility gives no control-loop stability proof.

Private hold.csv covers seven parameter combinations at each of 3 initial voltages, 3 terminal cutoffs and 8 loads. IDEAL, ETA and ESR progressively add 90% efficiency and 20 mΩ. TOL adds a 0.80 available fraction. WARM applies two further factors of 0.90 for hypothetical aging and bias. ADVERSE applies a further 0.90 for temperature, giving f = 0.5832. COLD_R raises ESR to 40 mΩ. These deliberately separated perturbations expose sensitivity. No aging curve, temperature coefficient or voltage rating is claimed. Confirm correlated C(V,T,life), ESR versus frequency and temperature, peak and RMS currents, leakage, rated-voltage derating, surge and safe discharge against the eventual technology.

| TR01–08 · 240 W for 20 ms to 16 V | Required effective C | Nameplate sensitivity |
|---|---:|---:|
| Ideal from 24 V | 30.000 mF | 30.000 mF |
| Adverse from 19 V | 115.215 mF | 197.557 mF |
| Adverse from 24 V | 34.966 mF | 59.955 mF |
| Adverse from 28 V | 20.858 mF | 35.764 mF |

The middle adverse trial supplies 5.333 J at the loaded terminals. Additional ESR heat is 0.0728 J. Current rises from 11.216 to 16.667 A. The bank must retain 16.333 V internally at cutoff. These values assume constant conversion performance as voltage falls. A 19 V start with only 1 V of terminal headroom and 300 W load can approach 1 F under the adverse sensitivity. Establish actual operating corners before choosing an energy store.

## Charging and reduced demand

Private charge.csv reverses the capacitance tolerance for a fresh, high-C bank. At 1.2 times the middle adverse nameplate, the isolated charging fixture presents 71.947 mF. Charging to 24 V stores 20.72 J. At 5 A constant current the ideal minimum time Cx/I is 345.3 ms and charger terminal voltage must reach at least x + Ir = 24.1 V. A direct 24 V source cannot maintain that current to the endpoint. Pulse current limits, charger losses, loaded-start priority, surge energy, repeated failures and cooldown are open. Keep precharge and any startup enabling from prematurely releasing load. Short-circuit clearing must consider stored energy after the adapter has disconnected.

Private shedding.csv uses 90% efficiency and zero ESR to isolate the effect of latency. If full load lasts d within a 20 ms interruption, E = 240d + P_reduced(0.020 − d). For d = 5 ms and 60 W remaining the load consumes 2.1 J. That reduction requires verified early hardware action. If the contract instead requires 20 ms of full demand **after** 5 ms detection, it needs 6 J delivered. No load shedding or additional interval is guaranteed.

## Pulses

Private pulses.csv studies a 300 W **adapter output** request. Over 1, 10, 20, 100, 1000 and 10000 ms, it consumes 0.3, 3, 6, 30, 300 and 3000 J respectively. The deficit versus a hypothetical hard 240 W source is 60t joules at this same plane. At 20 ms this is 1.2 J. With base demand B below 240 W the best possible energy-only replenishment time is 60t/(240 − B), giving 25 ms at B = 192 W. B = 240 W leaves no replenishment capacity. Conversion, routing and charge losses increase the burden. Neither pulse energy nor average power establishes overload regulation, repetition allowance, foldback behavior or the need for 300 W. Require the actual source overload envelope and simultaneous cold-start, workload and restart current traces.

## Loss detection

NVIDIA P3737 A05 Concept K sheet 32, design BOM K, Allegro and ODB++ agree on the selected input path. R421 senses **VCC_SRC_FET before Q17**. R422 returns to board ground. U69 sees the divided voltage. R1177 couples its output to the shared low-assertion path at J3 L55. The two sense capacitors and the feedback option are crossed out and absent in the design BOM. The corresponding detector in NVIDIA Jetson AGX Orin Series Modules Design Guide DG-10653-001 v1.81 §5.5 p30 Fig 5-12 has different example values. The 39 HV contacts are on VCC_SRC **after Q17**. Evaluate the recommended minimum at the connector relative to its local return per NVIDIA Jetson AGX Orin Series Modules Data Sheet DS-10662-001 v1.81 §3.1 and Table 7-2.

The design’s fixed 2.0 V detector threshold and opposite ±5% resistor extremes alone give 5.850–6.703 V upstream. For an assumed constant forward drop D, linear fall magnitude s and latency τ, lead to the local 7 V boundary equals (V_trip − 7 − D)/s − τ. At nominal ratio, zero drop and latency and 1000 V/s it is approximately −0.745 ms. None of the 36 detector.csv trials yields positive lead or usable passive input energy above that boundary. The static detector alone cannot guarantee early warning under those assumptions. This does **not** establish a hardware violation. Load isolation, local energy, reverse flow, other shutdown causes, tolerances, hysteresis, threshold slew response, actual gate operation and falling-order behavior require synchronized measurements.

An isolated reservoir may stay high after its source disappears. Check input loss upstream and stored energy downstream separately. In warning.csv the adverse 24 V trial with loaded-bus warning at 20 V has only 9.185 ms and 2.204 J left at 240 W after a hypothetical 100 µs latency. A warning at 22 V leaves 14.625 ms. Compare available lead against measured worst-case detection, reaction, isolation and discharge timelines. Neither warning level is proposed for use.

## Shutdown evidence

- **Short interruption and brownout.** Prove retention throughout transient droop, recovery without oscillation, precharge rearm and first-fault latching. Prove the energy-return path for module rails per DG §5.2 p24.
- **Emergency stop.** Preserve DG Figs 5-3 through 5-5 pp21–23, EL047–049 holds and event-specific EL050–052 constraints from D01-A. The ≥10 ms event-to-illustrated-HV-fall dimension cannot serve as a software shutdown timer. Confirm no backfeed by carrier permission withdrawal, switched rail falls, and MV below 100 mV before any restart.
- **Handover and UPS.** No automatic transfer credit. Verify source qualification, reverse isolation, negotiated power, break time, battery age, availability and loss alarms separately.
- **Ordered stop and NVMe flush.** Measure joint worst-case OS response, dirty storage, NVMe volatile-cache flush completion and power-loss behavior, peripheral drain, control retention and actual rail-off sequence. Integrate the measured demand over this timeline including upstream losses, available end-of-life energy and rearm. The 20 ms bridge conveys no such assurance.

## Analysis and simulation replay

ngspice 47 ran behavioral and passive fixtures, all in isolation at the simulator's 27 °C default. TR16–18 in the input ledger give the conditions. Power source resistance is lumped, with both legs explicit in path and droop. No silicon dynamics, inductive surge, protection response, control stability, ripple or thermal dependency is represented. The nonlinear load guard at 8 V must remain inactive at every saved point. Standalone simulation.csv reports every grid and endpoint.

| Fixture | Analytical check | Finest-grid endpoint |
|---|---|---:|
| path | 24 V − 10 A × 0.1 Ω | 23 V |
| droop | Linear source ramp to 19 V minus loop drop | 18 V |
| cpl | High root at 240 W and 24 V across 0.1 Ω | 22.954451 V |
| hold | Solve integral at 20 ms, 40 mF effective, 20 mΩ, 240 W at 90% | 17.179946 V |
| step | Exact RC convolution of a 5 to 10 A linear ramp | 23.000000 V |
| charge | 24(1 − exp(−t/RC)) at 240 ms with 4.8 Ω and 10 mF | 23.838289 V |

Before running, the script records sample agreement ≤50 µV + 10⁻⁵ × |V_ref|, end spread ≤20 µV and grid time slack 10⁻¹² s. The original hold grid with 100, 500 and 2000 maximum-step divisions failed endpoint spread at 23.318 µV. Its three raw trials are retained in initial_rejected. Tightening step limits to T/400, T/2000 and T/8000 in a fresh directory with unchanged tolerances gave 1.187 µV spread for hold and ≤10.181 µV across all six fixtures. Every accepted waveform sample passed against the analytical trajectory. Reject missing endpoints, non-finite values, invalid sample spacing, guard activation or solver diagnostics.

From the simulation archive run `sha256sum -c SHA256SUMS` then `python3 transients.py --without-reference --out /tmp/new-bridge-replay` with ngspice available and an unused output path. This omits the controlled design-export join and detector.csv regeneration. For a full rebuild from the repository run `python3 scripts/power/budget/transients.py --out NEW_DIRECTORY --private /workspace/d01a/evidence --archive NEW_ARCHIVE.zip`. Pass `--initial-trial /workspace/d01b/sim/trial-e3wjjEwe` to retain the original rejected grids.
