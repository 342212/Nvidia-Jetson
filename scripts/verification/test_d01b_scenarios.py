"""Scenario pairing, dependencies and nonconcurrent operating windows."""

import unittest
from scripts.power.budget import scenarios as s


class ScenarioChecks(unittest.TestCase):
    def setUp(self):
        self.c = s.read(s.A / "OPERATING_SCENARIOS.csv")
        self.m = s.read(s.A / "SIMULTANEITY_MATRIX.csv")
        self.r = s.read(s.A / "LOAD_REGISTER.csv")
        self.d = {(r["scenario"], r["id"]): r for r in self.m}

    def reject(self):
        self.assertRaises(ValueError, s.validate, self.c, self.m, self.r)

    def test_all_pairs(self):
        self.assertTrue(s.validate(self.c, self.m, self.r))
        self.assertEqual(len(self.d), len(self.r) * 31)
        self.assertEqual(
            {r["id"] for r in s.read(s.A.parent / "POWER_SEQUENCE_STATES.csv")},
            {item for c in self.c for item in c["path"].split()},
        )
        self.assertEqual(
            {r["id"] for r in self.c if r["feed"] == "STORAGE"}, {"S19", "S20"}
        )

    def test_duplicate(self):
        self.m.append(self.m[-1])
        self.reject()

    def test_io_before_permission(self):
        self.c[1]["active"] += " SSD2"
        self.reject()

    def test_native_display_conflict(self):
        self.c[11]["active"] += " HDMI"
        self.reject()

    def test_crossover(self):
        self.c[10]["active"] += " SINK"
        self.reject()

    def test_missing_hub(self):
        self.c[10]["active"] = self.c[10]["active"].replace("USB_HUB", "")
        self.reject()

    def test_impossible_fanout(self):
        self.c[12]["class"] = "B"
        self.reject()

    def test_transition_bypass(self):
        self.c[2]["path"] = "REQUEST INIT"
        self.reject()

    def test_off_power(self):
        self.d["S01", "FAN2"]["high_W"] = "1"
        self.reject()

    def test_start_stall_exclusive(self):
        self.assertEqual(self.d["S15", "FAN1"]["mid_W"], "6")
        self.assertEqual(self.d["S25", "FAN1"]["mid_W"], "9")
        self.assertEqual(self.d["S25", "FAN2"]["mid_W"], "6")
        self.assertEqual(self.d["S17", "USB_C1"]["activation"], "OFF")
        self.assertEqual(self.d["S13", "PCIE_SWITCH"]["activation"], "ON")
        self.assertEqual(self.d["S12", "PCIE_SWITCH"]["activation"], "OFF")
