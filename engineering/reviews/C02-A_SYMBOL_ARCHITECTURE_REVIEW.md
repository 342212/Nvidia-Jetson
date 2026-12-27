# C02-A · Preliminary symbol architecture review

**VERIFIED for organization and graphical planning only** · ORION-X64 REV-A ·
commercial Jetson AGX Orin 64GB · work · KiCad 10.0.9

The [hybrid plan](../architecture/symbol/C02A_SELECTED_ARCHITECTURE.md)
conserves the A06-V physical inventory and retains every electrical hold.
[Gate 7](A06-V_SYMBOL_READINESS.md) still permits planning under restrictions.
**Gate 8 fails.** No release, electrical connection, pin-type adoption, PCB work,
ordering or manufacturing authorization follows from this review.

## Recovery ledger

Baseline `eba0ca4aa95408035fe2805ee3736e3d5b791d86`. The interrupted work
was present. Before further edits, a private path-preserving backup was
checked against an 80-file SHA-256 manifest and a separate input manifest.
The original private output directory was retained. No lost implementation
required reconstruction. The middle column describes the state at recovery.

| Deliverable | Recovery class | Completion evidence |
| --- | --- | --- |
| SQL schema, generator and independent structural validator | RECOVERED_AND_VERIFIED | First checkpoint `bdb7e0b` preserved five source files including both renderers. Rechecked the stored plan against the independent snapshot. |
| Unit register, interfaces, ownership, pair mapping, dimensions, sheet mapping, exceptions and review schedule | RECOVERED_AND_VERIFIED | Checked all eight CSVs and SQLite tables against JSON. The final ownership plan has the same SHA-256 as the interrupted one. |
| Architecture comparison and selection | PARTIALLY_IMPLEMENTED | Retained the calculated alternatives and grouping. Added the [rationale](../architecture/symbol/C02A_ARCHITECTURE_COMPARISON.md) and unit inventory. |
| Graphical standard and sheet integration | PARTIALLY_IMPLEMENTED | Reconciled the geometry, [spacing](../architecture/symbol/C02A_GRAPHICAL_STANDARD.md) and [page fit](../architecture/symbol/C02A_SHEET_INTEGRATION.md). |
| Interactive viewer and both vector PDFs | RECOVERED_NEEDS_VALIDATION | Corrected SVG anchoring and added source keys to detailed PDF pages. Visual checkpoint `0b8b713`. |
| Aggregate exports and publication | PARTIALLY_IMPLEMENTED | Rechecked the five C02A reports and published only summaries and empty controlled schemas. |
| Browser tests and visual inspection record | MISSING | Added Chromium exercise, vector inspection, raster comparisons and [browser evidence](../../validation/C02A_browser_validation.json). Screenshots remain private. |
| Automated C02-A suite | MISSING | Added 37 tests. Checkpoint `5cc4df1` covers controlled regressions and byte regeneration. |
| Rebuild guide, review, status and tracking | MISSING | Added the [guide](../architecture/symbol/README.md), this review and project handoff. |
| Native component implementation | BLOCKED | Outside C02-A. All A06-V decisions remain in force. |

## Independent checks

1. Verified NVIDIA DG-10653-001 and DS-10662-001 revision 1.81, embedded
   module pin descriptions 1.5 and pinmux template 2.2 against
   [source hashes](../../validation/A06V_review_summary.json). The independent
   replay matches the earlier private results and all five replay summaries.
   Verified the isolated CLI, bindings (10.0.9+1), symbols and footprints.
   The installed multi-unit example confirmed the Z to AA transition.
2. The [validator](../../scripts/verification/validate_symbol_architecture.py)
   reads A06-C and A06-P in read-only mode, checks pinned A06-V fields,
   links and baseline, and independently checks the proposed geometry.
   Set equality plus unique keys gives [699 of 699](../../validation/C02A_contact_conservation.csv)
   with no missing, unexpected, duplicate, hidden or stacked contacts.
   It found 39 HV, 10 MV, one backup and 245 literal grounds. Every one of
   93 pairs has one owner and adjacent P then N at 2.54 mm. No permission
   or selected protocol exists.
3. [Review totals](../../validation/C02A_restriction_summary.csv) remain
   475 preliminary, 40 changes, 178 reviews and six blocked. The 224
   non-accepted rows plus 55 quarantines yield 279 distinct isolated
   contacts. All [22 findings](../../validation/A06V_findings.csv) remain
   linked. A06-V evidence and the electrical candidates are unchanged.
4. The 30 envelopes use **20 distinct target sheets**. The earlier
   estimate of 21 was incorrect. No new sheet is necessary for the proposed
   bodies. The A07-P checker confirms 50 pages, eight groups, 41 subsystems,
   no electrical content and an empty board. The native files match baseline.
5. The 91 existing tests and 37 [architecture tests](../../scripts/verification/test_symbol_architecture.py)
   passed with controlled inputs enabled. The first split-pair fixture
   changed only ownership, so the hold check rejected it before the pair
   check ran. The corrected fixture moves the hold with the pin and triggers
   the intended pair rejection. Other negative fixtures cover identity,
   polarity, power, exclusions, dispositions, source loss, quarantine,
   assignments, grid, overlap and page limits. Two fresh temporary builds
   matched byte for byte, including SQLite, HTML and PDFs. The controlled
   JSON digest is in [the architecture report](../../validation/C02A_architecture.json).

## Visual acceptance

- Chromium 156 exercised the summary, wrong-file rejection, SHA-matched file
  loader and local embedded edition. Managed Chromium blocked direct `file:`
  navigation. Playwright fulfilled the two loopback URLs from disk in memory.
  No server, outside requests, JavaScript errors or uploads were involved.
  Direct file opening under that policy remains unverified.
- The original SVG centered labels over pin numbers. Corrected the left and
  right anchors and retained zoom on in-unit selection. Inspected all 30
  units, 699 SVG labels, numbers and status markers, sheet annotations,
  search by position and signal, E26/E27 highlighting, source and finding
  details, functional and restriction filters, ground navigation, zoom,
  pan and fit. Checked layouts at 1440, 960 and 390 pixels.
- [Vector checks](../../validation/C02A_visual_validation.json) covered all
  seven public pages and all 37 controlled pages including 30 unit drawings.
  Checked pagination, title blocks, warnings, per-unit source keys, body
  limits, text bounds, full names and numbers, 699 individual markers,
  279 isolated positions including six blocks and 93 pair brackets. No
  clipped labels or label collisions were detected. Inspected raster proofs
  of every page and matched the common seven pages pixel for pixel.
  The previews use planning fonts. No native font or annotation clearance
  claim is made.

## Remaining release conditions

Gate 5 and Gate 8 require an independently reviewed electrical type and
exclusion policy. Resolve or explicitly disposition the 40 proposed changes,
178 review items and six blocks. This includes visible no-connect enforcement
for the 37 commercial exclusions, the separate J62 path obligation and
internal A3/L63 loop checks. Preserve D37 limits and the E26/E27, A61, J60,
L52 and L55 holds pending source clarification. Define fail-closed generation
and regression checks for unresolved types, unused clocks, straps, quarantine,
configured modes, power states and alternate functions. Require separate
authorization before any native generation.

Gate 9 separately lacks mating drawings, supported part and orientation
evidence. Gate 10 still requires variant and FAB applicability, qualified
BSP/pinmux evidence, management-link corrections, SPI clarification, pull
and DC limits, drive and sequence verification and the applicable independent
reviews. See [critical findings](A06-V_CRITICAL_FINDINGS.md). No new ERC,
DRC, simulation or physical test was performed. The next recommended
assignment is an independent review of pin-type proposals, exclusions
and enforceable holds. No follow-on work has started.
