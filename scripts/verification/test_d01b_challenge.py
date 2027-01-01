"""R1 integration probes. Private CSVs and vendor files are not required."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import tempfile
import unittest
from scripts.power.budget import challenge as c


class IndependentChallenges(unittest.TestCase):
    def test_frozen_and_adversarial(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            root = Path(tmp)
            c.freeze(root / "lock")
            result = c.run(root / "lock", root / "first")
            self.assertFalse(result["problems"])
            self.assertEqual(sum(result["metrics"].values()), len(c.expected()))
            for group in ("primary", "independent_outputs"):
                for kind in ("correct_accepted", "incorrect_rejected"):
                    self.assertGreater(result[group]["metrics"][kind], 0)
            self.assertEqual(result["metrics"]["unsupported"], 1)
            self.assertEqual(result["metrics"]["indeterminate"], 1)
            with self.assertRaises(FileExistsError):
                c.run(root / "lock", root / "first")

    def test_mutating_expected_inputs_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            p = Path(tmp) / "frozen"
            c.freeze(p)
            with (p / "expectations.json").open("a") as f:
                f.write(" ")
            with self.assertRaisesRegex(ValueError, "unsealed"):
                c.load_frozen(p)

    def test_crash_is_not_rejection(self):
        labels = dict(a=c.ACCEPT, b=c.REJECT, c=c.REJECT)
        outputs = {
            "a": dict(code=c.REJECT),
            "b": dict(code=c.ACCEPT),
            "c": dict(code="ERROR"),
        }
        result = c.assess(outputs, labels)
        self.assertEqual(len(result["problems"]), 3)
        for metric in ("false_acceptances", "false_rejections", "errors"):
            self.assertEqual(result["metrics"][metric], 1)
        with self.assertRaisesRegex(ValueError, "missing"):
            c.assess({"a": dict(code=c.ACCEPT)}, labels)

    def test_study_registers_cannot_claim_hardware(self):
        q = c.fixture("contact_output")
        self.assertEqual(c.contact(dict(q, request="release")), c.UNSUPPORTED)
        with self.assertRaisesRegex(ValueError, "grounding"):
            c.contact(dict(q, j62="COUNTED"))
        with self.assertRaisesRegex(ValueError, "capacity"):
            c.contact(dict(q, rating="N_TIMES_CATALOGUE"))

    def test_no_nonfinite_agreement(self):
        for a in [float("nan"), float("inf"), -float("inf")]:
            with self.assertRaises(ValueError):
                c.equals(a, a, "invalid")

    def test_real_quadratic_wrong_branch(self):
        # 24 V, 70 milliohm and 233 W give valid roots 23.3 and 0.7 V.
        # Test a consistent full low-branch solution, not just an altered cell.
        row = c.fixture("dc_output")
        i = 233 / 0.7
        row.update(
            terminal_V=0.7,
            current_A=i,
            adapter_W=24 * i,
            feed_W=0.07 * i * i,
            wire_W=0.04 * i * i,
            inlet_W=0.01 * i * i,
            board_W=0.008 * i * i,
            protection_W=0.012 * i * i,
            rating_W=30 * i,
            energy_J=24 * i * 0.02,
        )
        self.assertAlmostEqual(row["adapter_W"], row["feed_W"] + row["bus_W"])
        with self.assertRaisesRegex(ValueError, "branch"):
            c.dc(row)
