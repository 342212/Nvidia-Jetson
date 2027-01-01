"""Blind D01-B control and sensitivity checks. No production qualification."""

import sys
import unittest
import tempfile
from pathlib import Path
from decimal import Decimal as D
from contextlib import redirect_stdout
import io

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "power/budget"))
import independent as ref


class BlindPowerTests(unittest.TestCase):
    def setUp(self):
        self.empty = dict.fromkeys(ref.RAILS, 0)
        self.mixed = dict(INPUT=1, AO=2, IO=31, HV=36, MV=10)

    def test_cpl_high_branch(self):
        # I=5 A in 70 mΩ from 24 V exactly serves 118.25 W.
        p = ref.oracle(dict(self.empty, INPUT=118.25))
        self.assertEqual((p["current_A"], p["feed_W"], p["rating_W"]), (5, 1.75, 150))
        self.assertEqual(p["bias_W"], 0)

    def test_knee(self):
        self.assertEqual(ref.feed_current(D(100), D(20), D(1)), 10)
        with self.assertRaises(ValueError):
            ref.feed_current(D("100.01"), D(20), D(1))

    def test_reserve_threshold(self):
        # Source at 24 V and 8 A. Receiver sees exactly 187.52 W.
        out = ref.oracle(dict(self.empty, INPUT="187.52"))
        self.assertAlmostEqual(out["margin_W"], 0)
        self.assertEqual(out["adapter_W"], 192)

    def test_uniform_with_shared_ground(self):
        p = ref.oracle(self.mixed, k=1)
        # Three distinct 30 mΩ / N parallel arrays, two forward, one common return.
        self.assertAlmostEqual(p["contact_W"], 0.03 * (9 / 39 + 4 / 10 + 25 / 20))
        self.assertEqual(p["bias_W"], 0.60)
        self.assertAlmostEqual(p["bus_W"], 1 + (79 + p["contact_W"]) / 0.9 + 0.6)

    def test_monotonicity(self):
        p = ref.oracle(self.mixed)
        for change in [dict(k=1.5), dict(temp=50), dict(v=19), dict(eta=0.85)]:
            self.assertGreater(
                ref.oracle(self.mixed, **change)["adapter_W"], p["adapter_W"]
            )
        self.assertGreater(
            ref.oracle(dict(self.mixed, IO=32))["adapter_W"], p["adapter_W"]
        )

    def test_indeterminate(self):
        self.assertIsNone(ref.oracle(dict(self.mixed, IO=None)))
        with self.assertRaises(KeyError):
            ref.oracle({"IO": 1})

    def test_ideal_energy(self):
        ideal = ref.bridge(1, 0, 1)
        self.assertAlmostEqual(ideal["nominal_F"], 0.03)
        self.assertAlmostEqual(ideal["delivered_J"], 4.8)
        self.assertGreater(
            ref.bridge(0.9, 0.02, 0.5832)["nominal_F"], 0.03 / 0.9 / 0.5832
        )

    def test_scoring_mutants(self):
        controls = dict(
            a=dict(expected="ValueError"),
            b=dict(expected="numeric", outputs={"Y": 1}),
            c=dict(expected="numeric", outputs={"Y": 1}),
            d=dict(expected="ValueError"),
        )
        incorrect = dict(
            a=dict(status="numeric"),
            b=dict(status="ValueError"),
            c=dict(status="numeric", outputs={"Y": "NaN"}),
            d=dict(status="RuntimeError"),
        )
        result = ref.challenge(controls, incorrect)["counts"]
        for key in [
            "false_acceptances",
            "false_rejections",
            "numerical_mismatch",
            "unsupported",
        ]:
            self.assertEqual(result[key], 1)
        self.assertEqual(result["correct_accepted"] + result["incorrect_rejected"], 0)

    def test_frozen_and_primary(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            p = Path(tmp)
            self.assertEqual(ref.freeze(p), ref.FROZEN)
            ref.controls(p)
            with (p / "expected.json").open("a") as f:
                f.write(" ")
            with self.assertRaises(ValueError):
                ref.expectations(p / "expected.json")

    def test_distribution_controls(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            p = Path(tmp)
            ref.save(p / "sharing.json", ref.sharing_cases())
            ref.sharing_check(p)

    def test_scenario_independent(self):
        repo = Path(__file__).resolve().parents[2]
        meta, table = ref.snapshot_tables(repo / "engineering/power/budget")
        self.assertEqual(set(meta), set(table))
        self.assertEqual(meta["S13"]["class"], "C")
        self.assertEqual(meta["S19"]["feed"], "STORAGE")
