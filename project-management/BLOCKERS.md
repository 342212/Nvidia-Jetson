# Blockers

No open engineering blockers recorded during A01.

No open blockers for A02.

A03 audit complete. Default KiCad 9 blocks native work until the
[KiCad 10 activation](../documentation/KICAD_SETUP.md) succeeds.
Standard 3D component models were absent. Full assembly export remains unverified.

A04 extraction complete. UART4 contacts, UPHY combinations, SYS_VIN_SV role,
PHY versions and the complete production pinout remain unresolved. See
[conflicts](../engineering/requirements/document_conflicts.csv) and
[missing references](../documentation/nvidia/MISSING_REFERENCES.md).

## A04-R disposition

Both A04 sources were available for this audit. No blocker prevents starting
A05 when assigned. Confirm the exact module ordering code and obtain any
required vendor access. [R01–R06](../engineering/risks/INITIAL_RISK_REGISTER.csv)
block affected electrical, mechanical and interface decisions. No hardware
implementation is authorized by this review.
