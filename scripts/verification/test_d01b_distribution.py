import unittest
from decimal import Decimal as D
from scripts.power.budget.distribution import loop, parallel
from scripts.power.budget.distribution_bounds import boundary, roots, budgets, landing


class Distribution(unittest.TestCase):
    def test_both_wires(self):
        self.assertEqual(loop(2, ".01", ".02", 25)["wire"], D(".06"))
        for bad in [
            (0, 0.01, 0.01),
            (2, 0, 0.01),
            (2, 0.01, 0),
            (2, -1, 0.02),
            (3, 0.01, 0.01),
        ]:
            with self.assertRaises(ValueError):
                loop(*bad, 25)

    def test_synthetic_limit(self):
        self.assertEqual(boundary(24, 120, 0)["current_A"], 5)
        self.assertEqual(boundary(24, 120, 0)["low_V"], "NA")

    def test_static_limit(self):
        self.assertEqual(boundary(24, 1440, ".1")["branch"], "FOLD_NO_MARGIN")
        self.assertEqual(boundary(24, 1441, ".1")["branch"], "INFEASIBLE")
        self.assertGreater(boundary(24, "1439.999999", ".1")["slope_A_W"], 100)

    def test_inversion(self):
        r = list(roots())
        self.assertEqual(len(r), 511)
        self.assertTrue(all(z["high_V"] > z["low_V"] for z in r[:504]))

    def test_hot_wire(self):
        self.assertGreater(
            loop(2, ".01", ".01", 50)["wire"], loop(2, ".01", ".01", 25)["wire"]
        )

    def test_dispersion(self):
        r = parallel("2.4", [".01"] + [".03"] * 9)
        self.assertAlmostEqual(r["peak_A"], D(".6"))
        self.assertAlmostEqual(r["sum_A"], D("2.4"))

    def test_contact_budget(self):
        mv = next(r for r in landing() if r["id"] == "MV-25-1.25-20-0")
        self.assertEqual(mv["path_screen_V"], D(".021"))
        self.assertEqual(mv["remainder_before_other_errors_V"], D(".229"))
        self.assertEqual(mv["actual_allowance_V"], "UNKNOWN")

    def test_feed_budget(self):
        r = next(z for z in budgets() if z["id"] == "REG-19-192-25-18")
        self.assertEqual(r["maximum_loop_ohm"], D(".09375"))
        self.assertEqual(r["conditional_margin_ohm"], D(".02375"))
