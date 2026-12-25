# ORION-X64 · REV-A · AGX Orin 64GB production module

[A and B](SOURCE_REGISTER.md) describe module capabilities. No carrier
features, physical pin assignments or supply designs have been selected.

## Compute and storage

A Table 1 (p. 4) and B Table 1 (pp. 4–5) identify 12 Cortex-A78AE
cores, an Ampere GPU with 2048 CUDA and 64 Tensor cores, two NVDLA 2.0
engines and a PVA v2. The 275 INT8 TOPS headline is a sparse peak.
B gives 138 dense INT8 TOPS. GPU and DLA figures are individual engine
metrics and must not be added to the module total.

The 256-bit LPDDR5 interface serves 64 GB of memory. A specifies 204.8 GB/s
and B reports 204 GB/s. A p. 10's per-pin units need clarification.
Storage includes 64 GB eMMC 5.1 plus separate 64 MB boot and 8 MB secure
key NOR flash. UFS remains excluded pending clarification (C001–C003).

## I/O limits

- A pp. 4 and 13 describe 22 Gen4 PCIe lanes, three USB 3.2 ports,
  four USB 2.0 ports, GbE and one 10 Gb/s XFI. B pp. 5 and 9–10
  restrict endpoint support to the x8 links and show competing UPHY uses.
  The maxima cannot be budgeted as independent resources.
- One multimode display output supports MST. A p. 13 describes two displays.
  The 16 CSI-2 lanes support several groupings (B p. 12). A p. 4 gives
  six cameras or 16 via virtual channels. PHY versions conflict (C004).
- B pp. 6 and 13–19 list SD Card/SDIO, four I2S, two DMIC, one DSPK,
  eight I2C including DP AUX, three SPI, two CAN, PWM, fan and debug.
  The UART count and UART4 locations need resolution (C005–C006).

## Power and envelope

A p. 14 separates 15, 30 and 50 W profiles from MAXN up to 60 W.
B pp. 6–7 list HV 7–20 V, MV nominal 5 V and SV nominal 3.3 V.
Confirm the external role of SV before budgeting supplies (C008).
D37 backup is input only for non-rechargeable cells. These data do
not establish regulator ratings, sequencing or carrier input power.

A p. 4 identifies a 699-pin Molex Mirror Mezz connector. B pp. 6–8
give a 100 × 87.0 × 15.29 mm envelope, four 3.5 mm thermal mounting
holes and a −25 to 80 °C range at the thermal transfer plate. A custom
thermal solution is required. Obtain [controlled drawings and electrical
references](MISSING_REFERENCES.md) before implementation.
