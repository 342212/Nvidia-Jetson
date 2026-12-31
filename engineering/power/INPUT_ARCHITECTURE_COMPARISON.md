# Input alternatives | D01-A

**Recommend A as the starting study only** if a single managed adapter, controlled cable, no mandatory PD sink, no hot handover and no industrial surge profile are acceptable. It limits the number of unconfirmed operating modes. Its disadvantages are dependence on the approved supply and possible conversion or transient problems at the connector. No adapter voltage, connector, power rating or part is selected.

Compare at the same required downstream demand P(t), same connector windows and environmental corners. For branch j with conversion efficiency ηj excluding separate bias Qj, upstream demand is Pj/ηj + Qj. Sum simultaneously enabled branches only. At each input, solve cable and switch drop under load, add I²R once, and check the source's minimum available voltage, peak-duration curve and stored energy during faults. Heat equals conversion loss plus bias plus series dissipation. Post-protection HV bypass is conditional on staying inside 7–20 V at all corners including cable loss, overshoot and returned energy. MV regulation is required independently. No assigned efficiency or numeric peak is available.

| Criterion | A · Regulated DC | B · Industrial range | C · USB-C PD sink | D · Multiple sources |
|---|---|---|---|---|
| Demand and peak | Adapter overload envelope must cover steps | Check maximum current at low line | Contract, cable and source must cover peak or validated buffer | Each admitted source covers its own load set. No power addition |
| Conversion and heat | Possible protected HV path, otherwise regulate | Preregulation if range crosses limits. Low-line conduction and switching heat | Regulate negotiated range if needed. Bias and path loss | Per-port conversion or qualified common stage. Selector heat |
| Protection | Plug surge, reverse insertion, UV, OV and controlled charge | Add surge, sustained faults, insulation and wiring exposure | Gate bulk draw, CC, discharge, ESD and partner backdrive | Cross-feed prevention plus return-energy management per port |
| Startup and stop | Qualify before enabling, detect loss early | Hysteresis and ride-through across dips | Bootstrap before contract, shed load on renegotiation, reject default-power boot | Prioritize, validate handover gap, safe off on last loss |
| Availability | Qualify source and cable together | High-stress parts need sourcing review | Controller, firmware and cable ecosystem | Multiple supply chains and selector evidence |
| Area and cost | Likely smallest if bypass qualifies | Magnetics and filters increase both | Control, firmware and compliance add effort | Separate paths, arbitration and test add effort |
| EMC and reliability | Cable ingress and single point of failure | Wide-line converter spectra, surge and thermal cycling | PD detach/reset, cable emissions and partner behavior | Loop currents, transfer transients, common-cause failure |
| Verification and growth | Single qualification matrix. Scale with adapter | Test all line corners. Broad deployment | Partner matrix and protocol certification. Expansion capped by contracts | Largest fault matrix. Redundancy only if failover verified |

DG-10653-001 v1.81 pp24–25 requires exact latest P3737 circuitry and vendor firmware arrangements for a design following the specified PD or button-controller solution. A05 status as latest is unconfirmed. The module-facing reverse-current constraint applies to all four options.

## Minimum owner decisions for D01-B

1. Define the allowed source family or families, input and cable environment, upstream power ceiling, hot transfer and ride-through policy. An exact component is unnecessary.
2. Fix the commercial assembly/FAB and software performance modes to budget, including boot, sustained use, SC7/wake, RTC retention, automatic or button start and restart expectations.
3. Supply simultaneous optional loads, port counts, source/sink roles, allocation per port and expansion reserve. Specify mutually exclusive use cases.
4. Define ambient, enclosure, cooling constraints and acceptable margin policy. Record required outage behavior, including allowed storage flush time.

Vendor dynamic rail data, trip tolerances, return energy and thermal evidence remain independent of these choices. Reopen A if any of the first study assumptions changes.
