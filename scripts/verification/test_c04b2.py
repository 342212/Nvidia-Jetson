"""Unpopulated manufacturer checks. No real supplier CAD required."""

import unittest
from fractions import Fraction as Q
from c04b2 import source, electrical as e


class Source(unittest.TestCase):
    def test_linked(self):
        for series in ["203456", "204843"]:
            source.identity(series=series)
        self.assertEqual(len(source.register()), 75)

    def test_revision(self):
        self.assertRaisesRegex(ValueError, "revision", source.identity, rev="A3")

    def test_unknown_family(self):
        self.assertRaisesRegex(ValueError, "series", source.identity, series="203457")

    def test_stale(self):
        self.assertRaisesRegex(ValueError, "stale", source.identity, sha="0" * 64)

    def test_reversed(self):
        self.assertRaisesRegex(
            ValueError,
            "bounds",
            source.bounds,
            dict(minimum="31", maximum="19", nominal="25"),
        )

    def test_strict(self):
        t = source.register()
        self.assertEqual(
            [t[k]["relation"] for k in ("V", "DWL", "CONT", "INT8", "INT9")],
            ["<", "<", "≤", "<", "<"],
        )


class Electrical(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(e.cap(1), Q(3, 4))
        self.assertEqual(e.cap(2), Q(6, 5))
        self.assertEqual(e.rise(1, Q(3, 4), "GGSSGG_outer_center_SS"), 30)

    def test_units(self):
        self.assertEqual(e.path(Q(1, 2), 40), (Q(1, 50), Q(1, 100)))
        self.assertEqual(e.path(Q(50, 10**6), 40), (Q(2, 10**6), Q(1, 10**10)))

    def test_aggregate(self):
        self.assertRaisesRegex(ValueError, "aggregate", e.cap, 1, "connector")

    def test_copper(self):
        for value in [0, 1.5, 3, True]:
            self.assertRaisesRegex(ValueError, "copper", e.cap, value)

    def test_milliohm(self):
        self.assertRaisesRegex(ValueError, "unit", e.ohms, 30, "Ω")

    def test_sharing(self):
        for n, k in [(0, 1), (11, 1), (10, 0), (10, 10), (1, 2)]:
            self.assertRaises(ValueError, e.share, "SYS_VIN_MV", 6, n, k)

    def test_denied(self):
        for g in ["GND", "J62", "H40", "SYS_VIN_SV", "RSVD"]:
            self.assertRaisesRegex(ValueError, "return", e.share, g, 6, 1, 1)

    def test_no_extrapolation(self):
        self.assertRaisesRegex(
            ValueError, "thermal", e.rise, 1, 1, "GGSSGG_outer_center_SS"
        )
        self.assertRaisesRegex(ValueError, "thermal", e.rise, 2, Q(6, 5), "full")

    def test_nonuniform(self):
        self.assertEqual(e.share("SYS_VIN_MV", 6, 10, Q(3, 2)), (Q(9, 10), Q(17, 30)))
        self.assertEqual(
            e.row("SYS_VIN_MV", 6, 10, Q(3, 2), 40, 1)[8:11], [36, Q("32.4"), 148]
        )

    def test_screen(self):
        self.assertEqual(
            [e.row("SYS_VIN_MV", 6, n, 1, 30, 1)[-2] for n in (10, 8, 5)],
            ["BELOW", "AT", "ABOVE"],
        )
