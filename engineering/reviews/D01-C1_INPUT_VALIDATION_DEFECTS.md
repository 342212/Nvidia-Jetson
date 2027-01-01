# D01-C1 · Resource validation

## 2A · Three confirmed false acceptances

At b06e4869512d5f7b375527e77f4665f348a7700c all ten previous checkpoint tests passed but all three owner probes incorrectly returned count 3, UNRESOLVED_MAPPING and DENIED. They shared configuration 1, C4 x4, USB lanes 1 and 2 and one direct device except where changed.

| Case | Mutation | Failure mechanism | Corrected result |
|---|---|---|---|
| QA-01 | 2.5 ports with hub enabled | 2.5 ≥ 2 and fanout by hub passed | ValueError on ss_ports |
| QA-02 | Six ports, hub enabled, hypothetical, 2.5 devices and 2.5 downstream ports | 1 + 2.5 − 1 still equalled 2.5 | ValueError on devices. Fanout also checked independently. |
| QA-03 | Six ports with hub set to the string “False” | Nonempty string is truthy | ValueError on hub |

[Resource screen](../../scripts/verification/d01c1/interfaces.py) now requires exact integer types before checking ranges, supported modes, root widths, USB lanes and totals. Boolean flags must be booleans. Validate containers before unpacking, text against closed sets and evidence against the locked digest. Reject implicit conversions including integral floats. Preserve direct, zero-resource, switch, EP and alternate-root examples. C1 remains UNRESOLVED_MAPPING and hardware DENIED on **every** success.

[Permanent tests](../../scripts/verification/test_d01c1_resources.py) add seven methods. All 17 checkpoint tests pass, including the ten prior methods. All ten interface tests pass with python3 -OO. In the private r2/qa directory, replay repro.py with PYTHONPATH pointing to scripts/verification in each checkout.

| SHA-256 | Record |
|---|---|
| 5f34178af123869ea69342a23d359187ee52caea75cb075beccc1c6a7992ed37 | Original interfaces.py |
| 3d1f2d546d0ecbf8069399d8bbef06bfe228f1c92ad72fb6bc424d4c7eee7b16 | Corrected interfaces.py |
| c81bad1400d60d3d116932600cb5676b78bad5035d457bd9f9f393e7f13f8e24 | before.jsonl |
| d85779ad27c183d7ad4123a39e5d176b85106b9e59bbaf3c16f343c3760824e6 | after.jsonl |
