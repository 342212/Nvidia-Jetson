# C02-V · Connection contract and measured limits

[Evidence key](C02-V_ELECTRICAL_QUALIFICATION.md#scope-and-evidence) ·
[Policy schema](../../hardware/pinmux/electrical_policy/schema.sql) ·
[Checker](../../scripts/verification/check_connection_policy.py)

A physical obligation defines what a future approved circuit must satisfy.
Every production connection is denied in this revision. The structural
checker evaluates obligations even when release is denied, so the report
can distinguish wiring faults from missing evidence.

## Enforced invariants

- Require individual ground for all 245 returns and the matching supply
  for every one of 39 HV and 10 MV terminals. Separate direct returns from
  J62. A net containing only module terminals is insufficient. DS p49
  Table 7-2 gives HV 7/12/20 V and MV 4.75/5/5.25 V minimum/typical/maximum
  at the connector. Correct labels do not prove loaded voltage, capacity,
  sharing or startup sequence. D37 is optional and separate.
- **J62** is MOD_TEMP_SHDN_EN_N, also GND_009. PIN J395, matrix J63 and DG
  p7 specify ground through a zero-ohm resistor. DG p112 requires grounding
  across Orin variants. For auditability require exactly one other terminal
  on the strap net, a fitted two-terminal resistor, declared zero ohms,
  with its opposite end on GND with another node. Reject an open, wrong
  value, missing component, branch, wrong destination, DNP or direct ground.
  A direct short bypasses the specified element. The source establishes the
  required path, without specifying a separate electrical hazard for bypass.
  The rule does not prove physical population or identify PCB-level shorts.
- The 37 commercial exclusions must have no attached net, power, GPIO or
  restored role. L53 is commercial RSVD even though the Industrial row
  describes SYS_VIN_SV. Historical L41, L42, L44, L45, L47 and L59 labels
  remain available only as evidence. Reject Industrial variants and the SV
  rail. Preserve K40 and H40 ID behavior separately.
- **A3 PRSNT0 and L63 PRSNT1** are internally tied. No active direction or
  internal resistance is inferred. DG p17 Table 5-1 and p26 Fig. 5-7 note 2
  describe an optional installation check. The reference uses carrier GND
  on A3 and the button return on L63. The structural fixture allows unused
  ends or tests that reference pattern. Reject partial use, shared external
  nets bypassing the loop, supply conflicts and active drive. Other sensing
  schemes require separate review. The switch's further circuit, debounce
  and safety behavior cannot be inferred from two passive terminals.
- Block the six critical positions and independently prohibit L55 high drive.
  Protect the 55 displaced MUX AS choices on 48 CSI (309–356) and seven
  USB2 (370–376) positions even where the candidate type is preliminary.
  MUX AS is never a selected function. No protocol, boot mode, alternate
  function, carrier net or firmware release follows from a type recommendation.
  Detailed conditions appear in the [type review](C02-V_PIN_TYPE_DECISIONS.md).

## Measured ERC behavior

The [probe](../../scripts/verification/probe_electrical_erc.py) created
disposable one-pin generic parts and new empty project configurations
outside the repository. KiCad CLI 10.0.9 ran `sch erc --format json
--severity-all --exit-code-violations` and exported `kicadxml` for each.
There were no project severity overrides or exclusions. The CLI reported
four default ignored checks for single global labels, four-way junctions,
SPICE model issues and footprint filters. The full
[experiment record](../../validation/C02V_erc_experiments.json) includes
the exact profile, severities, descriptions, exit codes and export sizes.

The 91 cases comprise 66 unordered combinations with replacement of all 11
types, 11 singletons, 11 marked singletons and three additional graphs.
33 had no reported violation. The other 58 produced **48 errors and 29
warnings**. Exit 5 denotes detected violations, not an experiment failure.

| Generic case | Observed behavior |
| --- | --- |
| Input alone / input to input | Unconnected plus undriven errors alone. Undriven error together. |
| Output to input / output to output | Clean / pin conflict error |
| Bidirectional pair / output to bidirectional | Both clean |
| Tri-state pair / output to tri-state | Clean / pin conflict warning |
| Passive to input / passive to passive | Both clean, despite no guaranteed active driver |
| Power input to output, passive or power input | Power input undriven error in each |
| Power output to power input | Clean |
| Two open collectors / two open emitters | Both clean, with no bias check |
| Open collector plus input / two open collectors plus input | Undriven input error in both |
| Output to open collector or open emitter | Pin conflict error |
| Output to unspecified | Pin conflict warning |
| No-connect type alone / no-connect type wired to output | Clean / NC connection warning and unconnected output error |
| No-connect type wired to another NC type | Two NC connection warnings and one dangling-wire error |
| All marked singleton types, including power input | Clean |
| Marker on an input-output wire | NC connection warning |

The **pin type** is a library declaration. A **marker** expresses intent at
one schematic position. Adding a marker can silence an unconnected or
undriven check on a required pin. It cannot establish permission to leave
that pin open. Do not rely on marker counts as proof of compliance.

The initial XML check expected a wired NC to form one exported net.
The real export split the output and NC into two singleton nets. The probe
now requires the actual NC warning, checks every node and records net sizes.
An XML-only review could misread this fault as a valid open. Require source
wire and marker inspection together with the matching full ERC report.
A clean report with exclusions, changed rules or different provenance is
insufficient. The checker cannot authenticate report provenance or detect
every suppression. Those controls still require independent verification.

## Negative controls and limits

The [fixture sweep](../../validation/C02V_policy_tests.json) recorded 728
matches to the expected behavior. It checks the intended error code for
each of 427 injected violations, 299 structural positives and two evidence
gaps. All 37 exclusions, six aliases, 55 quarantines, six blocks and 294
direct terminals were exercised individually. The J62 tests include both
resistor orientations and floating, missing, bypassed, loaded, wrong-value,
wrong-destination and unpopulated cases. Missing evidence is distinguished
from a forbidden assignment. Additional policy mutations run in unittest.

Structural checks use explicit domain names, the declared component class
and direct graph adjacency. They cannot verify a real supply source, analog
behavior, rail aliases, indirect paths through arbitrary devices, internal
buffer configuration, a DNP override, a power sequence or the manufactured
assembly. Never use power flags, passive substitutions or suppressed checks
to obtain approval. Without a production netlist the result is
`INSUFFICIENT_EVIDENCE`. This revision cannot report a production pass.
