"""Commercial synthetic flow and failure-mode tests with hand-derived cases."""

import unittest
from scripts.power.budget import model as m
from decimal import Decimal as D


class FlowTest(unittest.TestCase):
    def setUp(self):
        self.q = dict.fromkeys(m.RAILS, 0)

    def test_empty_active(self):
        self.assertEqual(m.solve(self.q)["adapter_W"], 0)

    def test_converter(self):
        z = m.solve(self.q | {"IO": 8}, eta=0.8)
        self.assertEqual(
            (z["conversion_W"], z["bus_W"], z["bias_W"]), (2, D("10.15"), D(".15"))
        )

    def test_unknown(self):
        self.assertIsNone(m.solve(self.q | {"IO": None}))

    def test_excluded(self):
        with self.assertRaises(ValueError):
            m.solve(self.q | {"SYS_VIN_SV": 1})

    def test_independent_stage(self):
        self.assertEqual(m.solve(self.q | {"INPUT": 17})["bus_W"], 17)

    def test_invalid(self):
        for x in [0, -1, 1, 1.001]:
            with self.assertRaises(ValueError):
                m.solve(self.q, eta=x)

    def test_limit(self):
        # 10 A from 24 V with 100 mohm gives 230 W at receiving plane.
        z = m.solve(self.q | {"INPUT": 230}, wire=0.07)
        self.assertEqual(
            (z["current_A"], z["feed_W"], z["adapter_W"], z["rating_W"]),
            (10, 10, 240, 300),
        )
        self.assertEqual(z["expansion_W"], -48)

    def test_sharing(self):
        z = m.solve(self.q | {"HV": 12, "MV": 5}, rc=0.03, k=1)
        self.assertEqual(z["return_W"], D(".006"))
        self.assertEqual(z["MV_contact_W"], D(".006"))
        self.assertAlmostEqual(z["HV_contact_W"], D(".003") + D(".03") / 39)

    def test_boundary(self):
        z = m.solve(self.q | {"INPUT": 30}, wire=0, rc=0)
        self.assertEqual(z["wire_W"], 0)
        self.assertGreater(z["feed_W"], 0)

    def test_monotone(self):
        v = [m.solve(self.q | {"IO": p})["adapter_W"] for p in m.POINTS]
        self.assertEqual(sorted(set(v)), v)

    def test_infeasible(self):
        for p in (100, 101):
            with self.assertRaises(ValueError):
                m.feed(p, 20, 1)

    def test_storage(self):
        z = m.solve(self.q | {"AO": 10}, storage=True)
        self.assertTrue(z["bus_W"] > 10 and z["adapter_W"] == "NA")

    def test_balance(self):
        for z in m.budget():
            self.assertEqual(z["actual_W"], "UNKNOWN")
            self.assertAlmostEqual(
                z["bus_W"], sum(z[k + "_up_W"] for k in m.RAILS), places=20
            )
            if z["feed"] == "ADAPTER":
                self.assertAlmostEqual(
                    z["adapter_W"], z["bus_W"] + z["feed_W"], places=20
                )
