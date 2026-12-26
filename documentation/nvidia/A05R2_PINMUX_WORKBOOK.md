# Orin pinmux workbook · static inspection

Orin_Jetson_Series_Pinmux_Config_Template.xlsm has no core title, separate
document number or core version. Customer-Readme B25:D25 records revision
2.2 on 2026-10-30, documenting visibility of wake and GPIO fields. A11
calculates MAX(C12:C26) and Jetson_AGX_Orin B3 references A11. The cache
rounds to 2.2. These dates are workbook evidence only. No commercial SKU
or FAB selector or Jetson Linux release compatibility was established.

| Sheet | State | Declared extent | Formulas | Nonempty caches | Error cells |
| --- | --- | --- | ---: | ---: | ---: |
| E2421_E2425_SLT_Pinmux_Config | hidden | A1:BH1138 | 24234 | 24234 | 22398 |
| Customer-Readme | visible | A10:G38 | 1 | 1 | 0 |
| Jetson_AGX_Orin | visible | A1:BL1138 | 1532 | 1469 | 0 |
| T234_Chip_Down_Pinmux_Template | hidden | A1:BI1138 | 24327 | 24327 | 21967 |

Read-only openpyxl with link retention off and independent OOXML inspection
confirmed four sheets and VBA content. No macros, links, formula evaluations
or workbook saves. No external relationships detected. A cache may be stale
or legitimately empty. Hidden sheets contain cached #REF! errors. Of 197
defined names, 49 are global and 46/56/46 local to the first, third and
fourth sheets. 59 contain #REF!, including local names on the module sheet.
The module scope maps Customer_Usage to AS7, Customer_Usage_Checker to AL7,
Tristate to AI7 and Wake_Pin to AV7. Check scope before interpreting names.

## Module data

Use the [field map](../../engineering/requirements/A05R2_PINMUX_FIELDS.csv)
for Jetson_AGX_Orin rows 6–8. Column A contains 389 distinct contact IDs.
383 labels match the PIN list literally. Six match legacy names in PIN
column E only. Treat those as reserved pending clarification. The remaining
310 contacts are outside this subset. Never join by SoC package location BK.

| Contact | Module row | GPIO / domain | POR | Supplied usage context |
| --- | ---: | --- | --- | --- |
| H6 | 181 | GPIO3_PF.00 / vddio_eqos | z | EQOS_RD2 available, template unused |
| L6 | 134 | GPIO3_PG.07 / vddio_g4 | pd | Card detect alternate, supplied GPIO input with pull-up |
| L48 | 139 | GPIO3_PH.04 / vddio_g4 | pd | UD3_RXD alternate, kit GPIO output |
| L49 | 141 | GPIO3_PH.06 / vddio_g4 | pu | UD3_CTS alternate, kit GPIO output |
| H48 | absent | No module row | unknown | BK115 refers to package H48 on module F51 |

For example, AF139 derives a group from usage and functions, AH139 derives
bias, AI:AK concern tristate/input/GPIO initialization and AR combines
AL:AQ. The cached AF139 value GPIO_PH4 does not select UART4 for ORION.
POR and programmed states differ. Check PIN L/M/N and DG Table 15-1
for direction limits, especially buffered strap outputs. L10 row 127
is FORCE_RECOVERY_N. K53, L5 and L4 rows 102, 138 and 140 carry strap
associations. Respect DG chapter 19, including J62, even for reserved labels.
Rows 191–192 show G7/L15 DMIC2 alternatives.

Review the [discrepancies](../../engineering/requirements/A05R2_PINMUX_DISCREPANCIES.csv)
before reuse. No generated configuration is qualified. Obtain compatible
BSP instructions and vendor clarification of broken references and legacy
labels before relying on recalculation or a generated pinmux.
