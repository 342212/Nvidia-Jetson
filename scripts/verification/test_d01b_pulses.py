"""D01-B-R1 CP6. Analytic oracles and malformed event checks, no private inputs."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "power/budget"))
import pulses as p


class PulseChecks(unittest.TestCase):
    def test_reserve_and_period(self):
        # 20 ms on and 80 ms off at 192 W. Ideal duty mean exactly 213.6 W.
        r = p.periodic(0.020, 192, 5, 1)
        self.assertAlmostEqual(r["delivered_mean_W"], 213.6)
        self.assertAlmostEqual(r["reserve_margin_W"], -27)
        self.assertAlmostEqual(r["recharge_margin_J"], 2.64)
        self.assertAlmostEqual(r["repetition_Hz"], 10)
        self.assertEqual(p.periodic(0.020, 192, 2, 0.9)["sustainable_energy"], "NO")
        self.assertLess(p.periodic(0.01, 240, 100, 0.9)["recharge_margin_J"], 0)

    def test_failed_pulse_input(self):
        for row in [
            (0, 120, 2, 0.9),
            (0.02, 240, 1, 0.9),
            (0.02, 120, 2, 1.01),
            (0.02, 300, 2, 0.9),
        ]:
            self.assertRaises(ValueError, p.periodic, *row)

    def test_repeated_ideal_interruption(self):
        # I = P/V. No ESR, stored energy falls by exactly 2.4 J.
        a = p.event(120, 24, r=0)
        self.assertAlmostEqual(a["end_open_V"] ** 2, 24**2 - 2 * 2.4 / 0.04)
        self.assertAlmostEqual(a["ESR_J"], 0)
        self.assertAlmostEqual(a["available_s"], 0.04 * (24**2 - 16**2) / (2 * 120))

    def test_fold_and_recovery(self):
        for row in [
            (300, 0.04, 0.5, 19, 16),
            (240, 0.04, 0.02, 16, 16),
            (240, 0, 0.02, 24, 16),
        ]:
            self.assertRaises(ValueError, p.available, *row)
        self.assertRaises(ValueError, p.repeat, 240, 1, -0.02)
        self.assertRaises(ValueError, p.repeat, 240, 0, 0.1)

    def test_rearm(self):
        first, second = p.repeat(240, 5, 0.02)
        self.assertEqual(first["full_interval"], "YES")
        self.assertEqual(second["full_interval"], "UVLO")
        self.assertAlmostEqual(
            first["end_open_V"] + 5 * 0.02 / 0.04, second["start_open_V"]
        )
        self.assertAlmostEqual(second["end_terminal_V"], 16)
        self.assertAlmostEqual(second["end_open_V"], 16 + 0.02 * 240 / 16)
        self.assertTrue(all(x["start_open_V"] == 24 for x in p.repeat(240, 5, 0.5)))

    def test_discontinuous_time(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "hold_8000"
            f.mkdir()
            (f / "wave.tsv").write_text("time v(out)\n0 24\n0.02 16\n")
            self.assertRaises(ValueError, p.fit, Path(d), "hold")
