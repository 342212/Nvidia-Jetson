# D01-B · Ultimate performance study

Owner ABDERRAHIM AKABL · ORION-X64 REV-A · Commercial AGX Orin 64GB. Owner instruction D01-B §3 supersedes the D01-A stop for this study alone. The input text digest is in [recovery](../../../project-management/D01B_RECOVERY.md). All entries below are OWNER_DESIGN_TARGET, captured for analysis. Supply capability, implemented modes and device performance remain unverified. Numeric points are in [the parameter register](ENGINEERING_ASSUMPTIONS.csv).

| ID | Scope | Target and verification |
|---|---|---|
| G11 | Adapter DC terminals | Regulated 24 V, study 19–28 V and up to 2 m each way. 240 W continuous and 300 W conditional peak. Duration and repetition UNKNOWN. Measure regulation, overload, cable and return under load. Require polarity, OV, UV, short and inrush protection, loss detection, controlled shutdown and input telemetry. USB-C input and external UPS are future options. No concurrent feed or automatic transfer. |
| G12 | Module connector | Maximum officially supported performance, continuous 24 h/day. Check cold and warm boot, firmware, recovery, standby, wake, idle, sustained compute, simultaneous IO, shutdown, emergency, removal, watchdog and RTC. Order code, FAB and BSP applicability UNKNOWN. Verify measured per-rail waveforms for each supported profile. |
| G13 | Functional loads | 2 M-key NVMe, 1 E-key wireless, 1 each 10GbE and GbE, 4 USB-A SuperSpeed, 2 multifunction USB-C, DP and HDMI capability, up to 4 CSI cameras, 1 external PCIe, 2 CAN and 2 RS-485, UART/SPI/I²C/GPIO expansion, 2 PWM fans, voltage/current/temperature sensing. Roles, device models, slot power and lane allocations open. Prove resource combinations before crediting them. Reserve 25% once at adapter output. |
| G14 | Enclosure and interruption | Ventilated metal enclosure, active cooling, 0–50 °C external ambient, continuous duty. Detect fan failure and overtemperature, monitor temperature, shed load and shut down safely. Qualify with blocked inlet and failed fans. Study 20 ms interruption separately from software shutdown, storage flush and extended UPS service. |

All targets apply to that ambient interval unless specifically varied. No owner selection releases Gate 8 FAIL or Gate 9 HOLD. No production net or component choice follows.
