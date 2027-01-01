# D01-C1 · Storage reference planes

**2B PASS for reconciliation.** The [individual matrix](../../validation/D01C1_storage_discrepancies.csv) contains 24 distinct keys. S19 (LOSS) and S20 (BROWN) each have three tiers at four temperatures, with voltage NA. The original [scenario register](../power/budget/OPERATING_SCENARIOS.csv) classifies both as B. [Scenario review](../power/budget/SCENARIO_REVIEW.md) distinguishes pre-loss demand from prompt shedding.

## What changed

The [locked inputs](../../scripts/verification/d01c1/forecast_lock.json) bind both forecasts, their plans, checks, candidate and prior failure evidence. The [reconciliation](../../scripts/verification/d01c1/storage.py) requires an exact single substitution in the independent implementation. Its storage branch initially wrote “bus” in the plane field. The corrected forecast writes “protected bus”, the original D01-B identifier. Misplacing this boundary could charge upstream feed loss or omit conversion losses from an energy calculation. The old numbers already used the correct boundary.

Compared every forecast cell as text after joining by scenario, tier, source voltage and temperature. Of 83,304 cells (1,068 × 78), 83,280 were identical. No adapter row changed. Only those 24 plane labels differed. No numerical, unit, duration, availability, class, feed, stored-energy or export change. The old short log contains just the scenario and field values, so it corroborates multiplicity only. Both full comparison logs replay exactly, including all old failing keys. D01-B cp4 remains unchanged. No acceptance based on sorting or rewriting the candidate.

## What the energy covers

| Snapshot | Protected bus W, low / mid / high | Energy J for 20 ms, low / mid / high | External loads W |
|---|---|---|---|
| S19 before shedding | 59.9383 / 135.6038 / 235.8546 | 1.19877 / 2.71208 / 4.71709 | 13.15 / 37.7 / 74.5 |
| S20 after assumed shedding | 5.92235 / 19.0528 / 52.0357 | 0.11845 / 0.38106 / 1.04071 | 0 / 0 / 0 dynamic |

Both have a storage feed and no adapter, cable, protection-path or reserve result. Values repeat with temperature because the only temperature law in this screen applies to the absent cable. The stored-energy source must deliver the converter inputs and direct load at the protected bus. Stage outputs include connector losses where applicable. Consumer outputs include exports once. S20 zero exported dynamic allocation follows the assumed shedding schedule. Actual demand stays UNKNOWN. Bus energy equals bus power times the assumed interval. No source-side storage efficiency, ESR, usable voltage trajectory, leakage, ride-through success or actual event duration is verified.

Reproduce from the repository root with PYTHONPATH=scripts/verification python3 -m d01c1.storage /workspace/d01c1/b /workspace/d01b/cp4/budget.csv NEW.csv. Output must be new. The raw frozen flow.py is retained byte-for-byte to reproduce the forecasts. Use the locked reconciliation for evidence checks.
