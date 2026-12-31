# D01-A | Preliminary power architecture

**Commercial AGX Orin 64GB only. Gate 8 FAIL · Gate 9 HOLD.** No electrical or mechanical implementation. This owner-authorized Phase D investigation starts from C04-B3 and leaves the A05 source, production SKU and gate dependencies open. No regulator, connector, PCB net or adapter value is selected.

## Operating contract

[Module table](MODULE_POWER_REQUIREMENTS.csv) is a generated projection of [A05-R2 limits](../requirements/A05R2_ELECTRICAL_LIMITS.csv), joined by EL number with A06-P REQ-PWR-0001…0008 and 0012…0015. REQ-PWR-0201…0205 cover rail use, backup and service isolation. Verify at the actual module connector against its local return, including drop, ripple, load steps and ground movement. Measure the nearest and farthest lands. Do not allocate full tolerance to the regulator.

| NVIDIA DS-10662-001 v1.81 | Application |
|---|---|
| §3.1 p17 and Table 7-2 p49, EL012–013 | Maintain HV 7/12/20 and MV 4.75/5/5.25 V min/typ/max in operation. Nominal MV has just 250 mV each side for the **entire** error budget. HV typical does not choose the external source. |
| EL015, DG-10653-001 v1.81 Table 5-1 p16 | D37 optional RTC input only, 1.85/3.3/5.5 V. No rechargeable cell, charging output or supercapacitor. Verify end-of-life voltage, leakage and diode loss. |
| Table 7-1 p48 EL001/002/004 | HV −0.5…22.5, MV −0.5…6.0, RTC −0.3…5.5 V are stress limits. No implied excursion allowance. |
| EL005/006/008 | 5.4 A at 20 V, 6 A at 5 V and printed −0.3…50 µA for D37 are stress entries. No normal or pulse sizing, autonomy or simultaneous sum. |
| EL003/007 plus EL014 | Industrial SV excluded. L53 stays unconnected even though A05 shows a link. |
| EL009/010/011 | Powered VM open-drain driver −0.5 to VDD+0.5 V, DD open-drain pad −0.5 to 3.63 V, TTP −25 to 80 °C. Stress screens only. No cold-IO or thermal margin inferred. |

**Conflicting collateral.** DG attachment Schematic Checklist Power rows 11,14,16 report HV 9–19, backup 1.65–5.5 and reference VCC_SRC 7–19 V. Pin Descriptions L368 says 1.8–5.5 V. DS revision history p2, DS §3.1 and Table 7-2 agree with DG Table 5-1 on 1.85 V minimum. Use those controlled module limits pending confirmation. The checklist also places standby generation on a generic main rail. See [actual upstream gate split](REFERENCE_POWER.md). The A05 supervisor's 100 kΩ/47 kΩ divider differs from the 100 kΩ/51 kΩ example in DG Fig 5-12. Neither is an approved trip target.

## Power path and control boundaries

[Domain register](POWER_DOMAIN_REGISTER.csv) is the graph. Source is an energy parent. Requires lists additional startup prerequisites. MODULE is an authorization milestone spanning both inputs and carries no independent load. BUS, IO and PROTECT are functional boundaries. Never add their downstream demand a second time. EXT and independent RTC are roots. Resolve physical conversion, load allocation, states and losses before budgeting. No TBD entry sets a rail voltage. SUB identifiers join [the schematic registry](../requirements/database/subsystem_registry.csv) including exact files. PROJECT_TARGET and OPTIONAL remain unapproved. States indicate relevant windows including discharge, not guaranteed continuous operation. SC7 wake branches need separate qualification.

1. Qualify one source and bound plug-in energy, polarity, surge, UV/OV, fault clearing, EMI and cable losses. Separate external connector protection from the module-facing path. **DG §5.2 p24 says an input eFuse/current limiter on the module rail must not limit reverse current.** Prove the energy return or absorption path, upstream isolation and bus voltage under regeneration and removal. A simple series blocker at the module is unsuitable.
2. Retain autonomous supervision and source sensing upstream of switched loads. For a PD candidate, supply negotiation logic under pre-contract constraints and interlock admission to the protected bus. No unnegotiated full load or simultaneous source/sink on one port.
3. Qualify MV and HV at the connector before authorizing the module. Hold switched interfaces isolated during ramp and removal. Cooling may need a separate fail-safe override. No wake exception is approved. Preserve the option for external reset hold. Avoid dependence of an upstream enable on its own downstream PG.
4. Measure deassertion and discharge independently per branch. For an isolated ideal capacitor with passive bleed, t = RC ln(Vstart/Vend). Size only after residual target, tolerances and actual C are known. Check pulse energy and idle drain. Backfeed or regulator sourcing invalidates that expression. For input loss, a first energy screen is ½ C(Vstart²−Vend²) ≥ integral of upstream power through teardown, including supervision and losses. Verify ESR, voltage headroom, temperature and source-sink behavior before choosing capacitance.

## Connector distribution

Join the DG pin list pp16–18 and A06-V independent reconstruction to the C02 policy. All 699 denied, 279 isolated, 55 quarantined, 38 commercial reserved. HV 39, MV 10, D37 one, GND 245. J62 remains a separate 0 Ω grounding obligation under DG ch19 p112 and the revision correction. No direct short or added return credit. See [the B2 model](../reviews/C04-B2_ELECTRICAL_CONTACT_ANALYSIS.md).

Molex Mirror Mezz 2028280001 PS 000 A2 §§4.2–4.3 and §5 items 1 and 5 specify 0.75 A/pin on 1 oz and 1.2 A/pin on 2 oz under test conditions. The 1 oz test loads six adjacent outer GGSSGG terminals and measures the middle pair, 30 °C rise limit. The 2 oz conditions need separate confirmation. Initial LLCR ≤30 mΩ under ≤20 mV and 100 mA excitation. A 10 mΩ **change** in applicable sequences is distinct. A combined 40 mΩ sensitivity is neither a guaranteed operating value nor a second series element.

At EL006 only, 10 participating pins and one at 1.25 times mean yield 0.75 A, with 5.25/9 A on each other site. At 40 mΩ this gives 30 mV and 22.5 mW on the hot contact, 145 mW total forward loss. With eight participating the peak becomes 0.9375 A. No capacity multiplication. The sharing example prescribes currents and neglects coupled path resistances. Return participation is unknown. The separate 1 A return fixture only shows sensitivity. Require a distributed contact/plane/via/return model, low-resistance measurements, current mapping, simultaneous load temperature rise, transient drop, aging, contamination and thermal gradient checks with the installed mate.

## Calculation boundary

Run scripts/power/examples.py with O set to a fresh private output directory. flow.py evaluates a directed graph in reverse topological order per state with an explicit input selector. Bounds use exact rational interval arithmetic for nonnegative values. Supply inputs, passives and load voltages are explicit. Missing values propagate. Excluded states remove loads. Never combine state totals. Verify operating facts against reviewed provenance before supplying the verified dictionary. A label alone cannot establish evidence.

For the synthetic 4.9 V, 1 A load behind 100 mΩ, drop is 0.1 V and wire loss 0.1 W. The 5 W stage needs 5/η W plus a separate 0.1 W bias at 10 V and 10 mA. At 80–90% that is 5.656…6.35 W rounded. The 2 ms, 1 A pulse at 5 V adds 10 mJ. The independent 100 µF, 5 V start stores 1.25 mJ. Charge energy divided by time gives average stored power only. Neither example predicts inrush peaks. Series elements check receiving voltage plus IR against the upstream envelope. Mismatches withhold the upstream result. For constant-power loads solve actual loaded voltages independently. Model shared resistances once and include both cable and return. No approved total is available.
