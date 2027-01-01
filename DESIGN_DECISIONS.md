# Design decisions

## C02-A · 2026-12-27 · Preliminary symbol organization

Retain the project-local ORION-X64 library nickname. Plan one U1 with 30
non-interchangeable units, physical UPHY blocks and five equal return banks.
This keeps paired resources together and fits the existing pages. See the
[comparison](engineering/architecture/symbol/C02A_ARCHITECTURE_COMPARISON.md)
and [review](engineering/reviews/C02-A_SYMBOL_ARCHITECTURE_REVIEW.md).
Verified for planning only. No electrical decision or native release.

Index future records from engineering/decisions/ here with their date,
rationale, supporting evidence and review status.

## C02-V · 2026-12-27 · Commercial electrical review overlay

Use the existing physical inventory with [separate policy records](hardware/pinmux/electrical_policy/README.md).
The [candidate decisions](engineering/reviews/C02-V_PIN_TYPE_DECISIONS.md)
document NVIDIA evidence, the 37 commercial open positions, the separate
J62 obligation and two presence terminals. Correct the two management
rate links in the generator. Preserve the SPI discrepancy for NVIDIA.
[Measured ERC behavior](engineering/reviews/C02-V_CONNECTION_RESTRICTIONS.md#measured-erc-behavior)
requires separate source and graph checks. Verified review only. No
native generation, electrical integration or production approval.

## C02-S · 2026-12-28 · Preserve source evidence independently

Keep source attachment findings when XML drops a connection or ERC is clean.
[Native evidence](engineering/reviews/C02-S_ERC_EVIDENCE.md) demonstrates
both cases. Reject stale runs and withhold electrical qualification on
unsupported semantics. This is a verification method decision only.
Gate 8 remains failed pending separate review.

## C02-SV · 2026-12-28 · Separate verification from preview containment

Use the [independent results](engineering/reviews/C02-SV_INDEPENDENT_QUALIFICATION.md)
to restrict generic verification to the tested envelope. Require independent
evidence for any preview generator and its export boundaries. Withhold
acceptance on partial UUID coverage or conflicted native connectivity.
[Readiness](engineering/reviews/C02-SV_RESTRICTED_PREVIEW_READINESS.md)
retains the existing gates. No design or manufacturing approval.

## C02-G · 2026-12-28 · Limit containment to one synthetic inspection sheet

Accept the [frozen profile](engineering/architecture/preview/PREVIEW_CONTAINMENT_CONTRACT.md)
only with independent native source, endpoint, export, ERC and production
evidence. Keep strict C02-S REVIEW_REQUIRED on open errors. Only the
[containment result](engineering/reviews/C02-G_CONTAINMENT_REVIEW.md)
may pass for the tested isolated case. A real module would require owner
authorization and its own reviewed controlled profile and page fit.
No approval of the planned 20-sheet arrangement or change to Gate 8.

## C02-B · 2026-12-28 · Private single-sheet commercial inspection

The owner authorized one private graphical inspection component and its
disposable reproducibility copies. Use the [separate profile](engineering/reviews/C02-B_NATIVE_PREVIEW_REVIEW.md)
and [commercial manifest checks](engineering/reviews/C02-B_CONTACT_CONSERVATION.md)
without changing synthetic C02-G acceptance or production libraries.
Preserve [all holds](engineering/reviews/C02-B_ELECTRICAL_RESTRICTIONS.md)
and retain actual ERC failures. The single sheet does not qualify the
planned 20-sheet arrangement. No interface or engineering gate changed.
Keep populated derivatives outside Git.

## C02-C · 2026-12-28 · Preserve the canonical kit and correct the worksheet

Retain the original C02-B ZIP unchanged. Use private C02-C.1 for inspection
because the KiCad 10.0.9 default A1 worksheet intersected the title, legend
and U1K. Change only sheet positions among the native files. Compare
active unit membership after GUI serialization and recheck diagnostics
against the new coordinates. See [graphical findings](engineering/reviews/C02-C_GRAPHICAL_REVIEW.md)
and [portable replay](engineering/reviews/C02-C_PORTABILITY_REVIEW.md).
No electrical decision changed. The [C03 contract](engineering/architecture/C03_CONNECTOR_INTERFACE_CONTRACT.md)
keeps mating part numbers, land pattern, coordinate transform and stack open.

## C03-A · 2026-12-28 · Retain two carrier candidates and withhold geometry

[SCL and DG evidence](engineering/reviews/C03-A_CONNECTOR_IDENTIFICATION.md)
supports 5 and 8 mm nominal PCB separation options. The shorter case
prohibits components beneath the module. Neither option establishes
an installed part number or a qualified tolerance chain. Treat the
DG drawing reflection separately from the supplier PCB view. The
[contract](engineering/architecture/C03_CONNECTOR_INTERFACE_CONTRACT.md)
records unresolved mating, assembly, cooling and fabrication interfaces.
No change to electrical or production approvals.

## C03-A2 · 2026-12-29 · Preserve the P3737 transform as reference evidence

The [A05 review](engineering/reviews/C03-A2_REFERENCE_DESIGN_INTEGRATION.md)
ties the BOM and physical carrier to C8. Use the NVIDIA identifiers in
reference comparisons. The supplier carrier rows reverse relative to
those names. Adopting the reference design directly would import historic
reserved functions and reduced mask openings. Preserve both candidates
and all electrical holds. [Molex A4 and A7](engineering/reviews/C03-A2_MOLEX_RECONCILIATION.md)
support nominal mechanical pairings. They do not identify the installed
target half. Gate 9 requires a separate production review before geometry.
No change to an approved interface, PCB or library.

## C03-A3 · 2026-12-29 · Separate geometric evidence from production release

Retain J3 C8 as the preferred preliminary comparison and C5 as a
constrained alternative. Neither is selected. The [AS A3 review](engineering/reviews/C03-A3_MATING_QUALIFICATION.md)
does not settle the module suffix. The [stack screen](mechanical/connector/C03A3_C8_TOLERANCE_ANALYSIS.md)
and [mask analysis](mechanical/connector/C03A3_MASK_AND_PASTE_ANALYSIS.md)
prevent mechanical and manufacturing sign-off. Keep the exported mask
populations for a private reference comparison and flag copper context.
[Separate decisions](engineering/reviews/C03-A3_C03B_READINESS.md)
permit planning mathematical and isolated inspection work independently
of electrical qualification. No electrical implementation or interface
change.

## C03-B · 2026-12-29 · Use the reference placement pivot for inspection

For the private C8 reference retain NVIDIA IDs and the J3 SYM pivot with
front-local Y down. The bounding center lies 0.200 mm lower. This keeps
the reference placement reversible under rotation. A supplier-certified
mechanical datum remains open. Keep the two actual aperture populations
and exclude fills and traces from the isolated land definition. This
does not change an electrical interface or select a production connector.
[Geometry review](engineering/reviews/C03-B_MATHEMATICAL_GEOMETRY.md)
and [KiCad mapping](engineering/reviews/C03-B_KICAD_MAPPING.md).

## C03-C · 2026-12-29 · Isolate the KiCad inspection fixture

Keep the reference in a private project with a relative footprint table.
Use the H pivot and NVIDIA IDs without recentering. Preserve both explicit
zero paste overrides and a zero minimum web setting. The
[stress tests](engineering/reviews/C03-C_MARGIN_INHERITANCE.md) show
why inheriting either paste setting or imposing a mask web would change
the measured reference. Verify by independent reload and native plots.
Keep the courtyard and board outline findings visible. This inspection
decision does not establish production process rules.

## C03-D · Preserve the inspection reference

Retain the canonical C03-C files. Keep the J3 placement pivot even
though the contact bounds are offset by 0.200 mm. Evaluate isolated
lands and routed copper separately. The [artwork audit](engineering/reviews/C03-D_MANUFACTURING_LIMITATIONS.md)
identifies 292 concentric via flashes and 235 fully copper-covered
opening perimeters on A05. Copying these features into the library
would conflate layout and land geometry. Recheck effective mask, paste
and exposed copper by contact on any future routed output. This review
sets no production design rule and changes no electrical interface.

## C04-A · Registration conventions for private inspection

Adopt A = B at MEC17 for the preliminary study. Reserve M for the
original NVIDIA STEP and F for the right-handed footprint frame.
Keep the four-axis reference fit. The held-out notch difference
remains visible in the [registration record](engineering/reviews/C04-A_COORDINATE_REGISTRATION.md).
Keep d variable and roll and pitch conditional on parallel planes.
Use a proxy frame only for the absent carrier mate. No hardware choice
or production interface changed. Revalidate every frame, terminal and
support chain when the commercial assembly evidence arrives.

## C04-B1 · Retain provisional reference frames and hold integration

The [independent fit](engineering/reviews/C04-B1_INDEPENDENT_MECHANICAL_REVIEW.md)
supports the existing planar transform with opposing faces. Keep d variable.
Reject a fixed spacer shift as proof of compliance. The coincident MEC25
drills invalidate any single-bore interpretation. Preserve the original
model and use [correction v1](engineering/reviews/C04-B1_MOUNTING_INTERFACE.md).
No approved mounting, thermal, board or electrical interface changes.
Repeat registration, tolerance, loaded interference and terminal checks
against the released assembly before review of any integration.

## C04-B2 · Restrict PS A2 to its documented test conditions

Apply [PS A2](engineering/reviews/C04-B2_MANUFACTURER_QUALIFICATION.md)
as family evidence for the linked drawings. Use per-pin copper conditions
only. Keep the nominal 699-position force normalization conditional.
No aggregate current, connector selection, compression allowance or
preload follows. Preserve all C03-D denials and C04-B1 mounting holds.
Revisit electrical and mechanical interfaces after exact pair, installed
stack, usage profiles and supplier test conditions are controlled.

## C04-B3 · Limit the carrier transform to free geometry

Use the [measured fit](engineering/reviews/C04-B3_REGISTRATION.md) only in
the private study. Retain C03-D land ownership and the C04-A axis fit.
No carrier or module interface changes. Neither 699 curved features nor
the frozen NVIDIA proxy can certify the 385 missing balls or the installed
pair. Require post-reflow seating and a reviewed load path before acting
on the rigid overlaps. The fixed-height example fails the conditional
comparison. Preserve the C04-B1 correction pending released drill disposition.

## D01-A · Bound the power study to commercial operating evidence

Use the [source and verification matrix](engineering/reviews/D01-A_POWER_ARCHITECTURE_REVIEW.md).
Keep standby supervision upstream of switched branches. Require monitored
MV before HV and both valid before L55 release. Recheck actual permission
before IO. Preserve event-specific teardown and the module return-energy path.
EL005 and EL006 remain stress comparisons. EL047–049 cannot define production
timeouts. The adapter case is conditional on one managed source. No existing
interface, production component or approved rail has changed.

## D01-B · Keep power limits conditional on the measurement plane

Apply the [owner reserve](engineering/power/budget/OWNER_REQUIREMENTS.md) once at the
adapter terminals. Keep storage-only events separate. Retain all endpoints, with
S13 hypothetical until a controller and fanout review. A first hold-up result cannot
authorize rearm. Require evidence of recovery under load and cooling at the local
inlet. These are study rules only. No rail, interface or component changed.
[Source applicability](engineering/power/budget/SOURCE_APPLICABILITY.csv) and
[thresholds and verification experiments](engineering/reviews/D01-B_POWER_BUDGET_REVIEW.md).

## D01-C1-R1 · Quarantine the C1 lane assignment

[DG v1.81 reconciliation](engineering/reviews/D01-C1_C1_LANE_CONFLICT.md)
requires NVIDIA clarification of the two contradictory lane labels and applicable
BSP evidence. Keep the root in conditional resource counts only. No pin mapping,
bifurcation, new component, production change or prior policy relaxation follows.
