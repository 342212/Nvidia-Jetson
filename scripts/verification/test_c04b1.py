"""Unpopulated controls. Use the same gate with private evidence via -m c04b1.controls."""

import unittest, hashlib
from pathlib import Path
from c04b1.controls import baseline, challenges, validate, conflicting
from c04b1.tolerances import solve, calculate


class B1(unittest.TestCase):
    def test_frozen(self):
        self.assertEqual(
            hashlib.sha256(
                Path(__file__)
                .with_name("c04b1")
                .joinpath("expectations.json")
                .read_bytes()
            ).hexdigest(),
            "23b61b804858359ed6c55bad7283271cf399a9df63cec5f89bfb9db430030c6c",
        )

    def test_shared(self):
        self.assertEqual(
            solve(
                [
                    ("b", 1, 4000, -100, 200),
                    ("b", -1, 4000, -100, 200),
                    ("z", -1, 1, -4, 5),
                ]
            ),
            (-1, -6, 3),
        )

    def test_sign(self):
        with self.assertRaises(ValueError):
            solve([("b", 1, 4000, 100, 100)])

    def test_corners(self):
        result = calculate()
        self.assertEqual(
            sorted(r[-1] for r in result["corners"]),
            [-130, 70, 70, 130, 270, 330, 330, 530],
        )

    def test_coincident_drills(self):
        owners = ["PTH_500C275P_005TOL", "NTH_600P"]
        h = dict(
            nc=["T10", "T22"],
            allegro=[["", "", o] for o in owners],
            odb=[["", o] for o in owners],
        )
        self.assertTrue(conflicting(h))
        for k in h:
            self.assertFalse(conflicting(dict(h, **{k: h[k][:1]})))

    def test_nonpositive(self):
        for h in (0, -1, float("inf")):
            self.assertEqual(validate(dict(baseline(), d=h)), "separation")


def case(r, expected):
    def run(self):
        self.assertEqual(validate(r), expected)

    return run


for name, r, expected in challenges(baseline()):
    setattr(B1, "test_" + name.replace(" ", "_"), case(r, expected))
