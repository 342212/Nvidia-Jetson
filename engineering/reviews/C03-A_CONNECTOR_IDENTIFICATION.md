# C03-A · Connector identification

**ORION-X64 REV-A · commercial AGX Orin 64GB · selection withheld**

NVIDIA qualifies two Molex Mirror Mezz mates at series level. The
[selection matrix](../architecture/connector/C03A_CONNECTOR_CANDIDATES.csv)
joins SCL p1, Jetson AGX Orin Module, to DG pp8–10 by height. Both
SCL descriptions say “used to connect to the module”. Neither identifies
what NVIDIA installs on the module. Removing the catalogue hyphen preserves
all ten digits. Current orderability is unverified.

| Candidate | Individual class | Nominal PCB separation | Decision |
| --- | ---: | ---: | --- |
| M0 · installed module side | 2.5 mm per DG Fig 3-1 | Depends on mate | Exact MPN unknown. No inference of self-mating from equal height. |
| C5 · 204843-0001 | 2.5 mm | 5 mm | Listed. Excludes under-module components per DG p10. |
| C8 · 203456-0003 | 5.5 mm | 8 mm | Listed. More nominal space, no established component allowance. |

Both carrier entries specify 699 contacts and 65 × 11. The 11 lettered
rows and 65 columns describe the NVIDIA convention. Independent physical
terminal geometry is pending. The individual class is the contribution
illustrated to the mating plane. Neither it nor the sum determines a
free connector envelope. A final choice requires actual module identity,
compatible stack, carrier height constraints and mechanical review.

[Evidence dispositions](../../validation/C03A_connector_candidates.csv)
are independent. NVIDIA_CONFIRMED means an explicit SCL listing.
MANUFACTURER_CONFIRMED requires applicable Molex evidence.
REFERENCE_DESIGN_CONFIRMED requires a revision-matched as-fitted record.
CONDITIONAL means configuration-dependent. UNVERIFIED means no sufficient
evidence. INCOMPATIBLE requires a demonstrated conflict. Neither candidate
has been disqualified or selected.

## Controlled evidence

Originals remain private. All four PDFs parsed through every page with
no repair or encryption. Visual checks included SCL p1, DG Figs 3-1–4
and Tables 3-1/2, DS Figs 7-2–5 and TDG Figs 3-4–8. Dimensions are mm
unless labelled otherwise. Dates are source labels, without an assumption
of applicability to the [target FAB](../architecture/TARGET_MODULE.md).

| Key and NVIDIA title | Revision / date | Scope and count | SHA-256 |
| --- | --- | --- | --- |
| SCL · Jetson AGX Orin Series Supported Component List | 20220316 footer | 2 pages, series and developer kit, use module section | `32612b9e9c1c4ea9fca14a0a5a3cc31d9f16540c596da2d9302b8b679b75fea3` |
| DG · Jetson AGX Orin Series Modules Design Guide DG-10653-001 | 1.81 May 2026 | 146 pages, four embedded workbooks, series | `ec8bdadfe7a534cfe7e8eb0cd3a4cf0a103a7df5f5b09b40a2e553c4fa7726a0` |
| DS · NVIDIA Jetson AGX Orin Series Modules Data Sheet DS-10662-001 | 1.81 history June 1 2026 conflicts with September 2025 cover | 57 pages, commercial rows only | `052d20bca6e86fe801c897eeb334959a8e847327300eee300ee8ccc8bf878e6f` |
| TDG · Jetson AGX Orin Series Thermal Design Guide TDG-10943-001 | 1.3 April 17 2025 | 24 pages, commercial Table 2-1 | `db046b4e57999abcb420c87793ab2a6334959ef6f5ac83857793ab84e9900507` |
| STEP · Jetson AGX Orin Module 3D STEP Model | simplified SKU0 export 20230131 | two members, CRC passed, [prior inspection](../../mechanical/A05R2_MODULE_MODEL_INSPECTION.md) | `c2e469b0a5b3dacc49fbc80ac719e2f20b7b329ff5f55e5a89f0d3d3463b864b` |

## Open primary sources

The HTTPS proxy returned CONNECT 403 for the following targeted requests,
including the escalated retry. The running environment enforces restricted
hosts. No Molex PDF sheets were accessible. Revision, release, page count,
hash, dimension standard and exact variants for these documents remain
unknown. Filenames alone have no qualification weight.

* [2048430001_sd.pdf](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/204/204843/2048430001_sd.pdf) and [2034560003_sd.pdf](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/203/203456/2034560003_sd.pdf).
* [2028280001-AS-000 application guide](https://www.molex.com/pdm_docs/as/2028280001-AS-000.pdf) referenced by DG p8.
* Molex product pages for [C5](https://www.molex.com/en-us/products/part-detail/2048430001) and [C8](https://www.molex.com/en-us/products/part-detail/2034560003).
  Obtain the installed-half drawing, approved mating matrix, product
  specification, current derating and qualification reports, applicable
  PCB layout, assembly specification and current lifecycle notices.
* [NVIDIA downloads](https://developer.nvidia.com/embedded/downloads).
  The supplied P3737 A05 20250205 ZIP exceeded the 32 MiB attachment
  transfer limit. Its contents, hash, release and revision differences
  cannot be certified. Two candidate paths on the NVIDIA download host
  returned 404 and a tunnel denial respectively. Neither supplied an archive.
  Request individual BOM, schematic, native layout
  or numbered copper export, assembly and mechanical drawings. Trace
  the fitted reference and suffix from schematic to BOM, then to footprint,
  side, rotation, pad names, registration, stack and mounting hardware.
  Reconcile each revision separately. No as-built inference from the SCL.

## Both candidates · electrical and assembly limits

For each of C5, C8 and the installed half, pitch, terminal technology,
solder interface, substrate restrictions, retention, keying specifications,
mating life, lifecycle, voltage, operating temperature, insulation resistance,
contact resistance, current, simultaneous-load derating, rise and channel
performance are **unknown from manufacturer evidence**. Assembly screws
are a module support requirement. They do not specify connector retention.

DS §§3.1 and 7.1.2 pp17,49 require 7–20 V HV and 4.75–5.25 V MV at
the module. Preserve the RTC hold and exclude Industrial SV. Check voltage
rating, worst-case contact resistance after cycling, current sharing and
return heating with simultaneous load, inrush, ambient and cooling
conditions. The 39 HV and 10 MV pins are counts, never current multipliers.
DS pp8,13 describes USB 3.2 Gen2 and PCIe Gen4 capability. Obtain
part- and stack-specific insertion/return loss, crosstalk and launch
models, reconcile with DG routing budgets including the connector
(DG p60 note 5), then validate the selected channel. No lane, signal,
current or power release follows from mechanical fit.
