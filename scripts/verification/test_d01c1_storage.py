"""No private archive needed for the storage reconciliation controls."""

import tempfile
import unittest
from pathlib import Path

from d01c1 import storage, flow


class Storage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "predictions.csv"
            flow.write(path, flow.forecast())
            cls.after = flow.read(path)
            if flow.sha(path) != storage.LOCK["v2/predictions.csv"]:
                raise ValueError("forecast changed")
        cls.before = [
            dict(r, plane="bus") if r["feed"] == "STORAGE" else r.copy()
            for r in cls.after
        ]
        cls.data = [
            {k: v for k, v in r.items() if k not in flow.EXTRA} for r in cls.after
        ]

    def test_key_order_and_matrix(self):
        records = storage.reconcile(
            self.before, self.after[::-1], self.data[2:] + self.data[:2]
        )
        self.assertEqual(
            {r["case_id"] for r in records}, {"/".join(k) for k in storage.STORAGE}
        )
        self.assertEqual(
            records,
            flow.read(
                storage.HERE.parents[2] / "validation/D01C1_storage_discrepancies.csv"
            ),
        )

    def test_change_outside_label(self):
        for which in ("ADAPTER", "STORAGE"):
            for field in (
                "bus_W",
                "external_W",
                "feed",
                "plane",
                "duration_s",
                "actual_W",
                "case_class",
                "energy_J",
                "adapter_W",
                "protected_bus_W",
            ):
                a = self.after.copy()
                i = next(i for i, r in enumerate(a) if r["feed"] == which)
                a[i] = dict(a[i], **{field: "unexpected"})
                with self.subTest(which=which, field=field), self.assertRaises(
                    ValueError
                ):
                    storage.reconcile(self.before, a, self.data)

    def test_reject_simultaneous_corruption(self):
        for field, value in (
            ("adapter_W", "0"),
            ("energy_J", "0"),
            ("feed", "ADAPTER"),
            ("external_W", "0"),
            ("actual_W", "0"),
        ):
            rows = [t.copy() for t in (self.before, self.after, self.data)]
            for table in rows:
                i = next(i for i, r in enumerate(table) if r["scenario"] == "S19")
                table[i] = dict(table[i], **{field: value})
            with self.subTest(field=field), self.assertRaises(ValueError):
                storage.reconcile(*rows)

    def test_duplicate_and_missing(self):
        for table in (self.data[:-1], self.data[:-1] + self.data[:1]):
            with self.assertRaises(ValueError):
                storage.reconcile(self.before, self.after, table)
