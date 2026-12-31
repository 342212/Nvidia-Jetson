"""Load ownership, dimensional and evidence checks independent of private files."""

import unittest
from scripts.power.budget import inventory as inv


class LoadChecks(unittest.TestCase):
    def setUp(self):
        self.rows = inv.read(inv.A / "LOAD_REGISTER.csv")
        self.by = {r["id"]: r for r in self.rows}

    def test_commercial(self):
        self.assertTrue(inv.validate(self.rows))
        self.assertEqual(
            [self.by[k]["required_voltage"] for k in ["CPU_HV", "CPU_MV", "BACKUP"]],
            ["EL012", "EL013", "EL015"],
        )
        self.assertFalse(any("SYS_VIN_SV" in str(r) for r in self.rows))

    def test_sheet_reconciliation(self):
        sheets = inv.read(inv.A / "LOAD_COVERAGE.csv")
        self.assertEqual(sheets, inv.coverage(self.rows))
        self.assertEqual(
            {s["subsystem"] for s in sheets}, {f"SUB-{i:02}" for i in range(1, 42)}
        )
        self.assertEqual({n for s in sheets for n in s["linked"].split()}, set(self.by))

    def test_peripheral_counts(self):
        for prefix, count in {
            "USB_A": 4,
            "USB_C": 2,
            "FAN": 2,
            "SSD": 2,
            "CAN": 2,
            "RS485": 2,
            "CAM": 4,
        }.items():
            self.assertEqual(
                sum(
                    r.startswith(prefix) and r[len(prefix) :].isdigit() for r in self.by
                ),
                count,
            )

    def test_missing_mandatory(self):
        self.rows.remove(self.by["CPU_MV"])
        self.assertRaises(ValueError, inv.validate, self.rows)

    def test_duplicate_consumer(self):
        self.by["SSD2"]["consumer"] = self.by["SSD1"]["consumer"]
        self.assertRaises(ValueError, inv.validate, self.rows)
        self.assertRaises(ValueError, inv.validate, self.rows + [self.rows[1]])

    def test_wrong_rail(self):
        self.by["CPU_MV"]["rail"] = "HV"
        self.assertRaises(ValueError, inv.validate, self.rows)

    def test_assumption_promotion(self):
        self.by["USB_C2"]["classification"] = "VERIFIED_REQUIREMENT"
        self.assertRaises(ValueError, inv.validate, self.rows)

    def test_unknown_zero(self):
        self.by["SSD1"]["standby_W"] = "0"
        self.assertRaises(ValueError, inv.validate, self.rows)

    def test_no_hidden_counting(self):
        self.assertTrue(
            all(r["ownership"] == "LOAD" or r["mid_W"] == "UNKNOWN" for r in self.rows)
        )
        self.assertEqual(
            [r["id"] for r in self.rows if r["ownership"] == "RESERVE"], ["FUTURE"]
        )
        self.assertEqual(
            [r["id"] for r in self.rows if r["ownership"] == "INDEPENDENT"], ["BACKUP"]
        )
        self.assertTrue(
            all(r["continuous_W"] == r["peak_W"] == "UNKNOWN" for r in self.rows)
        )

    def test_profile_screen(self):
        self.assertEqual(
            [
                sum(float(self.by[k][p]) for k in ["CPU_MV", "CPU_HV"])
                for p in inv.WATTS
            ],
            [30, 50, 60],
        )
        self.assertEqual(self.by["CPU_MV"]["classification"], "SENSITIVITY_CASE")
