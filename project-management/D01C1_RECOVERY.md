# D01-C1 · Recovery on work

**Scope of R1** is checkpoint 1 only. Keep Gate 8 FAIL and Gate 9 HOLD. Read the most recent section before resuming. Baseline a16ebc670d77735025fc4136d30e23249bb3f719. At recovery remote main was b658565ef854995c4f6ec489a5e644fe201b1d31, different from the earlier session. Never update it.

Use W=/workspace/d01c1, X=$W/r1, S=scripts/verification/d01c1. Original assignments are snapshot/D01-C1.txt and snapshot/R1.txt under X. The private inventory $X/inventory.csv records every artifact, hash, role, dependency, status and outstanding operation. Its SHA-256 is 2fccf3eee8be23461e79000e848c75385ee7dadd8307df56e1d7f7064ec748b9. The 55-file $X/snapshot.sha digest is acfd200faf454d446287c88b70591e51886f1cb58f391b71675f17df90f4b967. Verify from $X/snapshot with sha256sum -c ../snapshot.sha. Use the same method for each $X/cp1A or cp1B. Locate commits via git log --reverse --format=%H a16ebc6..work -- project-management/D01C1_RECOVERY.md and compare to the private pushes record.

The original reviewers were no longer live. Existing records rather than new agent runs support this recovery. The lead checked branch ancestry, original assignment digest, D01-A archive, ten D01-B manifests, both deliveries and 22 controlled hashes. See cp1A/continuity.json. Fresh preflight selects the 10.0.9 CLI and libraries after sourcing /workspace/kicad10/activate. Use PYTHONPATH=/workspace/kicad10/usr/lib/python3/dist-packages with /usr/bin/python3 for pcbnew 10.0.9+1. Baseline lead/baseline.log records 435 tests without skips.

## 1A · Inventory and rail allocation

Preserved both interface reconstructions under $W/a. run2/freeze.json SHA-256 18d5da35f055d54b8a5841d7595fc885ffbba6456aba6f1cd1b577b2733952be. Rechecked run2 from frozen expectations in $X/one. The 41 sheets, 63 records and 1,953 relationships reproduce. Only 28 of 64 transitions have candidate adjacency. Reviewed the 7,776 retained sensitivities in $W/lead/splits.csv (8ee8b8be6981dfb5e2451bb1f1b76d0ee14b12db50434dba513a271f2dfbf194). No verified split. Seven focused tests passed including frozen mutations. See [inventory](../engineering/reviews/D01-C1_LOAD_INVENTORY_REVIEW.md) and [split](../engineering/reviews/D01-C1_MODULE_POWER_SPLIT.md). Private cp1A.sha digest 8294fab3b49b73d0308487662bdd4ce0c9fd727e18220b2538851ed5713a5da2. Next for 1B inspect C1, alternatives, restrictions and run full regression.

## Preserved later work · Do not execute in R1

* Numerical reviewer. $W/b/frozen/sealed.json SHA-256 762ee7851a7bb9aca0a4fcbb8dd00e535d75bc7874294438025f6b7f5d644b1b. Preserve v1/flow.py, v1/delta.json and compared/comparison.json. All 24 deltas concern the storage plane label. The recovered revision $W/b/v2/sealed.json digest is c29e80d845908679dff21fdad1038bf73a41616e52239ad9ba1c71a51c1cb5ee. Its predictions.csv digest is e4df60f5a77781941c878aa17b5f03173935ed91d257407af726c58e3dccf09f. $W/b/v2compare/comparison.json (d17188c9ef88ba46f7f64d6e6b5ac338cd94571c21a43d60b248b9e49aa6cb80) reports no remaining discrepancies. This is prior agent output awaiting independent integration.
* Source reviewer. $W/c/run/sealed.json SHA-256 159e99ba947308af40a86813e3c3b72e0f7b3399b1f78c5d915b2d9fde0508eb covers ORION-X64-D01C1-Power-Thresholds.csv (fcbb68d4c761b821fcf60231a237af1c6aee74e49db7be4b8d1602d50ae8a5a1), floors.csv, protocol and counts. The 20,880 rows, 348 floors and eight prior tests are provisional. No completed source-study report. At checkpoint 3 verify the base join to the accepted checkpoint 2, limits, current, margins and service alternatives.
* Later code is uncommitted by design. Exact copies of $S/flow.py, $S/capacity.py and scripts/verification/test_d01c1_capacity.py are in $X/snapshot at the same relative paths. Hashes are in snapshot.sha. Never stage these as part of checkpoint 1 or overwrite later changes. Keep private calculations, controlled documents and failed cases outside Git.

## 1B · C1 discrepancy and concurrency review

1A verified on work at c17439b1568648474d4d403073d8702a0ba4a0a5. Final R1 boundary is 1B. See [lane evidence](../engineering/reviews/D01-C1_C1_LANE_CONFLICT.md), [alternatives](../engineering/reviews/D01-C1_INTERFACE_CONCURRENCY.md) and [checkpoint results](../validation/D01C1_checkpoint1.json). Confirmed conflict in DG v1.81 Tables 7-1, 7-4 and 7-16. Quarantine the C1 assignment and its interaction with USB P1. Matched Linux source not retrieved (403). Close against written NVIDIA clarification and the correct production BSP. No production mapping.

Verified raw records through 14 contact positions and 26 Allegro/ODB++ pin-net witnesses. The full checkpoint suite passed 445 tests without skips (435 baseline and ten new). First isolated run lacked two local SQLite databases. After copying those unchanged into the private test checkout, both setup errors cleared. See $X/two/full.log, fixtures.sha and restored.log. No later checkpoint code was included. The SHA-256 digest of $X/cp1B.sha is 10c34f262a81a2b941ffd82c768d3c8fb0f5197c33ae22000ba50e9011c24595. The private report diagram and evidence ZIP are under $X/cp1B with SHA256SUMS. The original controlled PDFs and spreadsheets remain outside the ZIP and Git.

### Recheck checkpoint 1

From the checkout source /workspace/kicad10/activate. Use normal assertions. Run PYTHONPATH=scripts/verification python3 -m unittest test_d01c1_inventory test_d01c1_split test_d01c1_interfaces. To check manufacturer evidence use python3 scripts/verification/d01c1/trace_c1.py with a new private output filename. For a full suite use the controlled environment exports in scripts/power/README.md and run discovery on checkpoint 1 files with both database fixtures. Keep D01-B unchanged. Scope ends here.

### Exact next operation after separate checkpoint 2 authorization

1. Read the four D01-C1 reviews and inventory first. Stay on work. Verify the remote ancestry, the two cp1 manifests, snapshot.sha and the D01-B cp4.sha manifest from their respective directories. Keep $W/a, b, c and lead intact.
2. Compare the recovered flow.py against $X/snapshot/scripts/verification/d01c1/flow.py (e3a2f7e2e8e2be737121b54a7764a62aeb9ea0f25bd9a9679416d0b2c33cdca9). If absent, copy only the missing file from that snapshot. Independently inspect the diff against $W/b/v1/flow.py, the frozen inputs, checks and plans and confirm the storage label change preserves every numeric value. Never relabel the historical D01-B dataset.
3. Validate each hash in $W/b/v2/sealed.json and its recorded implementation before comparison. The existing comparison is provisional. If replay is needed, use a fresh parent created with mktemp -d and pass a nonexistent child as the destination to python3 "$S/flow.py" compare "$W/b/v2" /workspace/d01b/cp4/budget.csv "$parent/comparison". Review both roots, conservation, source planes, exported loads, storage and tolerances. Add the missing permanent flow regressions and checkpoint 2 review before integrating. Preserve the C1 hold in any interpretation. Do not consume source trials as ground truth.
4. Checkpoint 3 remains deferred. Preserve candidate sources, tests, the initial negative records and controls. No D01-C2 or subsequent task is authorized.

## R2 · Checkpoint 2 only

Use W=/workspace/d01c1, X=$W/r2, B=/workspace/d01b. Private assignment X/R2.txt. Stay on work. At entry b06e4869512d5f7b375527e77f4665f348a7700c matched origin. Rechecked the R1 snapshot, both R1 manifests, the three scripts, numerical and capacity seals, D01-B continuity and KiCad 10.0.9. Source study remains sealed and unintegrated. The exact 445 tests passed in X/base/tree with the two unchanged SQLite fixtures. Log SHA-256 ec90e47407fe48268cfbbf27b07141c82a0d2f8670e533b8332580d8d511614d.

### 2A · Interface validation

[Three defects](../engineering/reviews/D01-C1_INPUT_VALIDATION_DEFECTS.md) reproduced before repair. See X/qa, X/2A and 17 passing focused tests. X/2A.sha digest 93440971ddc9b2f5c2ae09de1fb867c1e76f65cb377e31181e47e8f8469ad490. Verify manifest paths from the corresponding commit. For each milestone X/<id>/staged.sha records committed path hashes and X/<id>/remote records the verified work tip. Compare X/pushes with git log --reverse --format=%H b06e486..work -- project-management/D01C1_RECOVERY.md.

Next reconcile both storage forecasts by complete keys. Preserve the original comparison. Also address the disabled imported inventory and split checks demonstrated in X/2A/opt_before.log during final quality review. No source study or hardware release.

### 2B · Storage reconciliation

2A verified on work at 3fcd7d0ed273c72d77f6f3dfaac9853f0b831da9. [Storage review](../engineering/reviews/D01-C1_STORAGE_RECONCILIATION.md) and forecast_lock.json bind both implementations and the historical evidence. All 24 changes were plane labels. All other forecast cells match exactly. 14 focused tests passed. Optimized replay matched normal output. X/2B.sha digest c35e3dcaca12dcfcc6a720127b39e8304301b0566e31ad7fe7c45390b9ddb7df.

Next use the locked forecasts and a fresh private reproduction to quantify disagreement, analytical roots and balances. Keep the pre-run challenge classification (X/qa/frozen.json SHA-256 3319807ebb876784f7c172c289280bee3c80378a46c8cb1af8c216f8a6bd48c7). Preserve the forecast tolerances of 1e-12 absolute plus 1e-12 relative. Do not touch later capacity research.

### 2C · Numerical qualification

2B verified on work at d6c8c85e169b87c8d485e679b65f98134fcf508d. [Numerical review and replay](../engineering/reviews/D01-C1_NUMERICAL_VERIFICATION.md). X/2C.sha digest 273637af303055b5bb459940a8fbc16d967150e2a385e9880dae87585c8d0794. Fresh freeze matched v2. All 57,384 numeric and 8,832 exact comparisons passed. 61 frozen challenges matched all five classifications. 40 focused tests normal and 33 applicable optimized tests passed. Normal and optimized output trees matched. Preserve X/roots, X/qa and X/2C. Next protect imported assertion checks, run final fresh regression, record decisions and stop at 2D.
