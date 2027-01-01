"""Fresh local forecast and comparators. Private D01-B answer files stay external."""

import json
import tempfile
import unittest
from decimal import Context, Decimal as D, localcontext
from pathlib import Path
from unittest.mock import patch

from d01c1 import flow, numerical as audit, roots, storage


class CheckpointTwo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = [{k: str(v) for k, v in r.items()} for r in flow.forecast()]
        cls.projected = [
            {k: v for k, v in r.items() if k not in flow.EXTRA} for r in cls.rows
        ]

    def test_aggregate_and_units(self):
        with localcontext(Context(prec=96)):
            cases, metrics = audit.compare(self.rows, self.projected[::-1])
            accounts = audit.balances(self.projected)
        self.assertEqual(len(cases), 1068)
        self.assertEqual(metrics["aggregate"]["n"], 57384)
        self.assertEqual(D(metrics["aggregate"]["max_abs"]), 0)
        self.assertEqual(metrics["actual_W_unknown"], 1068)
        self.assertEqual(metrics["not_applicable"], 312)
        self.assertEqual(
            accounts["bias_occurrences"], dict(AO=1068, HV=1032, MV=1032, IO=732)
        )
        self.assertEqual(set(metrics["by_unit"]), {"V", "A", "W", "J", "s", "ratio"})

    def test_mean_rms_and_worst(self):
        result = audit.stats(
            [(D(0), D(0), "a", "voltage_V"), (D(4), D(".1"), "b", "voltage_V")]
        )
        self.assertEqual(result["worst_abs_case"], "b")
        self.assertEqual(D(result["mean_abs"]), 2)
        self.assertEqual(D(result["rms"]), D(8).sqrt())

    def test_bad_candidate(self):
        for edit in (
            dict(eta="NaN"),
            dict(energy_J=""),
            dict(current_A="Infinity"),
            dict(plane=""),
            dict(actual_W="0"),
            dict(extra=""),
            dict(load_W="0"),
            dict(feed="STORAGE"),
        ):
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                audit.compare(
                    self.rows, [self.projected[0] | edit, *self.projected[1:]]
                )

    def test_identical_errors_on_both_sides(self):
        sample = next(r for r in self.projected if r["scenario"] == "S12")
        for field in (
            "HV_contact_W",
            "return_W",
            "return_peak_A",
            "HV_loss_W",
            "MV_bias_W",
            "external_W",
            "rating_W",
            "energy_J",
        ):
            with self.subTest(field=field), self.assertRaises(ValueError):
                audit.balances([sample | {field: "0"}])

    def test_hash_and_schema_guards(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            f = folder / "corrupt.csv"
            f.write_text("a,a\n1,2\n")
            with self.assertRaisesRegex(ValueError, "duplicated"):
                flow.read(f)
            with self.assertRaisesRegex(ValueError, "untrusted file candidate"):
                storage.verify_inputs(folder, f)
            with patch.object(
                flow, "SOURCES", {"LOAD_REGISTER": "0" * 64}
            ), self.assertRaisesRegex(ValueError, "input drift"):
                flow.forecast()
            with self.assertRaises(FileExistsError):
                audit.verify(folder, f, folder)

    def test_published_results(self):
        path = storage.HERE.parents[2] / "validation"
        summary = json.loads((path / audit.SUMMARY).read_text())
        self.assertEqual(
            summary["lock_sha256"], flow.sha(storage.HERE / "forecast_lock.json")
        )
        self.assertEqual(summary["comparison_sha256"], flow.sha(path / audit.CSV))
        self.assertEqual(summary["candidate_sha256"], storage.LOCK["candidate"])
        self.assertEqual(summary["branches"], roots.audit(self.rows))
        self.assertEqual(summary["challenges"], audit.challenge.run())
        rows = flow.read(path / audit.CSV)
        self.assertEqual(
            {r["case_id"] for r in rows}, {"/".join(k) for k in flow.index(self.rows)}
        )
        self.assertEqual(len(rows), 1068)
        self.assertEqual(
            sum(int(r["n"]) for r in rows), summary["accuracy"]["aggregate"]["n"]
        )
        self.assertTrue(
            all(
                r["physical_demand"] == "UNKNOWN" and r["arithmetic"] == "PASS"
                for r in rows
            )
        )
