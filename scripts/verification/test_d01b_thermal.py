from scripts.power.budget.thermal import thermal, limit
from scripts.power.budget.model import budget, D
from unittest import TestCase


class HeatChecks(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = list(budget())
        cls.x = next(
            r
            for r in cls.cases
            if r["scenario"] == "S12"
            and r["point"] == "high"
            and r["voltage_V"] == 19
            and r["temperature_C"] == 50
        )

    def test_excludes_exports(self):
        t = thermal(self.x, 12)
        self.assertAlmostEqual(
            t["enclosure_heat_W"],
            self.x["adapter_W"] - D("74.5") - self.x["wire_W"],
            places=20,
        )
        self.assertEqual(t["local_consumers_ex_fans_W"], D("53.45"))

    def test_double_count(self):
        with self.assertRaises(ValueError):
            thermal(self.x | {"carrier_W": self.x["carrier_W"] + 12}, 12)

    def test_fan_limit(self):
        with self.assertRaises(ValueError):
            thermal(self.x, 100)

    def test_absent_module(self):
        self.assertEqual(limit(0, 50), "NA")

    def test_unbalanced(self):
        self.assertAlmostEqual(float(limit(60, 50, jp=".77")), 7 / 150)
        self.assertLess(limit(60, 50, 5, ".77"), 0)

    def test_tdg_screen(self):
        self.assertEqual(limit(50, 50, target=97), D(".58"))

    def test_ambient(self):
        for t in [-1, 51]:
            with self.assertRaises(ValueError):
                limit(60, t)

    def test_derived_power(self):
        for r in self.cases:
            t = thermal(r)
            self.assertEqual(t["actual_heat_W"], "UNKNOWN")
            self.assertAlmostEqual(
                sum(t[k + "_heat_W"] for k in ("MV", "HV", "AO", "IO")),
                t["bias_W"] + t["conversion_W"],
                places=18,
            )
            if r["feed"] == "STORAGE":
                self.assertAlmostEqual(
                    t["enclosure_heat_W"], t["bus_W"] - t["external_W"], places=18
                )
