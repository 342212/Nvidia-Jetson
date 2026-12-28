# C02-SV · Original verifier observations

Baseline d1d1a337790e8afb215a5d7fc122393bff85b7c4, KiCad 10.0.9.
Commit 63ac684 fixed the [generator](../../scripts/verification/independent_qualification/corpus.py)
and [131 expectations](../../validation/C02SV_independent_manifest.json)
before invoking the verifier. These cases were authored from the public
contract and the requested failure classes. The prior session's C02-S work
was visible in conversation history. This is an independent corpus and
black-box trial by the same assistant, without a separate human reviewer.

## Frozen evidence

| Artifact | SHA-256 |
| --- | --- |
| Primary specification | `66578a4834dace7f5f99a1e0bbceb506a6d77e4df28af9998fcd55c2e1abe037` |
| [Original scores](../../validation/C02SV_baseline.csv) | `631e22fe09d1156f9713e460f2984eea0ebb536e4d9e3ed1f9458f1d825504a0` |
| [Original scale measurements](../../validation/C02SV_baseline.json) | `3d0f3698ecc70a827e7377507341ce9a581279fae6ac398d6349e7bc3727383e` |
| Supplemental grid specification | `b113f72a2efe15a4f7488a48fd3103cf4d3574f74a8e343ad25a2565e59724a9` |

All 165 pre-review tests passed after the historical replay and corrected
graph rebuild. The [controlled register](../../validation/C02SV_controlled_regressions.json)
identifies each of the 46 previously skipped tests and the restored inputs.

## Original performance

43/43 valid source cases accepted with exact coordinates and partitions.
59/64 invalid cases detected. Five missing diagnostics give a 7.8125%
false-negative rate. No source false positives. Source rules are measured
without ERC. Stale and deliberately mismatched exports require the combined
diagnostic. An unrelated nonzero exit cannot satisfy a challenge. Four
dependency holds were retained. Of 20 unsupported cases, 14 stopped and six
returned source success. None count as valid or invalid electrical cases.

128 loaded. Three malformed extensions failed both native commands with
exit 3. No native tool failure. All loaded primary cases raised at least
one endpoint_off_grid warning, including ten contrary to the forecast of
clean ERC. The original integer-mm layout was unsuitable for measuring
strict success. The primary results stand. In a separate experiment we
scaled 40 cases onto a 1.27 mm grid, fixed the strict decisions before
running those controls and kept all ERC checks active. All 25 acceptance
controls passed. Strict mode wrongly accepted four of 15 rejection controls.
See the [grid log](../../validation/C02SV_grid_before.txt).

## Defects to correct

| Priority | Frozen cases | Original observation |
| --- | --- | --- |
| P0 | P_driver_dnp, R_dnp_return | Unpopulated destination satisfies mandatory connectivity, including a series return. Strict grid success. |
| P0 | E_value | Independently rehashed XML with a different component value passes on grid. |
| P0 | G_duplicate | Reversed duplicate segments qualify even on grid. |
| P1 | R_junction_stub | Extra open branch escapes the dedicated strap check. Only ERC stops the grid run. |
| P2 | I_unplaced | Required unit omitted with source success. XML reports unit membership differences. |
| P2 | G_bare_pin, G_conflict | An interior pin merges incorrectly and competing names go unreported in source mode. |
| P2 | U_wire_field, U_lib_field, U_dynamic_power | Unknown nested fields and an interpolated supply pass source inspection. |
| P2 | H_distributed, H_common | One component timestamp in a cross-sheet XML projection is misreported as changed identity. The common pin also appears in two singleton nets. Preserve incomplete evidence. |

KiCad joined the two close contacts in T15, T16 and I_near despite distinct
10 nm coordinates. These are real disagreements with the physical oracle.
Keep exact endpoints and reject conflicting native evidence. The primary
strict checks already reject these cases. No electrical approval follows
from this trial.
