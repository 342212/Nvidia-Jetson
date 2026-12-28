# C02-G · Independent containment review

**PASS within C02-G.1. Electrical release denied.** The
[checker](../../scripts/verification/check_preview_containment.py) does
not import the generator. Its trusted inputs are the committed
[allowlist](../architecture/preview/allowlist.json), reviewed synthetic
manifest and production baseline. It reads both native trees and checks
independently calculated endpoints and object identities. It rejects
unknown constructs. A failed rule reports the file, object, applicable
unit and pin. A missing check cannot qualify.

## Reconciled evidence

* [29 checks](../../validation/C02G_containment_results.json) passed.
  The library and cache have only ordinary, individually numbered visible
  pins. Locked unit definitions match all 30 placements, root paths and
  pin UUIDs. Hidden metadata fields have no electrical function. Alternate,
  inherited, implicit power and common pins are outside the grammar.
* Each pin tip lies alone on a grid point. No wire, marker, bus, label,
  junction, power object or electrical port exists. Strict C02-S found
  699 unattached pins and no discrepancies. XML independently reports one
  ZP1, 30 unit UUIDs, the expected pin set per unit and 699 singleton nets.
  All 699 permissions are denied, including the 420 synthetic candidates.
* The [capture and reconciliation code](../../scripts/verification/preview_evidence.py)
  uses default ERC rules, no changes to severity, no no-connect markers
  and no exclusions. The [ledger](../../validation/C02G_erc_dispositions.csv)
  maps each of the 856 errors to its exact UUID, pin, type, location and
  unit. All 699 pins are unconnected and 157 inputs also lack drive.
  KiCad returned 5. General ERC **failed**. Strict C02-S retained exit 1
  and REVIEW_REQUIRED with zero additional findings. The ERC rule PASS
  records complete diagnostic reconciliation only. The original JSON
  remains in the kit at `evidence/erc.json`.
* Each unit shows ENGINEERING PREVIEW, ELECTRICALLY UNQUALIFIED,
  DO NOT CONNECT and NOT FOR MANUFACTURING. Restricted slots have a
  distinct boxed label. The synthetic status distribution is invented.
  It carries no real-module classification.

## Export and write boundaries

Both definitions and every instance require `in_bom no`, `on_board no`
and `exclude_from_sim yes`. DNP stays false to keep the artwork visible.
No footprint, filters, pads, board, release fields, purchasing data or
manufacturing objects are allowed. XML confirms both board and BOM
exclusions, and the native default BOM contains only its header. XML
still exposes ZP1 for inspection. No transfer to PCB, simulator execution
or manufacturing output was attempted.

Generation requires a fresh private directory, validated resolved path,
exclusive creation and no symlink following. The checker rejects extra
files, symlinks and hard-linked inputs. The packaging step requires both
builds, evidence hashes, strict checks and a clean production guard.
The production guard inspects tables and the native tree including local
libraries against the frozen hash, omitting local .kicad_prl state.
M27 tested registration only on a disposable copy. A legitimate production
change also requires independent baseline review.

Run the guard before trusting project exports. There is no global editor,
CI or external tool interception. The checked workflow assumes trusted
code and capture, a private filesystem without concurrent changes and the
specified CLI. Digests detect drift. They cannot authenticate an entirely
replaced evidence set. Manual copying, flag removal, custom exporters or
bypassing the guard can defeat the boundary. No manufacturing approval
follows from containment.

## Negative controls

The [expected rules](../architecture/preview/mutations.json) were committed
before the generator and checker. The [runner](../../scripts/verification/qualify_preview_mutations.py)
edits disposable copies. Both clean builds were accepted. All
[48 mutations](../../validation/C02G_mutation_results.csv) were rejected
under their named rules. No false positives in 2 controls, no false negatives
in 48 mutations and no indeterminate decisions. The controls share identical
content, so these counts cannot estimate error rates for other designs.

A development run rejected all changes but reported a different first
rule for M06, M07 and M42. Hidden and stacked pin diagnostics and new
destination preflight were corrected without changing the expectations.
The final replay matched the saved results byte for byte.

KiCad loaded 32 of 37 changed native targets. Five library probes exited
2 (M21, M32, M36, M38, M39). These are failed exports. The unknown field
and future version (M32, M36) are explicit unsupported syntax probes.
Inheritance and alternate bodies are also outside the contract regardless
of CLI acceptance. Eleven path, configuration, evidence or inventory cases
did not run a native probe. An individual load says nothing about the
validity of the complete edited project.
