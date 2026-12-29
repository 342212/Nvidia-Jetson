"""Regression checks for AS A3 and DG v1.81 arithmetic, in micrometres."""
import unittest

from check_connector_mechanical_stack import calculate, screen, um


class StackTest(unittest.TestCase):
    def test_dg_tables_3_1_and_3_2(self):
        data = calculate()
        for key, low, high in (("C5", 4870, 5530), ("C8", 7870, 8530)):
            with self.subTest(case=key):
                case = data[key]
                self.assertEqual(case["support_range"], [low, high])
                self.assertEqual(case["offsets_LL_LH_HL_HH"], [-130, 130, 270, 530])
                self.assertEqual(case["dg_remaining_sweep_at_high_support"], 970)
                self.assertEqual(case["screen_margins_lower_upper"], [20, -380])
                self.assertEqual(case["illustration_margins_lower_upper"], [70, -330])
                self.assertFalse(case["fixed_spacer_feasible_with_given_tolerances"])
                self.assertEqual(case["screen_status"], "OUTSIDE_DOCUMENTED_RANGE")
                self.assertIsNone(case["electrical_engagement_range"])
                self.assertFalse(case["qualified"])

    def test_limits_are_inclusive_and_not_approval(self):
        case = screen(8000, (4000, 100), (4000, 50), 1500, 150, 200)
        self.assertEqual(case["screen_margins_lower_upper"], [0, 0])
        self.assertEqual(case["screen_status"], "WITHIN_RECOMMENDATION")
        self.assertTrue(case["fixed_spacer_feasible_with_given_tolerances"])
        self.assertFalse(case["qualified"])
        for nominal in (3999, 4001):
            case = screen(8000, (4000, 100), (nominal, 50), 1500, 150, 200)
            self.assertEqual(case["screen_status"], "OUTSIDE_DOCUMENTED_RANGE")

    def test_reference_proximity(self):
        self.assertEqual(calculate()["reference_corner_distance_upper_lower"], [11838, 32238])

    def test_units(self):
        self.assertEqual(um("0.13"), 130)
        for bad in ("-1", "0.0001", "NaN"):
            with self.assertRaises(ValueError):
                um(bad)


if __name__ == "__main__":
    unittest.main()
