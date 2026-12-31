"""Public synthetic mutations. No commercial model included."""

import hashlib, unittest
from c04b3.inventory import check
from c04b3.register import validate_pose, orientations
from c04b3.verify import pose, motion, limits
from c04b3.support import selection, solve
import numpy as np


class B3(unittest.TestCase):
    def setUp(self):
        # Negative controls for envelope detection only. The real imports are separate.
        b = b"ISO-10303-21; AP242_ MANIFOLD_SOLID_BREP( END-ISO-10303-21;"
        self.inputs = [
            "2034560003",
            ["MILLIMETRE"],
            "5.50mm",
            b,
            hashlib.sha256(b).hexdigest(),
        ]
        self.data = [
            [[0, 1], [-1, 0]],
            np.array([39.5, 71.565]),
            np.array([39.5, 71.365]),
            0,
            314,
        ]

    def reject(self, index, change):
        self.inputs[index] = change
        self.assertRaises(ValueError, check, *self.inputs)

    def mutate(self, index, change):
        self.data[index] = change
        self.assertRaises(ValueError, validate_pose, *self.data)

    def test_variant(self):
        for x in ("2034560002", "2048430001", "2043581506"):
            self.reject(0, x)

    def test_wrong_units(self):
        self.reject(1, ["INCH"])

    def test_swapped_classes(self):
        self.reject(2, "2.50mm")

    def test_fake_step(self):
        for raw in [b"%PDF-1.7", b"ISO-10303-21; FACETED_BREP( END-ISO-10303-21;"]:
            self.inputs[4] = hashlib.sha256(raw).hexdigest()
            self.reject(3, raw)

    def test_stale(self):
        self.reject(4, "0" * 64)

    def test_reflection(self):
        self.mutate(0, [[0, 1], [1, 0]])

    def test_rotation(self):
        self.assertRaises(ValueError, pose, [[0, -1], [1, 0]])

    def test_scale(self):
        self.mutate(0, [[0, 25.4], [-25.4, 0]])

    def test_pivot(self):
        self.mutate(1, np.array([39.5, 71.36]))

    def test_midpoint(self):
        self.mutate(2, self.data[1])

    def test_missing(self):
        self.mutate(4, 313)

    def test_invented(self):
        self.mutate(4, 699)

    def test_seat(self):
        self.mutate(3, 0.01)

    def test_asymmetric(self):
        q = np.array([[1, 2], [0, 0], [4, 0], [2, 1], [0, 5]])
        trials = list(orientations(q, q @ np.array(self.data[0]).T + [5, -4]))
        self.assertEqual(len(trials), 8)
        self.assertEqual([v["R"] for v in trials if v["within"] == 5], [self.data[0]])

    def test_motion(self):
        p = dict(
            d=8,
            guide_to_pcb_mm=0.0912583413,
            proxy_to_plane_mm=3.223008,
            cover_to_plane_mm=3.89,
            board_interior_points=[],
            proxy_shared_interior=[True] * 3,
            errors_mm=dict(pads=0),
        )
        motion(p)
        for key, value in [
            ("errors_mm", dict(pads=0.1)),
            ("d", 8.2),
            ("proxy_shared_interior", []),
        ]:
            self.assertRaises(ValueError, motion, {**p, key: value})

    def test_engagement(self):
        for value in ["MATED", "FAIL", "CLEAR"]:
            self.assertRaises(ValueError, limits, value, None, "HOLD")

    def test_compliance(self):
        self.assertRaises(ValueError, limits, "UNRESOLVED", 0.38, "HOLD")

    def test_release(self):
        self.assertRaises(ValueError, limits, "UNRESOLVED", None, "GO")

    def test_fixed(self):
        self.assertEqual(solve()["fixed_nominal"], [4180, 3820])
        self.assertFalse(solve(support_tol=0)["fixed_solution_exists"])
        self.assertEqual(solve()["upper_excess"], 380)
        self.assertEqual(
            solve(support=4000)["recentered_bidirectional_minimum_each"], 180
        )

    def test_revised(self):
        self.assertTrue(solve(bottom_tol=20, support=4000)["feasible"])
        self.assertFalse(solve(bottom_tol=20, support=4000, other=1)["feasible"])

    def test_grid(self):
        self.assertEqual(selection(residual=130, pitch=40)["grid_count"], 10)
        self.assertRaises(ValueError, selection, residual=130, pitch=41)
        self.assertRaises(ValueError, selection, residual=151)

    def test_travel(self):
        self.assertEqual(selection()["minimum_span"], [3950, 4050])
        self.assertEqual(selection(residual=150)["minimum_range"], 400)
        self.assertRaises(ValueError, solve, other=-1)
