"""Synthetic controls, then closed form against the locked C1 Newton model."""

import unittest
from decimal import Decimal as D, localcontext

from d01c1 import flow, roots


class StaticFeed(unittest.TestCase):
    def test_ideal_and_open(self):
        f = roots.solve(24, 0, 240)
        self.assertEqual(
            (f.current_A, f.loss_W, f.terminal_V, f.low_branch_A, f.low_branch_V),
            (10, 0, 24, None, None),
        )
        no = roots.solve(24, ".07", 0, limit_A=0)
        self.assertEqual(
            (no.current_A, no.loss_W, no.terminal_V, no.low_branch_V), (0, 0, 24, 0)
        )

    def test_both_equilibria(self):
        # 2 I^2 - 10 I + 8 = 0. Only 1 A follows the no-load limit.
        f = roots.solve(10, 2, 8)
        self.assertEqual((f.current_A, f.terminal_V, f.loss_W), (1, 8, 2))
        self.assertEqual((f.low_branch_A, f.low_branch_V), (4, 2))
        self.assertEqual(f.low_branch_A * 10, 8 + 2 * f.low_branch_A**2)

    def test_source_ceiling(self):
        f = roots.solve(24, ".07", "187.52", limit_A=8)
        self.assertEqual(
            (f.current_A, f.terminal_V, f.low_branch_V), (8, D("23.44"), D(".56"))
        )
        with self.assertRaisesRegex(ValueError, "source current"):
            roots.solve(24, ".07", "187.52", limit_A="7.99999999999999999999")
        with self.assertRaisesRegex(ValueError, "source current"):
            roots.solve(3, 0, 1, limit_A="." + "3" * 100)

    def test_rejected_domains(self):
        for v, r, p, reason in [
            (24, ".1", 1440, "fold"),
            (24, ".1", 1441, "infeasible"),
            (24, -1, 12, "domain"),
            (24, 1, -1, "domain"),
            (0, 1, 1, "domain"),
            (-1, 1, 1, "domain"),
        ]:
            with self.subTest(v=v, r=r, p=p), self.assertRaisesRegex(
                ValueError, reason
            ):
                roots.solve(v, r, p)
        for bad in (
            "",
            " 1",
            "1_0",
            "1e99999",
            None,
            D("NaN"),
            D("Infinity"),
            True,
            1.0,
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                roots.solve(24, bad, 12)

    def test_conditioning(self):
        b = roots.probes()
        small = b["tiny_R"]
        self.assertEqual(small["binary64_subtractive_A"], 0)
        self.assertLess(abs(D(small["current_A"]) - 10), D("1e-28"))
        self.assertEqual(b["near_fold"]["binary64_D"], 0)
        for key, i, k in [
            ("below_fold", ".999999", "500000.5"),
            ("near_fold", ".9999999999", "5000000000.5"),
        ]:
            self.assertEqual(
                (D(b[key]["current_A"]), D(b[key]["condition"])), (D(i), D(k))
            )

    def test_precision_boundary(self):
        p = "." + "9" * 80
        # The historical independent implementation rejects an unresolved
        # fold at fixed precision. The analytical check adapts its precision.
        with localcontext() as ctx:
            ctx.prec = 6
            self.assertEqual(roots.solve(2, 1, p).current_A, D("." + "9" * 40))
            with self.assertRaisesRegex(ValueError, "fold"):
                flow.solve(2, 1, p)


class BranchCrossCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = flow.forecast()

    def test_all_cases(self):
        report = roots.audit(reversed(self.rows))
        self.assertEqual(
            (report["adapter_rows"], report["storage_rows"], report["fields_per_row"]),
            (1044, 24, 19),
        )

    def test_bad_rows(self):
        row = self.rows[0]
        storage = next(r for r in self.rows if r["feed"] == "STORAGE")
        for rows, msg in [
            ([row, row], "repeated"),
            ([row], "missing"),
            ([dict(row, current_A=row["low_branch_A"])], "Newton"),
            ([dict(storage, adapter_W=0)], "storage"),
        ]:
            with self.subTest(msg=msg), self.assertRaisesRegex(ValueError, msg):
                roots.audit(rows)
