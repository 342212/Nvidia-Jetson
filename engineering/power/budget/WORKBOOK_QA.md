# D01-B-R2 • Editable workbook verification

**Scope.** Software checks on conditional study data. Actual demand, temperature margins and hold-up remain unverified in hardware. Gate 8 fails and Gate 9 remains on hold.

The private snapshot `ORION-X64-D01B-Power-Budget.xlsx` has SHA-256 `fd9b71fea076afc6df45d66f8b7d0957bddbe463f04cc8bbeb6b5355f765b69c`. Its companion `workbook.json` records the source hashes, comparison counts and largest residuals. The separate private `qa.json` records edited cells, expected and observed values, negative tests and restoration. Earlier workbooks and failed calculations were preserved outside Git.

## Recovered defects

| Witness | Observed failure | Correction and retest |
| --- | --- | --- |
| Original dummy formula cache | Activation F7 reported 0 W instead of 0.05 W. | Retained the prior fix. Generate blank caches, force recalculation in a fresh Calc profile, transfer only results, then reopen. The prior corrected and final files both read 0.05 W. |
| Controls C12 set to zero or cleared | Both produced 238.825256 W at Summary F17, silently removing cable loss. | Require a positive physical loop. Both trials now propagate `#N/A`. Cable row 90 isolates the mathematical zero-path limit. |
| Controls C29 cleared | The product omitted a retention term. Required bank capacitance fell from 59.9554 to 47.9643 mF. | Each editable control has a checked value in column G. Missing retention now propagates `#N/A` to Ride P7. |
| Controls C27 set to zero | Ride P7 returned `#DIV/0!`. | Reject invalid efficiency upstream. The edited case now returns `#N/A` without arithmetic errors. |
| Reference cells editable | Reference and formula cells could be overwritten. | All 20 sheets have edit protection. The 211 blue numeric cells remain editable across Controls, Inventory and Phases. Protection prevents accidental edits and provides no access security. |

## Recalculation results

LibreOfficeDev 26.8.0.0.alpha0 build `2c87e51eeaa2b413ff4ae097b2705eea1995d8e5` ran headless. The tools used Python 3.12.14, XlsxWriter 3.2.9, openpyxl 3.1.5 and lxml 6.1.1. Microsoft Excel was not tested.

Each of four voltage and ambient variants passed 13,160 comparisons across 31 cases and three tiers, including independent current summation, voltage bisection and numerical hold-up integration. The variants were 24 V at 25 °C, 19 V at 50 °C, 28 V at 0 °C and 24 V at 40 °C. S22 retains its 50 °C override. The allowed error is absolute plus relative times reference magnitude. DC uses 1e-8 plus 1e-9 relative and bridge checks use 1e-9 plus 1e-8 relative. The largest independent DC residual was below 6e-13 in the compared units.

Six additional edited copies and a restored copy underwent forced recalculation. The tests bypassed interactive validation to exercise the formula guards.

| Check | Result |
| --- | --- |
| Nominal S12 | Low, middle and high adapter demand were 60.381334, 137.915372 and 243.032571 W. Applying the 25% reserve once gives 303.790713 W at high demand. |
| Cable sweep | All nine combinations of 19, 24 and 28 V with 192, 240 and 300 W at 25 °C agree with the independent static solver. The lossless limit gives current equal to power divided by voltage and zero cable heat. |
| 19 V stress | With 50 °C, 0.14 Ω loop at 25 °C and 20 W added to the high HV allocation, S12 reached 307.604761 W. Uneven thermal headroom fell to −0.1575 K/W. This deliberately adverse point conveys no module rating. |
| 28 V sensitivity | With the low protection term raised to 0.1 W, the low tier reached 60.313047 W. At a 192 W ceiling and 10% reserve the high-tier margin was −73.146389 W. |
| Insufficient storage | At 24 V down to 16 V, an ideal 30 mF bank provides only 16 ms at 300 W. Meeting 20 ms takes 37.5 mF even before derating. Equal start and floor voltages failed closed. |
| Invalid inputs | A missing or unknown active load, missing phase split, cleared controls, nonpositive loop and out-of-range efficiencies returned the expected `#N/A` on affected paths. The valid copies contained no errors. |
| Restoration | Reinstating the original inputs in the stressed copy reproduced all 10,816 cached formula results within tolerance. The delivered file hash stayed unchanged. |

Formula checks traversed explicit references and ranges in all 20 sheets, tested for dependency cycles and empty references, checked function names, and inspected critical total columns for constants. No cycle, broken reference, unsupported function or unexplained error was observed. The 25 °C resistance datum, loaded-voltage quadratic, one reserve at adapter terminals and stored-energy integral follow [the budget method](POWER_BUDGET_METHOD.md) and [the transient analysis](PULSES.md). No physical margin follows from cache agreement.

## Repeat privately

Set `PRIVATE` to an existing private directory outside Git. The first command creates a fresh destination. To retest an existing verified snapshot, use its directory as `OUT` and run only the last command. Optional `--stale` and `--previous` arguments take the original failed and prior corrected workbook paths.

```sh
OUT=$(mktemp -d "$PRIVATE/workbook.XXXXXX")
python3 scripts/power/budget/workbook.py "$OUT" "$PRIVATE"
python3 scripts/power/budget/workbook_qa.py "$OUT/ORION-X64-D01B-Power-Budget.xlsx" "$PRIVATE"
```

The mutation tool prints the new private test directory. Regeneration may change OOXML timestamps. Verify the new hash against the matching manifest and compare calculations separately.
