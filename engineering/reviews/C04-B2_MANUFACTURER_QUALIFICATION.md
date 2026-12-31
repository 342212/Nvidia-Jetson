# C04-B2 · Manufacturer evidence for REV-A

The supplied Molex **Product Specification for Mirror Mezz**, 2028280001
PS 000, is internally consistent. All six title blocks show A2, EC 641902
and 18 August 2020. The PDF metadata date of 8 September 2020 describes
file creation, with no independent publication field. Both text extraction
and rendered-page review covered sheets 1–6 in order, including the group
footnotes on p6. The [source register](../../documentation/nvidia/SOURCE_REGISTER.md)
pins this copy. Both supplied customer drawings independently cite the
document number. Origin and latest revision cannot be independently
certified from these files. No signature or sample test report is inferred.
The safety references on p2 are UL E29179-20181227 and CSA 70219481.
These references convey no carrier certification.

[75 controlled entries](../../validation/C04B2_manufacturer_requirements.csv)
cover §§4–6, all 17 performance items and sequence conditions. Empty numeric
fields assert no bound. The relation column preserves strict inequalities.
The class distinguishes a rating from an applied stress, initial LLCR,
change from initial and preconditioning. For example, 500 V AC RMS
withstand applies to isolated mated test articles. Working voltage is
strictly below 30 V AC RMS or DC. Item 2 calls for adjacent and ground
testing yet labels the minimum signal/signal. Confirm the ground criterion.
Item 4 permits a 10 ns interruption by its wording. Items 8 and 9 require
strictly less than 10 ns during mechanical stress.

## Test sequence cross-check

EIA-364-1000 applies per §3 and §6.1. Keep independent specimen groups.
For groups 1–6 obtain LLCR before and after 20 unplug/plug cycles, then
after each step below. P denotes a 48 h mated 115 °C precondition. R
denotes three mate/unmate cycles. These conditions differ from the
240 h mated 105 ±2 °C temperature life test. The group numbers are
test sequences, not proof of test completion.

| Group | Remaining sequence in order |
|---|---|
| 1 | Temperature life → R |
| 2 | Thermal shock → cyclic temperature/humidity → R |
| 3 | Random vibration → mechanical shock |
| 4 | P → mixed flowing gas → thermal disturbance → R |
| 5 | P → thermal cycling → R |
| 6 | Dust → thermal disturbance → R |
| 7 | Separate full sequence of LLCR → dielectric withstand → durability → LLCR → dielectric withstand |

See [compatibility](../architecture/connector/C04B2_MATING_COMPATIBILITY.md).
Each test method is indexed by item in the ledger. Obtain applicable EIA
editions, sample sizes, acceptance plan, exact pair qualification and any
deviations before specifying laboratory verification. No qualification
exposures were applied to hardware.

## Handoff

[Electrical screening](C04-B2_ELECTRICAL_CONTACT_ANALYSIS.md),
[force and support analysis](C04-B2_MECHANICAL_FORCE_ANALYSIS.md) and
[CAD retrieval limits](C04-B2_STEP_MODEL_QUALIFICATION.md) explain the
[13 decisions](../../validation/C04B2_acceptance_matrix.csv).
Of the [ten prior evidence groups](../../validation/C04B2_remaining_evidence.csv)
only group 3 advanced to partial closure. Nine remain open. No group
closed. The new electrical requests concern exact copper, loaded sites,
temperature, contact resistance and operating waveforms. The conditional
statics supply no fixture qualification for group 10. Gate 9 remains
on HOLD. No procurement, manufacturing or C04-B3 work.
