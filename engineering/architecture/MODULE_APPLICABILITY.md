# Commercial JAO 64GB · source applicability

Use the [catalog](../../documentation/nvidia/A05_SOURCE_CATALOG.csv) IDs
below. Scope is the intended product family as of A05-R3. Source revisions
and model dates describe documents or files. The physical module revision
is unknown.

| Evidence | Permitted preliminary use | Remaining verification |
| --- | --- | --- |
| DS 1.81, Tables 1-1 to 1-3, §§3, 5–7 | Commercial identity, capabilities, electrical classes, TTP limits, nominal mechanical references | Keep 32GB and JAOi rows separate. Confirm product changes, peak loads and FAB limits. History p. 3 and cover dates disagree. |
| DG 1.81, §§2–5, 7–21, 22–26 | Carrier interfaces, startup, reset, routing rules and conditional alternatives | Validate release support, timing and reference circuit dependencies. Commercial L53 is reserved per p. 16. |
| PIN 1.5, Jetson_AGX_Orin_DG C2:C700 and Pin Matrix | Normalize 699 contact identities and document exceptions including J62 and L53 | Review mating orientation against DG p. 9 and manufacturer drawing. Keep C020's six legacy names reserved. |
| MUX 2.2, Customer-Readme row 25 and Jetson_AGX_Orin | Static GPIO, reset, strap and alternate-function references | 389 connector identifiers only. Check 59 broken names, six legacy labels, BSP and recalculated output before configuration. |
| STEP 20230131, simplified SKU0 | Separate reference frame, envelope comparison and model provenance | No PN or FAB equivalence. Reconcile the geometry below before any fit or clearance decision. |
| SCH 1.5, Status and Power rows 11–14 | Organize schematic review questions | Resolve C016 against DS Table 7-2 and DG Table 5-1. Checklist voltage examples cannot replace device limits. |
| LAYOUT 1.0, General and interface tabs | Prepare layout review criteria | Recheck against current DG tables, selected stackup, interface budget and fabrication capability. |
| BRING 20230428, Checklist and FAQ | Organize future test objectives | Require actual board revision, firmware, test limits and measurements before claiming a pass. |
| GPIO v2.1.13, DT v6.18, WIKI and UEFI r36.4.4 | Software naming and release context | Obtain the supported-module table, matching BSP and configuration for the production assembly. |
| TB and AN 1.2 | Historical product context and migration differences | Apply the [conflict dispositions](../reviews/A05R2_CONFLICT_MATRIX.csv). Exclude Thor-specific values. |

## Mechanical boundaries

The [inspection](../../mechanical/A05R2_MODULE_MODEL_INSPECTION.md)
and [kernel record](../../validation/A05R2_step_validation.json) describe
p3701-sku0-simplified.stp. The embedded assembly name is
245-13701-0000-000_ASM. Neither this name nor 600-63701-BASE-A06 establishes
the intended production FAB, the target order code or equivalence to
P3701-0005. The README reports a TTP adjustment, without a SKU crosswalk.

| Reference | Evidence in mm | Boundary |
| --- | --- | --- |
| Nominal module | DS p. 53 gives 87.0 × 100.0 × 16.0 | Overall nominal height, also expressible as 16.00 without changing source precision |
| Drawing tolerances | DS p. 53 gives ±0.25 for .X and ±0.1 for .XX. Fig. 7-3 p. 54 gives 15.29 ±0.42 across covers | Use the specific callout on its own surfaces. Do not apply cover tolerance to a different envelope. |
| Measured model | Compound spans 87 × 100 × 16.29. Upper plane +11.18, lower cover −4.11, lower shell −5.11 | Cover span 15.29 and full bounds 16.29 have different endpoints. The 0.29 difference from nominal remains unresolved. |
| Mating references | DS p. 55 uses a notch midpoint. The bounding center differs by 0.95 along one axis in the prior comparison | Neither the model center nor the difference supplies an alignment correction. |
| Assembly clearances | Unknown for the production assembly | Obtain the applicable model or interchangeability statement, toleranced datums, component keepouts, connector stack, preload and thermal interface limits. |

Do not convert these comparisons into a tolerance pass or failure, a board
origin, holes or enclosure dimensions. A unit purchase is unnecessary for
organizing these references. Revision-specific mechanical release needs
controlled applicability evidence.
