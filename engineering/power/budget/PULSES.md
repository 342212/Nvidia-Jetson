# D01-B-R1 · Repetition and interruption limits

The [original bridge study](TRANSIENTS.md) and its rejected first grid are preserved. The extension consumes the original simulation ZIP and the six protected-bus S19/S20 cases at 25 °C in checkpoint 4. All cases are REV-A sensitivities. No converter technology, component, trip point, overload policy or physical rearm delay is approved.

## RP · Repeating 300 W pulses

Each row in periodic.csv is a separate rectangular pulse train. The demand is referred to the adapter equivalent plane. G11b/c define 240 W continuous and 300 W conditional. TR09–10 of [TRANSIENT_INPUTS.csv](TRANSIENT_INPUTS.csv) provide duration t and baseline B. Study periods T = 2t, 5t, 10t and 100t, spanning 50% down to 1% duty. Repetition is 1/T. Actual temperature behavior within 0–50 °C, peak duration, source response, required recovery and sustainable repetition are unknown.

* A direct source would see mean power B + (300 − B)t/T. Compare the actual pulse against the source voltage, overload-duration, foldback and restart curves even if this mean is below 240 W.
* For a hypothetical 240 W limited feed with local buffering at the same plane, the minimum deficit during the pulse is 60t joules. A round-trip recovery fraction η of 1.0 is the mathematical limit and 0.90 is an independent loss sensitivity. Between pulses the system can replace at most η(240 − B)(T − t). The energy margin is this credit minus the deficit. This calculation assumes full replenishment access and sufficient storage, with no additional recharge-current constraint.
* The minimum replenished mean is the direct mean plus 60(1/η − 1)t/T. The corresponding continuous reserve margin is 240 − 1.25 times this replenished mean. It accounts for reserve once. A positive energy balance does not imply reserve compliance.

For 20 ms at 10 Hz and B = 192 W, direct mean is 213.6 W. The 90% recovery case needs at least 214.933 W on average, leaving a reserve shortfall of 28.667 W. A baseline of 240 W leaves no recovery interval at any tested repetition. Across 144 cases, 60 have an energy deficit. No screen establishes an adapter pulse rating or justifies treating 300 W as required continuous capability.

## RI · Repeated 20 ms interruptions

The private interruption.csv records each blackout up to ten occurrences or the first loss of regulation. The six CP4 powers are already at the protected bus and include modeled conversion and bias. No further conversion factor or adapter contribution is applied during the interruption. S19 preserves pre-loss demand as a stress trace. S20 assumes instant shedding to a lower level. Neither case extends pin-drive permissions past the D01-A shutdown edge.

Use TR02, TR03, TR05 and TR17a from the original study. Assume 24 V initial open voltage, 16 V minimum loaded voltage, 20 mΩ and 40 mF **effective**. Current is p/y with p at the protected bus and y the loaded voltage. Solve the discharge integral against elapsed time by bisection. End internal voltage x = y + rp/y carries forward. During the 20, 100 or 500 ms healthy gap, assume a separate current-regulated charger of 1 or 5 A (TR12). Increase x by It/C up to 24 V. Charging energy includes the increase in stored energy and I²rt. These fixed gaps examine rapid through slower restoration. They grant no restart permission. A cutoff stops the train. The ten-event horizon tests accumulation and does not establish indefinite service.

**Counterexample.** S19 high requires 235.855 W on the bus. Initially the bank can supply 26.014 ms. After 20 ms of demand the open voltage is 18.374 V. Restoring it to 24 V at 5 A takes at least 45.009 ms. A 20 ms gap restores only 20.874 V and the second interruption reaches the floor in 14.231 ms. Independent numerical quadrature and root finding reproduced both available times. Eight of 36 trains reach cutoff within ten events. Verify recharge headroom with the simultaneous running load, connector and cable losses, current limiting, cooling, lockout and restart policy. A 5 A charger delivering near 24 V requires substantial extra source power. No simultaneous supply credit is taken from the proposed adapter.

## RS · Plates T1 and T2

T1 and the first panel on T2 derive from the preserved 8,000-division ngspice 47 trials. The three independent 27 °C fixtures use TR16–18. Brownout reconstructs the driven input by adding the known loop drop to the saved receiving voltage. Discharge uses 240 W divided by 0.90 efficiency, computes current from terminal voltage and reconstructs internal energy using the ESR correction. Passive charge current follows the voltage across the charging resistor. Dissipation is instantaneous ESR heat only. Saved waveforms remain full-resolution in the archive.

The remaining panels plot the inverse of the constant-power bridge equation. At 90% net conversion, assuming 24 V initially, 16 V loaded cutoff, 20 mΩ and 40 mF effective unless varied, sweep capacitance from 2 to 60 mF at 120, 240 and 300 W, delivered power from 120 to 300 W at initial 19, 24 and 28 V, and ESR from 0 to 80 mΩ at 14, 16 and 18 V terminal floors. These continuous ranges bracket threshold crossings and extend ESR beyond the base study to illustrate sensitivity. No temperature-specific performance is inferred. sweeps.csv stores the SI axis values and time, with legend values labeled in V or W.

## Replay

The extended archive retains every original file and preserves the original checksum ledger as ORIGINAL.SHA256SUMS. Verify both manifests with sha256sum. From the extracted archive run `python3 R1/pulses.py --replay . --out NEW_DIRECTORY` with ReportLab and the Debian Open Sans fonts available. The simulation instructions in TRANSIENTS.md regenerate the original fixtures separately. To build the extension from the retained workspace, run `python3 scripts/power/budget/pulses.py --root /workspace/d01b --out NEW_PARENT/results` with a fresh parent directory. The script verifies the original input hashes, extracts the extended archive into a fresh directory and compares replayed numerical and graphical files byte for byte.
