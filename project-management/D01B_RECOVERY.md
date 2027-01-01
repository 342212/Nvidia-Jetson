# D01-B · Recovery on work

Owner authorized preliminary electrical studies only. Gate 8 FAIL, Gate 9 HOLD. Private root W=/workspace/d01b. O=$W/evidence. Activate /workspace/kicad10/activate. Root-relative S=scripts/power/budget. Use the last section as the continuation point. Resolve each checkpoint with git log --reverse --format=%H e3883a3..work -- project-management/D01B_RECOVERY.md and compare to corresponding private pushes readback. Never overwrite sealed cpN directories. Verify each from within it with sha256sum -c ../cpN.sha.

D01-A ZIP bfcead1050fb6ad41df7b846eb55574649a93e33e5962287d6010b988604ab59. Owner instruction SHA-256 6ced1e70c17b725e295d15fdbdbb8d9bf14ab851e2412fcb4ab8f6cb970eea03. Private freeze.json b3f7bae24df250f2c08b2d9e2d601209a9825e178000d1073743ea11e4196c7e includes the prior controlled hashes. Independent checks use abs 1e-8 SI plus rel 1e-9 for scalar power flow, abs 1e-7 SI plus rel 1e-8 for spreadsheet and browser calculations. Exact comparisons for counts and identifiers. Simulation tolerances are fixture-specific.

## 1 · freeze owner inputs and controlled power evidence

Verified owner PR 15 merge on main fe0a11d9927060b646dc8d6cda2a639aa0074e16. Baseline suite via scripts/power/README.md passed 352/352 with zero skips. KiCad 10.0.9 CLI and Python ABI verified, ngspice 47. Lead and independent verifier checked all 22 source hashes, D01-A archive and public hashes. Owner decisions set study targets only. All G01–15 closure conditions retained. Technical brief 6b9fe50c2d00a4e3fc5354da9f703e8033ed031f21b7c07381a2d043d2bab83c. Next reconcile load ownership and profile evidence.
Verified parent e3883a3a84f2a8d687134a05f2f1f095cebcc491. Private cp1.sha digest 84dfdafaede7f6e69e1d8a1301897d864c623388bcb19f4e8bd307bde715ed1a.

## 2 · map commercial module and peripheral load ownership

Ran python3 scripts/power/budget/inventory.py and unittest test_d01b_inventory (10 passed). Independent enumeration and 41 sheet paths reconciled. 63 records, 54 counted sensitivities, seven loss groups, one independent RTC and one reserve. Exact BSP profiles remain open after HTTP 403. Next freeze scenario activation and resource exclusions.
Verified parent ce384a7f924e18879122153de8b9933f192fd117. Private cp2.sha digest ea62094c61eb8f3aa19415301ebf9712218dd7af1508d1529ca9797c26e90e16.

## 3 · bind conditional demand snapshots to preserved sequence states

Ran scenarios.py and both inventory and scenario test modules (20 passed). Separate path and ownership check passed for all 31 × 63 links. S12 omits slot and radio. S13 assumes fanout and cannot prove direct operation. S19 and S20 use stored energy. Next compute flow from the frozen matrix and compare to the separate oracle.
Verified parent 5338c112350daf8cee86991197662733ae2fe4f8. Private cp3.sha digest d854878bf2815da0ebec28acde2096f06f37c6f740a9bde18ae746cff850671a.

## 4 · compute hierarchical budgets and verify adapter thresholds

Run model.py then margins.py with O exported. 1,068 rows checked against a separate 52-digit bisection forecast. All ten applicable fields matched, 13 primary tests passed. First challenge rejected a valid ideal-wire limit. Retained pre-zero-model.py and original responses, permitted explicit zero in the math kernel and verified 8 acceptances, 11 rejections, one unknown and no errors on the same blind cases. Physical conductors remain mandatory. Clarified rearm after rail shutdown versus warm restart. Next verify feed and contact stress.
Verified parent 526bc47ba8948e68184eb78d8f1d51efa65c5625. Private cp4.sha digest ce4bbebcb84f1d909b308000303797bd5c4255256e2308461391396c5553183c.

## 5 · qualify supply and return paths from recovered distribution study

R1 verified sealed cp1–cp4 and 44 focused regressions. Retained initial uncommitted files privately. The 504 feed and 660 contact records replayed identically. Run distribution.py then distribution_bounds.py with O exported. Independent upper-root bisection, seven sharing controls, 252 regulation and 144 landing cases. Exact ideal total R now returns one equilibrium, physical configurations reject a missing conductor. 52 focused tests passed. No production resistance budget. Next integrate the recovered simulations, interruption repetitions and transient plots.
Verified parent 614739460f1d9afeddb2a3ba2a2e6f7cc41f614c. Private cp5.sha digest db37e64023213b62d25f1436472c9dad029b2f078f98b84b1dbeeed3e5f2924b.

## 6 · verify generic ngspice fixtures and repeated ride-through limits

Preserved original ZIP and rejected time grids. Rebuild via transients.py and pulses.py as described in TRANSIENTS.md and PULSES.md using new output paths. Six ngspice fixtures on three refined grids, 504 bridge cases, 144 periodic sensitivities, 36 interruption trains and 17 passing tests. Independent integration reproduced S19 high 26.014 then 14.231 ms. Original 20 µV spread bound retained. New simulation archive a88d71bd11c72925d4d181b6ce92ca57b5bc3777cd59c5452bde8003a3f5c64b. EL047–049 remain open. Next check enclosure power partition and plate and junction limits.
Verified parent 97f6681da309bbb5db67f43ff06ef65c30ceecdd. Private cp6.sha digest e76d5a466e6de30d91eb0a0541fc481157def6ce2fd7471b21224f55c0e86352.

## 7 · partition enclosure heat and bound degraded cooling

Run thermal.py with O containing the preserved budget.csv. Eight thermal tests passed. 1,068 independent balances agree within 2.85e−14 W, 4,320 independently checked θ limits include 70 nonpositive cases. Validate actual local air rise and fan fault response before hardware selection. Next freeze the integrated review and run the complete regression suite in a fresh process.
Verified parent c90d0d65e63bd32388bdb84ed5af6bd863e84716. Private cp7.sha digest 04b910921c67b043485f14e4d71596d623bcb79853c93af8a28241cb2b1c3bea.

## 8A · reconcile frozen challenges and independent acceptance evidence

Recovered CP1–7 on work and checked every manifest, including CP6, CP7 and the R1 simulation archive. Preserved unfinished files under r2/snapshot before changes. Blind comparison and 435 tests passed. Kept failures including S19, all 70 thermal cases, stale spreadsheet and invalid cell trials. No physical release. Next verify guarded workbook edits, preserve viewer, render plates and check both extracted archives for 8B.
Verified parent 70ca3f9832fe43a04e1d880d25c1d6a5de786224. Private cp8A.sha digest 9d2ddbd14ba96f12f45232956a6015345deefb1e7a7c7229fa59ffee5d59313a.

## 8B · verify editable workbook and seal the private power study package

Private r2/delivery preserved before acceptance. SHA256SUMS digest 467dc747841d001fe94296963e16a474e14e4e0e844cf4a1660040320d29bcf6. Reopen via scripts/power/budget/README.md. Recheck all hashes inside both archives. Evidence ZIP 174 members including 41 unmodified unimplemented inventory sheets after first replay exposed missing witnesses. Simulation ZIP unchanged, 85 members. Reopened 10,816 caches, verified 1,275 fields from packaged bytes offline and ran all 83 focused tests from fresh extraction. Original failures remain under r2/xl, xl/trial-57IT and r2/package-up9490w1. LibreOfficeDev only. Next decide A–R, update project handoff and verify containment.
Verified parent 19ea100f4deeac31e6ae13e4ade281a8681fc422. Private cp8B.sha digest 2badb077fa485f27e4a7eb45f8e083eb503711aeb49ee91faa78396db7e6adcd.

## 8C · record power budget acceptance and stop at the review boundary

Final D01-B checkpoint. No unfinished computational operation. All 435 tests passed in a fresh process, zero errors, failures or skips. Gate 8 FAIL and Gate 9 HOLD. The [A–R matrix](../validation/D01B_acceptance_matrix.csv) and [14 review answers](../engineering/reviews/D01-B_POWER_BUDGET_REVIEW.md) govern interpretation. Physical qualification remains blocked by [G01–G15](../validation/D01B_remaining_evidence.csv). Production baseline unchanged. Stop. No D01-C assignment.

For recovery, compare git log -1 --format=%H -- project-management/D01B_RECOVERY.md with entry ten of $W/pushes and the remote work history. Verify cp8C and cp8B as above. Read cp8B/package-check.json and run sha256sum -c SHA256SUMS from cp8B/delivery. Use this exact private copy if r2/delivery is lost. The pre-fix copies and failed standalone replay are evidence only. Follow scripts/power/budget/README.md to check fresh extractions. Never upload the private package or substitute prior cached workbooks.
Verified parent f01fd74c06edc145873a4d2153406e53519df6ce. Private cp8C.sha digest b1401f55ba9d273f4a9e91c17c8bd9c03779b30eb9ed79442c2a387c70023c79.
