# A06-V · Module symbol readiness

The reviewed object is one **installed commercial module**. A bare passive connector
would hide sources, sinks and control roles. The permitted next step is a paper
organization and verification plan. No KiCad symbol, footprint or connection is approved.

## Acceptance gates

| Gate | Decision | Boundary |
| --- | --- | --- |
| 1 · Physical contact inventory | PASS | Published population and unique IDs only. No physical measurement. |
| 2 · Module signal mapping | PASS | Preserve four annotations and both current and original names. |
| 3 · Variant separation | PASS_WITH_RESTRICTIONS | Commercial JAO only. L53 open. No SKU/FAB or full Industrial database acceptance. |
| 4 · Differential identification | PASS_WITH_RESTRICTIONS | Membership and polarity only. Hold both E26/E27 legs. No mode, remap or inversion. |
| 5 · Electrical classifications | FAIL | Six blocks, 40 recommended changes and 178 further reviews prevent type acceptance. |
| 6 · Power and ground | PASS_WITH_RESTRICTIONS | Roster only. Enforce J62, isolate optional D37, no rating or sequence approval. |
| 7 · Preliminary architecture | PASS_WITH_RESTRICTIONS | Visible holds, grouping and tests can be planned independently of mating geometry. |
| 8 · Native symbol generation | FAIL | No release of the current candidate set. Require reviewed type, exclusion and hold policies and a separate assignment. |
| 9 · Connector footprint | INSUFFICIENT_EVIDENCE | Obtain supported mating part, manufacturer drawings, view transform and reference alignment. |
| 10 · Electrical implementation | FAIL | Close the applicable power, direction, role, traceability and production-variant holds first. |

## Candidate dispositions

All 699 contacts were scored individually. The [export](../../validation/A06V_pin_type_review.csv)
splits the rows further by reason. Acceptance is limited to a preliminary behavior model.

| A06-C candidate | Total | Accept | Change | Review | Block |
| --- | ---: | ---: | ---: | ---: | ---: |
| power_in | 295 | 294 | 0 | 1 | 0 |
| bidirectional | 149 | 8 | 0 | 141 | 0 |
| input | 119 | 106 | 0 | 12 | 1 |
| output | 88 | 67 | 0 | 21 | 0 |
| open_collector | 1 | 0 | 0 | 1 | 0 |
| unspecified | 47 | 0 | 40 | 2 | 5 |
| **Total** | **699** | **475** | **40** | **178** | **6** |

- **Change 37 ordinary commercial reserved positions** to visible KiCad no-connect
  pins for this variant under PIN D31 and DG p7. Check that the generator and
  netlist prohibit attachment. Preserve the reason and the original designation.
  Reserved denotes allocation status, NC a connection rule, DNU a prohibition and
  MUST_CONNECT a positive obligation. Never translate every RSVD automatically.
- **Change J62** to a visible passive strap terminal with an explicit MUST_CONNECT
  rule. Require a separately verified zero-ohm path to ground. **Change A3 and
  L63** to visible passive terminals of one internal continuity link. Test for
  incompatible externally driven nets across that link. These three passive
  recommendations describe physical topology. No ERC warning is waived.
- **Hold E26, E27, A61, J60, L52 and L55.** L55 input alone cannot express
  module fault assertion. The first five remain visible unresolved records.
  See [critical findings](A06-V_CRITICAL_FINDINGS.md).
- **Review** both ID terminals, D37, unused clock positions, reset and power controls,
  straps, GPIO-capable pads, AUX/DDC and multiplexed roles. K40 is internally
  unconnected and H40 is tied to ground. Preserve their ID function. An internal
  open can still be a sensing position. For L56 a sink-only open-collector
  analogue suits the alert role, pending review of the GPIO alternate and pulls.
- A fixed input or output models direction only. Bidirectional suits the USB2 data
  pairs here. A generic bidirectional pin can mask driver conflicts after a role
  is selected. A true tri-state type needs explicit output-enable evidence.
  Open emitter requires a sourcing-only stage. No such role or exported power
  source was established. L62 is an enable with a pull-up, never a power output.
  Unspecified is a tracked hold only. Neither a hidden pin nor a passive
  substitution is an acceptable way to silence ERC.

## Recommendations for a separately assigned C02-A

1. Plan one logical reference with non-interchangeable functional units and one
   eventual physical association. Keep separate visible HV/MV and optional backup
   functions, ground banks, sequencing and supervisory controls, reserved/ID and
   strap exceptions. Organize high-speed units by physical resource with adjacent
   positive and negative pins, one pair label and mode annotations. Keep clocks
   and companion controls discoverable. Group remaining audio, GPIO, buses and
   debug by module function.
2. Preserve every exact connector ID including skipped I. Do not stack pins,
   create aliases as extra pins, hide supplies or duplicate shared contacts across
   units. Use one ownership list and compare its unique IDs, pair sides, exclusions
   and complete coverage with the independent local model.
3. Display unresolved entries in an explicit hold schedule with finding IDs.
   Fail future generation or release on unreviewed mappings. Require separate
   checks for power drive, every return, strap state, no-net exclusions, pull rails,
   off-state current paths, differential direction and mode sharing. ERC alone
   cannot verify these. Never add a power flag without a demonstrated source.
4. Associate a future verified carrier connector footprint once, only after
   manufacturer and reference-layout checks. No dimensions, coordinates or
   mirrored transformations are approved here. Track alignment separately from
   the schematic ID contract.
