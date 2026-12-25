# ORION-X64 REV-A · A04-R repository audit

**Result — verified foundation through A04 within each task's scope.**
No production pinout, electrical design, KiCad project or hardware validation
exists in the audited tree. The next executable task is A05.

## 1. Repository inventory

The initial checkout of [342212/Nvidia-Jetson](https://github.com/342212/Nvidia-Jetson)
was clean on `work` at `9fdb1af6641718e8a5fa6b618ef57a7f0e96b843`.
Origin uses HTTPS for fetch and push. Remote work matched HEAD. Fetching
main updated the stale tracking reference from 624e66e to merge 79bd0f5.
Both tips had tree `c4bcb3a5ea564ac78f8e1e7acc14fb31b4b5ea3e`.
No checkout, merge or reset was needed.

The baseline contained 79 tracked files across the [repository areas](../../README.md).
Fifty were empty directory markers. The other 29 comprised 11 root files,
six documentation files, five requirements CSVs, five management files,
one Python checker and one validation JSON. No untracked or ignored work
was present. Git history by added path attributes the original .gitignore
to 624e66e and the remaining paths to the four commits below. Git fsck
found no integrity errors. One unreachable 67-byte blob contained an older
next-task sentence. It was left untouched.

## 2. Previous task verification

The [matrix](../../project-management/reports/A04-R_TASK_MATRIX.csv) records
expected, present and missing items. VERIFIED refers to the listed work only.

| Task and commit | Independent checks | Disposition |
| --- | --- | --- |
| A01 · e412b96 | Compared all 50 requested leaf paths, eight root guides, two Git files and five tracking files. The original register has ten columns and two entries. Eight ignore and seven source-tracking probes behaved as expected. | VERIFIED for initialization |
| A02 · 10739e4 | Compared [AGENTS.md](../../AGENTS.md) with the committed original. All 12 topics, seven traceability fields, seven states, task boundaries and manufacturing restrictions remain. | VERIFIED for instructions |
| A03 · 09c5810 | Reviewed the one checker, both guides and inventory. Repeated the preflight, exercised missing tools and ran native checks below. | VERIFIED for environment audit |
| A04 · 9fdb1af | Matched five CSVs and four guides against the registered sources. Checked the 13-field schema, 145 unique IDs and source evidence below. | VERIFIED for extraction only |

The audit commit can be found with `git log --grep=A04-R`. Its own SHA is omitted from both registers.
No required file was missing from those tasks. No separate test suite was
present. Task status does not supersede a source row marked REVIEW_REQUIRED.

## 3. Engineering environment capabilities

[Live inventory and probe results](../../validation/A04-R_environment.json)
match the [A03 inventory](../../validation/environment_report.json) for all
original fields. The Debian 13 x86_64 host has Python 3.12.14 and Git 2.56.1.
After [activation](../../documentation/KICAD_SETUP.md), the CLI reported
10.0.9 and both library package changelogs showed 10.0.9. The isolated
Debian Python binding reported 10.0.9+1. Default Python cannot import it.
System KiCad is packaged as 9.0.2 and must stay out of the workflow.

The checker exited 0 with the isolated installation and 1 with no tools
on PATH. Its checks cover major version and command help. Actual execution
on disposable files outside the checkout gave the following results.

| Probe | Observed result |
| --- | --- |
| Empty schematic, ERC with violation exit codes | Exit 0, no violations |
| Empty board saved via pcbnew, DRC with violation exit codes | Exit 5, one invalid_outline error because Edge.Cuts has no edges |
| Truncated schematic and board | Both rejected with exit 3 |
| Schematic PDF and front copper Gerber | One PDF page and a Gerber carrying a KiCad 10.0.9 generation header |
| ngspice 47 batch operating point on the existing A03 standalone fixture | Exit 0, node 1 V and source current −1 mA for 1 kΩ |

The empty controls tested file handling and diagnostics with default rules.
No A03 distribution template was used. GUI, STEP and full assembly export
were not retested. Git read and push dry-run succeeded. The dry-run alone
does not establish write access. Verify delivery by comparing the audit
commit with the remote work ref after pushing. No main write is required.

## 4. NVIDIA documentation availability and accuracy

Both original PDFs were accessible outside Git. SHA-256, page counts and
revision histories matched the [source register](../../documentation/nvidia/SOURCE_REGISTER.md).
A is TB_10749-001 v1.2 (July 2022, 21 pages). B is DA-11926-001 v1.2
(September 10, 2025, 32 pages). References below use printed pages.

Fresh PDF extraction matched every record's document, revision, printed
page and numeric value tokens. Section and figure labels and table page
ranges were checked, including all 14 B table starts. Token matches alone
cannot establish column ownership. Semantic cross-checks included these cases.

| Evidence | Result and boundary |
| --- | --- |
| A Table 1 p. 4, Table 3 p. 18 and B pp. 1, 4–5 | Production Orin 64GB has 12 A78AE cores, 2048 CUDA cores, 64 GB LPDDR5 and 64 GB eMMC. B distinguishes 275 sparse from 138 dense INT8 TOPS. Kit memory and ports and Thor's external storage were excluded. |
| A p. 14 and B Tables 1–3 pp. 6–7 | 15/30/50 W profiles and up to 60 W MAXN describe the module. HV 7–20 V, MV nominal 5 V and SV nominal 3.3 V appear in the shared cells. D37 backup is input only, 1.85–5.5 V nominal, non-rechargeable cells only. Neither sizing nor an external SV connection follows from these data. |
| A pp. 4, 13 and B Table 1 pp. 5–6, Table 5 pp. 9–10 | 22 Gen4 lanes, three USB 3.2 ports, RGMII and one 10 Gb/s XFI are capabilities. UPHY0 lane 0 trades USB P0 for PCIe C0. UPHY2 lane 4 carries MGBE in configuration 1 and falls inside C7 x8 in configuration 2. No allocation is approved. |
| A p. 4 and B pp. 1, 6, 8 | 699-pin Molex Mirror Mezz, 100 × 87.0 × 15.29 mm envelope. Table 4 and rendered Figure 4 distinguish four 3.5 mm thermal mounting holes from spring access. −25 to 80 °C applies at the thermal plate. No mating part, PCB drill pattern or ambient rating is established. |
| B Tables 6–14 pp. 10–27 | The UART4 RX/CTS H6/L6 entries in Table 11 contradict Table 14's RGMII_RD2/GPIO02 and L48/L49 entries. H48 has RSVD/SNN labels. H53/J54 are blank on the Orin side of Table 8. DP AUX overlaps I2C. The difference list has 221 distinct contacts across eight pages, far short of a pinout. |

The [15 conflict records](../requirements/document_conflicts.csv) and ten
other flagged rows total 25 REVIEW_REQUIRED records. The other 120 are
SOURCE_CHECKED. This audit sampled semantic accuracy and did not certify
every pin or resolve vendor inconsistencies. No Thor-only value was found
adopted as an Orin target in the reviewed claims.

## 5. KiCad project validity

The four files under hardware/kicad are .gitkeep markers. No native or
legacy design files, symbol or footprint tables, custom library content,
BOM, or board outputs were found. No design file history was found on
the inspected refs. Project validity, hierarchy, UUID consistency, library
resolution, external dependencies and connectivity are **not applicable**
until A07. No invalid repository design files were found.

## 6. Detected inconsistencies

**P3** — No unresolved bracketed task, subsystem, model or phase tokens
were found. There was no post-A04 subsystem commit or accidental implementation.
The roadmap stopped at A04, validation guidance still expected two entries,
the A04 SHA was missing, and the CSV ignore rule hid both new registers.
Historical task titles differed from the requested canonical names.

**P2** — A successful major-version preflight alone does not guarantee
the exact patch, Python binding or library setup. System and activated tools
differ. The A04 extraction is evidence, not a controlled design database.

## 7. Corrective actions performed

Reconciled the [task register](../../project-management/TASKS.csv), roadmap,
status, validation and handoff files. Recorded the A04 SHA and added the
two precise CSV exceptions. Preserved prior session entries, AGENTS.md,
technical records and A03 results. No original PDF was staged.

## 8. Unresolved engineering risks

See the [risk register](../risks/INITIAL_RISK_REGISTER.csv) for closure criteria.
P0 means critical electrical or hardware risk, P1 a functional blocker,
P2 a reliability or implementation issue and P3 an organizational issue.

- **P0 R01–R03** — Hold supply wiring, contact mapping and mechanical release.
  Two main supplies in B p. 7 prose and Figure 1 p. 2 leave SV's role unclear.
  Identical connectors do not imply pin compatibility.
- **P1 R04–R06** — Hold lane and peripheral assignments. Resolve the four
  PCIe controller statement versus five IDs in configuration 2, UFS removal,
  CSI PHY and eDP versions, UART counts, DMIC and AUX coverage.
- **P2 R07–R08** — Verify memory rate units and bandwidth precision, exact
  tool versions and model availability. **P3 R10** tracks source access.

## 9. Missing dependencies

The [missing reference list](../../documentation/nvidia/MISSING_REFERENCES.md)
covers the exact SKU data sheet and errata, production pin list and pinmux,
design guide, supported UPHY modes, sequencing and electrical limits,
mechanical, mating and thermal drawings, and BSP support documentation.
Standard 3D models were absent from the probed path. Xyce, xschem and the
default Python kipy module were unavailable. These are optional for this audit.

## 10. Recommended next executable task

**A05 · Official engineering documentation acquisition · HIGH**.
Use the production 64GB target, source hashes and gap list. Confirm the
ordering code and revision before declaring applicability. Obtain legitimate
vendor access where required and record any access gaps. Keep restricted
files outside Git. A05 was registered only. No electrical or manufacturing
approval is implied.
