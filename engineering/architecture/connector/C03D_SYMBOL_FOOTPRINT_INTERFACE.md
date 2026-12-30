# C03-D · Read-only symbol and footprint contract

**Interface verified by number and position. Every connection remains denied.**
Join C02-C.1 pin number to C03-C pad number by NVIDIA contact ID.
Never join by signal name, library order, shape, row index or Molex ID.
Revalidate both native files and all endpoints after any future change.
No association, assignment, circuit or net was created.

The C03-D reader checked each native name against the frozen preview
manifest and each ID against the hash-verified registry and electrical
policy database. It joined the public [aggregate counts](../../../validation/C03D_contact_correspondence.csv)
to private per-position results and retained both polarities and H-frame
coordinates for all 93 differential pairs. Pair membership confers no
lane, direction, mux, drive or termination selection. The 77 illustrated
connector pair groups in A7 sheet 2 are not the electrical pair registry.

## Required invariants for any future integration

* Preserve all 699 distinct sites, 245 individual direct returns, 39 HV
  and 10 MV supply obligations. No supply or current capability follows
  from pad geometry. D37 is separate. J62 is outside the 245 returns.
* The reference layout has indexed supply and ground names. Removing
  those instance suffixes leaves 38 name differences from the production
  symbol, exactly the 38 commercially reserved locations. Preserve 30
  reserved opens plus legacy L41, L42, L44, L45, L47 and L59 as open.
  Retain J62 and L53 as separate exceptions below.
* Do not collapse the internally linked A3/L63 presence pair into a
  direct ground assignment. Keep H40 (MID1 internal ground) and K40
  (MID0 internal open) distinct. A05 net names are reference evidence only.
* Keep all 279 nonempty isolation dispositions, including all 55 template
  quarantines. The remaining 420 positions also have no connection release.
  Review all 699 policies with the applicable module assembly and FAB
  before any production association.

| Position | Inspected symbol role | Constraint retained |
| --- | --- | --- |
| E26 / E27 | UPHY_REFCLK1 N / P | Preserve polarity. Direction and role conflict unresolved. No clock source, driver or termination. |
| A61 | SYSTEM_OC_N | Resolve open-drain versus CMOS use, startup bias and buffer state before drive. |
| D37 | PMIC_BBATT | Optional RTC backup. Keep source and interval limits open. |
| J60 | MODULE_SLEEP_N | Verify SC7 direction through all power states. No carrier drive. |
| L52 | MODULE_SHDN_N | Output topology and loading unresolved. No assumed pull circuit. |
| L55 | VDDIN_PWR_BAD_N | Shared fault. No active-high drive. Preserve release and timing review. |
| J62 | RSVD, legacy GND_009 | Retain the future mandatory fitted 0 Ω series-only ground requirement. No direct tie here. |
| L53 | RSVD, legacy SYS_VIN_SV | Commercial open. Do not import the reference supply. |

Source and verification details remain governed by the
[pin type review](../../reviews/C02-V_PIN_TYPE_DECISIONS.md),
[connection restrictions](../../reviews/C02-V_CONNECTION_RESTRICTIONS.md)
and [orientation proof](../../reviews/C03-D_ORIENTATION_PROOF.md).
The policy checks are computational. They neither resolve electrical
conflicts nor authorize the integration workflow.
