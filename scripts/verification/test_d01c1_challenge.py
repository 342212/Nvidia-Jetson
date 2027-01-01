"""Permanent DC controls, including sensitivity to damage in the checker itself."""

import json
import unittest
from unittest.mock import patch

from d01c1 import challenge


class ChallengeTests(unittest.TestCase):
    def test_exact_dispositions(self):
        report = challenge.run()
        self.assertEqual(
            report["observed"],
            dict(
                VALID=12,
                INVALID=44,
                INDETERMINATE=2,
                UNSUPPORTED=2,
                INSUFFICIENT_EVIDENCE=1,
            ),
        )
        self.assertEqual(report["false_acceptances"], 0)
        self.assertEqual(report["false_rejections"], 0)
        self.assertEqual(report["unexpected"], [])
        for row in report["results"]:
            with self.subTest(control=row["id"]):
                self.assertEqual(row["actual"], row["expected"])
                self.assertTrue(row["reason"])

    def test_previous_protocol_controls_preserved(self):
        path = challenge.CONTROLS
        initial = json.loads(path.with_name("protocol.json").read_text())["controls"]
        new = json.loads(path.read_text())
        for kind, names in initial.items():
            self.assertLessEqual(set(names), set(new[kind.upper()]))

    def test_changed_freeze_or_omitted_probe_fails_closed(self):
        with patch.object(challenge, "CONTROLS") as path:
            path.read_bytes.return_value = b"{}"
            with self.assertRaisesRegex(ValueError, "controls changed"):
                challenge.run()
        with patch.object(challenge, "cases", return_value={}):
            with self.assertRaisesRegex(ValueError, "coverage"):
                challenge.run()

    def test_wrong_acceptance_and_rejection_are_counted(self):
        probes = challenge.cases()
        probes["bias"], probes["nominal"] = probes["nominal"], probes["bias"]
        with patch.object(challenge, "cases", return_value=probes):
            report = challenge.run()
        self.assertEqual(set(report["unexpected"]), {"nominal", "bias"})
        self.assertEqual(report["false_acceptances"], 1)
        self.assertEqual(report["false_rejections"], 1)

    def test_unexpected_checker_crash_propagates(self):
        probes = challenge.cases()

        def crash():
            raise RuntimeError("independent checker failed")

        probes["bias"] = crash
        with patch.object(challenge, "cases", return_value=probes):
            with self.assertRaisesRegex(RuntimeError, "independent checker failed"):
                challenge.run()
