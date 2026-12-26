# DG-10653-001 v1.81 · carrier design guide index

May 2026 · 146 PDF pages · printed pp. 1–131 follow 14 front pages.
PDF page 146 is the unnumbered notice.
The [rule index](../../engineering/requirements/A05R2_DESIGN_RULE_SOURCES.csv)
classifies each review point. Other rules in the same section can have a different
force. These summaries apply to commercial JAO subject to release support per p. 1.

| ID | Topic | Section | Printed pages | Review point type |
| --- | --- | --- | --- | --- |
| DG01 | Module connections | §§2–3.1 | 4–9 | mandatory |
| DG02 | Carrier board requirements | §4 | 14–15 | conditional |
| DG03 | Power architecture | §5 | 16–18 | mandatory |
| DG04 | Power sequencing | §§5.1–5.5 | 19–30 | mandatory |
| DG05 | Reset management | §5.1.1 | 19–20 | conditional |
| DG06 | Force recovery | §18.1 | 108 | conditional |
| DG07 | Boot configuration | §19 | 112–113 | mandatory |
| DG08 | PCI Express | §§7.2–7.2.1 | 45–54 | conditional |
| DG09 | UPHY lane configurations | §7 | 34–37 | mandatory |
| DG10 | USB 2.0 | §§7.1 and 7.1.1 | 38–41 | conditional |
| DG11 | USB SuperSpeed | §§7.1.2–7.1.3 | 41–45 | recommended |
| DG12 | USB Type-C | §§5.2 and 7.1 | 24 and 38–40 | reference example |
| DG13 | Ethernet | §§7.3 and 8 | 55–64 | conditional |
| DG14 | DisplayPort | §§9.1 and 13 | 65–71 and 95 | optional |
| DG15 | HDMI | §§9 and 9.2 | 65 and 72–77 | conditional |
| DG16 | MIPI CSI | §10 | 78–85 | conditional |
| DG17 | SDMMC | §11 | 86–89 | optional |
| DG18 | I2C | §13 | 94–98 | conditional |
| DG19 | SPI | §14 | 99–101 | conditional |
| DG20 | UART | §15 | 102–104 | conditional |
| DG21 | CAN | §16 | 105–106 | conditional |
| DG22 | GPIO | §§20–21 | 114–117 | conditional |
| DG23 | PWM | §17 | 107 | optional |
| DG24 | Audio | §12 | 90–93 | optional |
| DG25 | Debug interfaces | §18.2 | 109–111 | optional |
| DG26 | PCB routing requirements | §§6 and 22–26 | 31–33 and 118–131 | recommended |
| DG27 | Mechanical integration | §§3.2–3.4 | 10–13 | reference example |
| DG28 | Thermal integration | §§1.1 and 17 and 19 | 1 and 107 and 112 | mandatory |
| DG29 | Unused pin requirements | §21 | 116–117 | conditional |
| DG30 | Design review recommendations | §1.2 | 2 | recommended |

## Reading constraints

- Use chapters 2 and 3 with the [embedded matrix](A05R2_EMBEDDED_FILES.md).
  Chapter 4 reference dependencies and chapters 22–25 examples are conditional
  on construction and use. Chapter 26 defines layout terms.
- Check chapter 5 in full, including software, button and fault shutdown,
  loss detection and SC7. Page 19 explicitly warns that kit waveforms can
  differ. See the [limits review](A05R2_DATASHEET_ANALYSIS.md).
- Chapter 7 tables 7-4 to 7-6 allow independent block choices. USB P0 competes
  with PCIe C0, and MGBE0 with the C7 configuration. C5 and C7 have role
  alternatives. No combination is selected. Check release-specific ODMDATA.
- Chapters 8–18 cover connector-level functions. Reconcile chapters 19–21
  with the workbook before any pin use. Apply per-interface routing tables
  together with §6 and §§22–26. Neither maximum counts nor reference circuits
  establish concurrent support or product approval.
