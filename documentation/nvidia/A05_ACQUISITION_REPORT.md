# A05 · Official source acquisition · BLOCKED

**2026-12-25 UTC · work · 2b1a87042d98af59315212230c997e47eaeb428b**
was the clean starting tip locally and remotely. No intervening commits.
KiCad 10.0.9 preflight passed, including the separate binding build 10.0.9+1
and 10.0.9 library package checks. No design files were created.

## Acceptance and counts

[Target](../../engineering/architecture/TARGET_MODULE.md) product established,
exact commercial assembly, order code and revision applicability pending.
The [coverage table](../../engineering/requirements/SOURCE_COVERAGE.csv)
assesses 26 distinct requirements. Count one primary disposition per SRC ID.
Extra SUPPORT_ONLY rows locate partial evidence without changing that count.

| Requested | Controlled content verified | Link only | Authentication confirmed | Network blocked | Confirmed missing |
| --- | --- | --- | --- | --- | --- |
| 26 (9 P0, 12 P1, 5 P2) | 0 | 0 | 0 | 26 | 0 |

All 26 still need evidence. Zero confirmed missing means no authoritative
negative response was obtained. Fourteen NEED groups consolidate the requests,
including multiple sections of one guide or files in one reference package.
They are search labels, not 14 asserted publications. All nine open risks
have [evidence or gap records](../../engineering/risks/A05_RISK_EVIDENCE.csv).
No risk was closed. Mandatory P0 coverage is 0/9. Technical acceptance fails
even though database validation passes.

## Material actually inspected

The [catalog](A05_SOURCE_CATALOG.csv) contains 14 blocked search groups
and ten verified supporting records. Eight are NVIDIA material (two supplied
PDFs and six new public files), one is an upstream cross-check and one is
the existing environment report. These counts are independent of SRC coverage.

| ID | Revision or snapshot | Actual inspection |
| --- | --- | --- |
| TB | TB_10749-001 v1.2 | 21 pages. Title and history ii, 64GB vs kit, profiles and connector. |
| AN | DA-11926-001 v1.2 | 32 pages. Title and history ii, pp. 1–10 and disputed pins pp. 17, 25–27. |
| SDK | version 12 rev 0 build 1003D584J23C132DOCA | Parsed Jetson/Linux release index pointer. |
| JP | version 1 rev 8 build 16780 | Parsed supportedHardware and release note URLs by product family. |
| GPIO, GUIDE | v2.1.13 | Resolved tag to d46fefb53aa5a7dd718549bce2d4cee8001ecb0b. Inspected constants and header documentation without executing downloaded code. |
| UEFI | r36.4.4 | Resolved tag to 350c50a65a7b30d916b8c1901ed940f6d69bbcaa. Inspected ZIP names without extraction, no absolute or parent paths, 1,727 entries including 1,331 files. CRC test passed. README and PCIe source matched separately retrieved tagged files. |
| WIKI | NVIDIA Edkrepo Combinations, edit 2026-12-10 | Checked Supported and Available Combinations. |
| DT | Linux v6.18 | Read NVIDIA Tegra binding descriptions for comparison only. |
| LOCAL-ENV | 2b1a870 | A04-R audit JSON and active preflight cross-check. |

Both supplied PDFs passed PDF header/trailer, pdfinfo, full pdftotext
and original SHA-256 checks. Both list Stephanie Mahre as file author.
TB's producer is Microsoft Word for Microsoft 365 and AN's is Adobe PDF
Library 25.1.163. Embedded titles were absent or empty, so title pages and
revision histories controlled. File signatures here mean format markers,
not cryptographic publisher attestation. No workbooks were available.
No macros, downloaded drivers or firmware were run. Tag dates describe the
observed release pages. UNKNOWN denotes unavailable metadata. No source is
claimed current for a future unit. [Applicability](A05_DOCUMENT_APPLICABILITY.md)
defines the limits of each check.

## Access and resumption

The enforced restricted network policy returned proxy CONNECT 403 for
developer.nvidia.com (Download Center and product), docs.nvidia.com (Jetson
portal, R36.4.4 AGX Orin adaptation and R36.4.3 release notes) and
www.molex.com. Elevated retries also failed before reaching the publishers.
Attempts to reach NVIDIA embedded distribution directories redirected to
the denied developer portal. This is a network gate. Vendor login and
licensing requirements remain unknown. The [queue](A05_REQUIRED_DOWNLOADS.md)
gives the exact intended scope, priority and host per request. The catalog
date on a blocked row is the attempt date. Enable the three hosts or supply
authorized copies. Recheck redirects and vendor terms when access returns.

Run from the repository root with Python 3.12. Default offline mode checks
metadata, risk coverage and repository evidence. It explicitly skips bytes
outside Git. Strict mode expects external files named by source ID with
lowercase extension, for example TB.pdf. The evidence directory is local
to this workspace and may not exist in a future session.

```bash
python3 scripts/verification/validate_sources.py
python3 -m unittest discover -s scripts/verification -v
python3 scripts/verification/validate_sources.py --files /workspace/a05/evidence --online --output validation/A05_source_validation.json
```

The [saved run](../../validation/A05_source_validation.json) checked ten local
files, with 14 unknown-revision warnings for blocked groups. Of 17 distinct
URL strings, 12 returned HTTP 200 and five were proxy-blocked (including
two forms of the Download Center URL). A reachable endpoint does not verify
the linked document. Twelve offline tests passed. No vendor files or login
data are tracked. Continue A05 at HIGH before A06. No release approval.
