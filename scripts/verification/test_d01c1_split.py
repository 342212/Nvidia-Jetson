import unittest
from fractions import Fraction as F
from d01c1.split import interval, calc, array


class RailWindows(unittest.TestCase):
    def test_no_normal_current(self):
        self.assertIsNone(interval(60, F(12), F(5), F("1.25"), 20))

    def test_nominal(self):
        r = calc(*map(F, ["60", ".8", "12", "5", "1.25", "20", ".03", ".85", ".85"]))
        self.assertEqual((r["HV_A"], r["MV_A"], r["return_A"]), (4, F(12, 5), F(32, 5)))
        self.assertEqual(r["MV_peak_drop_V"], F(".021"))
        self.assertEqual(r["fixture_only_lower"], F(".5"))
        self.assertAlmostEqual(float(r["contact_W"]), 0.09137004, 8)
        self.assertEqual(r["simultaneous_operating_alpha"], "UNKNOWN")

    def test_joint_constraint(self):
        self.assertFalse(interval(F(60), F(12), F(5), 1, 20, (F(2), F(2), F(10))))
        self.assertEqual(
            interval(F(60), F(12), F(5), 1, 20, (F(4), F(3), F(10))),
            (F(".75"), F(".8")),
        )
        self.assertEqual(
            interval(F(60), F(12), F(5), 1, 20, (F(10), F(8), F(6)))[0], F(6, 7)
        )

    def test_concentration(self):
        self.assertGreater(
            array(F(6), 10, F("1.25"), F(".03"))[1], array(F(6), 10, F(1), F(".03"))[1]
        )
        for a in (-1, 0, 1, 2):
            with self.assertRaises(ValueError):
                calc(F(60), F(a), 12, 5, F("1.25"), 20, F(".03"), F(".85"), F(".85"))
