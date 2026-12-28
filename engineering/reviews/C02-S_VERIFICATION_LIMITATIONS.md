# C02-S · Boundaries and independent review

**Gate 8 remains FAIL.** The [C02-V assessment](../../validation/C02V_gate_assessment.csv)
and [existing blockers](../../validation/C02V_remaining_blockers.csv)
remain in force. See the [action register](../../validation/C02S_remaining_limitations.csv).
No actual module symbol, footprint, production wiring, PCB geometry or lane
assignment was created. Manufacturing, purchasing and hardware release
remain unauthorized.

## Where to stop

- Only the tested KiCad 10 revisions are accepted. Inheritance, alternate
  bodies, unsupported buses, interpolated labels, unknown electrical fields,
  ambiguous paths and implicit hidden supplies need review. The reader
  checks a supported subset of the grammar. It cannot establish semantics
  for every future nested field, variant or user extension.
- Sheet children must resolve beneath the root. Simple endpoint contact,
  junctions and names are modeled. Do not rely on unsplit branches,
  overlapping segments, untested interior contacts or conflicting aliases.
  Common pins share physical identity. Conflicting representations across
  units need manual inspection. Large designs have no performance qualification.
- Approved libraries and policy scope are supplied externally. Comparisons
  cover electrical signatures. They cannot approve graphics, footprints,
  manufacturer definitions or the authority of a baseline. Missing or
  edited libraries require fresh evidence.
- XML can collapse membership or omit physical connections. ERC UUID
  correlation can miss equivalent warnings on other objects. The native
  report exposes ignored checks and exclusions, with limited visibility
  into compiled defaults and other global settings. The pinned version,
  project fingerprint and isolated profile bound these experiments.
- Topology cannot establish resistor fit, voltage, sequence, actual return
  paths, internal continuity, firmware configuration, dynamic drive or
  compliance. JSON rules cover the specified terminals only. The C02-V
  adapter supplements the existing assignment and special-case checks.
  The controlled data suites remain outstanding on this machine.

## Recommended next assignment

Commission **independent qualification of the C02-S verifier**. Have a
separate reviewer author a blinded generic corpus with expected source
objects, physical net partitions and ERC behavior fixed in advance. Include
compound transformations, common pins on distinct sheets, negative offsets,
broken ports, controlled exclusions, changed child hashes and adversarial
XML omissions. Compare against KiCad 10.0.9 and inspect every unexplained
difference. Rerun the controlled regression suites when authorized snapshots
are available. Record separate pass, failure and unsupported counts. Any
gate change requires a separate decision. No follow-on task has started.
