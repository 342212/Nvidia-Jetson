# C04-B2 recovery · work · Gate 9 HOLD

Only C04-B2 authorized. Remote main 920bfa39785fd1c1f7422fc35e91605b117cff75
incorporated C04-B1 through owner PR 14. No edits to main or production.
Private root /workspace/c04b2 retains input, uploads.sha, evidence,
pages, checkpoint manifests and pushes (verified origin/work SHAs).
Use git log --reverse --oneline b9dc8e5..origin/work to locate milestones.

## 1 · Product specification

Verified four files and 23 retained C04-B1 inputs, original archives and
KiCad 10.0.9. Six pages extracted and visually checked. source.py validated
the PS, 75 ledger records and links. Currency and assembly identity open.
Next check per-contact loading, then force and CAD, then delivery.
Private step1.sha digest 34f2047e37e19b9a1d4da07cbfa109c0f735899b7ee3388f2d573c92b90ff601. Verified parent b9dc8e532c7516481fe0d450aaad92ecde27f746.

## 2 · Electrical comparison

electrical.py checked 699 denied sites and C02-V restrictions and generated
inventory.json plus 1056 static cases. No aggregate capacity inferred.
DS Table 7-1 comparisons are stresses. 16 tests passed. Next bound force
and support, inventory accessible supplier models and close evidence.
Private step2.sha digest d71d4683bdf422e6c409a2e261edf16e6c9bd7262a7ca140015c0529bc74b59b. Verified parent 320b73e8e892339b2fa8e49acff53ecc0503350d.

## 3 · Mechanical limits, CAD and support

native_load.py compared B-frame load locations with KiCad. mechanical.py
verified the support failure and produced 36 force cases. catalog.py
checked ten archives. The Molex CONNECT request was blocked by policy.
No authentic manufacturer CAD available. All 31 C04-B2 tests passed.
Next run all regressions, review PDFs, check ZIP and finalize decisions.
Private step3.sha digest 12dfd3213a3db9ad4c9a3bee64343d4ebfea877d6aaff801237f1d084f295ce9. Verified parent 6be981d59d0e3a4da9d23c0de3bcc2c6d65f47a2.

## 4 · Delivery and acceptance

[Replay](../scripts/verification/c04b2/README.md) independently regenerated
all 12 payloads with identical hashes. 285 passed, zero failed, skipped
or unavailable repository tests. 10 positive and 21 negative C04-B2 test
methods. Production guards passed. 1092 CSV cases independently checked,
10 report pages and 2 unsent inquiry pages visually reviewed. External
ORION-X64-C04B2-Evidence.zip SHA-256
74042b9ff2e32d9aae6dad3361e1bf4249deef7523406a8086e77455b9773f0b.
The private SHA256SUMS covers the ZIP and four separate deliverables.

The [13 decisions](../validation/C04B2_acceptance_matrix.csv) preserve
Gate 9 HOLD. [Prior evidence group 3](../validation/C04B2_remaining_evidence.csv)
is partially resolved, all others remain open. No supplier CAD registration,
physical test, human approval or external communication. Stop before C04-B3.
The task register references checkpoint 3. Obtain the delivery SHA with
`git log -1 --format=%H --grep='^docs(C04-B2): record qualification decisions' origin/work`.
Private step4.sha digest 8e89a894b74bda174758fdf5f4d0436f9e69214ef1d64ff7ac691f08e47286f6. Verified parent 4c1a9d3f37d41a29e0953a5d614288146063c2f5.
