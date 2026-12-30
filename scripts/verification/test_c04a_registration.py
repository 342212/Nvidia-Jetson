"""Synthetic negatives, independent of the private STEP and manufacturing data."""

import json
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/mechanical"))
from evaluate_vertical_stack import screen
from validate_registration import STEP, verify


class Registration(unittest.TestCase):
    def setUp(self):
        self.f = json.loads(
            (ROOT / "validation/C04A_coordinate_frames.json").read_text()
        )
        self.t = self.f["matrices_at_d_zero"]
        self.g = dict(
            sha256=STEP,
            units="mm",
            valid=True,
            counts=dict(Solids=19, Shells=33, Faces=2021, Edges=5531, Vertexes=3540),
            axes=[[1.5, -4.25], [1.5, 87.75], [80.5, -4.25], [80.5, 87.75]],
            thermal=11.18,
            notch_midpoint=[41, 67.31],
        )
        self.s = screen()

    def rejected(self, reason):
        with self.assertRaisesRegex(ValueError, reason):
            verify(self.f, self.g, self.s)

    def test_valid(self):
        self.assertEqual(verify(self.f, self.g, self.s)["matrix_cases"], 54)

    def test_half_turn(self):
        self.t["B_from_M"][0][:] = [-1, 0, 0, 80.5]
        self.t["B_from_M"][1][:] = [0, -1, 0, 87.75]
        self.rejected("orientation")

    def test_mirror(self):
        self.t["B_from_M"][1][1] = -1
        self.rejected("handedness")

    def test_reverse_two_axes(self):
        self.t["M_from_S"][1][1] = self.t["M_from_S"][2][2] = 1
        self.rejected("connector direction")

    def test_shear(self):
        self.t["B_from_M"][1][0] = 0.001
        self.rejected("orthogonality")

    def test_scale(self):
        self.t["B_from_M"][0][0] = 25.4
        self.rejected("orthogonality")

    def test_units(self):
        self.g["units"] = "in"
        self.rejected("units")

    def test_swapped(self):
        self.g["axes"][0], self.g["axes"][2] = self.g["axes"][2], self.g["axes"][0]
        self.rejected("axis direction")

    def test_missing(self):
        self.g["axes"].pop()
        self.rejected("axis count")

    def test_insufficient(self):
        self.g["axes"] = self.g["axes"][:2]
        self.rejected("axis count")

    def test_duplicate(self):
        self.g["axes"][3] = self.g["axes"][2]
        self.rejected("duplicate")

    def test_collinear(self):
        self.g["axes"] = [[i, i] for i in range(4)]
        self.rejected("degenerate")

    def test_spacing(self):
        self.g["axes"][2][0] += 0.1
        self.rejected("spacing")

    def test_recenter(self):
        self.t["B_from_F"][1][3] -= 0.200
        self.rejected("pivot")

    def test_separation(self):
        self.s["cases"]["NOMINAL_REFERENCE"]["d"] = 8200
        self.rejected("separation")

    def test_moving_carrier(self):
        self.f["d_matrices"].append("B_from_F")
        self.rejected("moving datum")

    def test_geometry_loss(self):
        self.g["counts"]["Faces"] -= 1
        self.rejected("topology")

    def test_inverse_direction(self):
        self.t["B_from_M"] = np.linalg.inv(self.t["B_from_M"]).tolist()
        self.rejected("translation")

    def test_stale(self):
        self.g["sha256"] = "0" * 64
        self.rejected("stale source")

    def test_missing_model_assumed(self):
        self.s["supplier_geometry"] = True
        self.rejected("supplier model")

    def test_seating(self):
        self.s["seating_plane"] = 8
        self.rejected("seating assumption")

    def test_mate(self):
        self.s["installed_mate"] = "204843-0001"
        self.rejected("mate assumption")

    def test_promotion(self):
        self.f["physical_registration"] = True
        self.rejected("promotion")

    def test_erase_residual(self):
        self.f["fit"]["off_axis_mm"] = [0, 0]
        self.rejected("reported residual")
