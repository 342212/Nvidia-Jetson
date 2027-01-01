"""D01-B independent physical identities and malformed output controls.

Predeclared controls, separate from the blind comparison of the D01-B engine.
All hardware values are synthetic. No private files are loaded.
"""

import sys, math, unittest
from pathlib import Path

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "scripts/power/budget"))
import transients as tr


class BridgeChecks(unittest.TestCase):
    def test_ideal_energy(self):
        a = tr.hold(240, 0.02, 24, 16)
        self.assertAlmostEqual(a["nominal_F"], 0.03, places=12)
        self.assertAlmostEqual(a["terminal_J"], 4.8, places=12)
        self.assertEqual(a["dissipated_esr_J"], 0)

    def test_double_energy_mutation(self):
        a = tr.hold(240, 0.02, 24, 16)
        wrong = a["terminal_J"] / (24**2 - 16**2)
        self.assertFalse(math.isclose(wrong, a["nominal_F"], rel_tol=1e-10))
        self.assertAlmostEqual(wrong * (24**2 - 16**2) / 2, 2.4, places=12)

    def test_interval(self):
        for v0, v1, t, r in [
            (24, 24, 0.02, 0),
            (19, 20, 0.02, 0),
            (19, 18, 0.02, 0.1),
            (24, 3, 0.02, 0.2),
            (24, 16, 0, 0),
        ]:
            with self.assertRaises(ValueError):
                tr.hold(240, t, v0, v1, esr_ohm=r)

    def test_invalid(self):
        for p, eff, r, f in [
            (-1, 0.9, 0.02, 0.8),
            (240, 0, 0, 1),
            (240, 1.01, 0, 1),
            (240, 0.9, -0.01, 1),
            (240, 0.9, 0.01, 1.1),
            (240, 0.9, 0, 0),
            (float("nan"), 0.9, 0, 1),
        ]:
            with self.assertRaises(ValueError):
                tr.hold(p, 0.02, 24, 16, eff, r, f)

    def test_quadrature(self):
        # Integrate dt = C dx / i using the open voltage x as coordinate.
        n = 4096
        for r in (0.02, 0.04):
            a = tr.hold(240, 0.02, 24, 16, 0.9, r, 0.8)
            dx = (24 - a["final_open_V"]) / n
            q = dx * a["effective_F"]
            t = heat = 0.0
            P = 240 / 0.9
            for j in range(n):
                x = 24 - (j + 0.5) * dx
                i = (x - math.sqrt(x * x - 4 * r * P)) / (2 * r)
                t += q / i
                heat += r * i * q
            self.assertAlmostEqual(t, 0.020, delta=1e-10)
            self.assertAlmostEqual(heat, a["dissipated_esr_J"], delta=1e-9)
            self.assertAlmostEqual(
                a["initial_terminal_V"] + r * a["start_current_A"], 24, places=12
            )
            self.assertAlmostEqual(a["end_current_A"] * 16, P, places=12)

    def test_capacitance_monotonicity(self):
        def calc(eta=0.9, r=0.02, f=0.8, y=16):
            return tr.hold(240, 0.02, 24, y, eta, r, f)["nominal_F"]

        self.assertTrue(
            all(
                x > calc()
                for x in (calc(eta=0.85), calc(r=0.04), calc(f=0.6), calc(y=18))
            )
        )

    def test_recharge(self):
        for p in tr.pulse_rows():
            dt = p["duration_s"]
            self.assertEqual(p["increment_J"], 60 * dt)
            if p["baseline_W"] == 240:
                self.assertEqual(p["min_recovery_s"], "NO_SPARE")
            else:
                t = p["min_recovery_s"]
                self.assertAlmostEqual(
                    (p["energy_J"] + p["baseline_W"] * t) / (dt + t), 240, places=10
                )

    def test_response(self):
        b = tr.bridge_rows()
        self.assertEqual(len({r["id"] for r in b}), 7 * 8 * 9)
        events = tr.early_rows(b)
        self.assertTrue(all(0 < r["lead_after_delay_s"] < 0.02 for r in events))
        self.assertTrue(all(r["remaining_deliverable_J"] < 4.8 for r in events))
        self.assertLess(
            events[1]["lead_after_delay_s"], events[0]["lead_after_delay_s"]
        )
        self.assertTrue(all(r["delivered_J"] <= 4.8 for r in tr.shed_rows()))
        for r in tr.charge_rows(b):
            self.assertAlmostEqual(
                r["fresh_F"] * 24, r["charger_A"] * r["min_charge_s"], places=12
            )

    def test_output_guards(self):
        good = [(0.0, 23.0), (0.001, 23.0), (0.002, 23.0)]
        tr.verify_wave("path", good, 0.001)
        for bad in [
            [],
            good[:-1],
            good[:1] + good[2:],
            good[::-1],
            good[:-1] + [(0.002, float("nan"))],
            good[:-1] + [(0.002, 23.01)],
            good + good[-1:],
        ]:
            with self.assertRaises(ValueError):
                tr.verify_wave("path", bad, 0.001)

    def test_unknown_fixture(self):
        with self.assertRaises(ValueError):
            tr.analytic("vendor", 0.0)

    def test_inputs(self):
        rows = tr.read(root / "engineering/power/budget/TRANSIENT_INPUTS.csv")
        self.assertEqual(len({r["id"] for r in rows}), len(rows))
        self.assertTrue(all(None not in r and all(r.values()) for r in rows))
        self.assertTrue(
            all(
                r["classification"]
                in {
                    "SENSITIVITY_CASE",
                    "REFERENCE_DESIGN_OBSERVATION",
                    "ENGINEERING_ASSUMPTION",
                }
                for r in rows
            )
        )
