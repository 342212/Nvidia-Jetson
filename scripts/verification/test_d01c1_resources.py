"""Strict physical counts and evidence at the logical resource boundary."""

import unittest
from decimal import Decimal

from d01c1.interfaces import HOLD, HYPOTHETICAL, screen


class ResourceInputs(unittest.TestCase):
    base = dict(
        config=1, roots=[("C4", 4)], devices=1, usb=[1, 2], ss_ports=6, hub=True
    )

    def reject(self, **patch):
        with self.subTest(patch=patch), self.assertRaises(ValueError):
            screen(**(self.base | patch))

    def test_qa01_fractional_ports(self):
        self.reject(ss_ports=2.5)

    def test_qa02_fractional_fanout_and_devices(self):
        self.reject(devices=2.5, fanout=2.5, classification=HYPOTHETICAL)

    def test_qa03_false_string(self):
        self.reject(hub="False")

    def test_invalid_numeric_representation(self):
        for x in (
            True,
            False,
            1.0,
            2.5,
            -1,
            "1",
            Decimal("1"),
            None,
            float("nan"),
            float("inf"),
            float("-inf"),
        ):
            for key in ("config", "devices", "ss_ports", "fanout"):
                self.reject(**{key: x})
            self.reject(usb=[x])
            self.reject(roots=[("C4", x)])
            self.reject(labels=(3, 3, x))
        self.reject(ss_ports=6.0)
        self.reject(fanout=2.0, devices=2, classification=HYPOTHETICAL)
        self.reject(usb=[1, 1])
        self.reject(config=0)
        self.reject(roots=[("C4", 0)])

    def test_names_switches_and_evidence(self):
        for x in ("", "unknown", "False", "True", 0, 1, None, [], float("nan")):
            for key in ("hub", "mgbe", "c5", "classification", "evidence", "c1"):
                self.reject(**{key: x})
            self.reject(roots=[(x, 4)])

    def test_malformed_containers(self):
        for x in (None, {}, 1, "", [None], [[]], [[[]]], [[1, 2, 3]], {1}):
            self.reject(roots=x)
            self.reject(usb=x)
            self.reject(labels=x)

    def test_zero_and_valid_boundaries(self):
        for patch in (
            dict(roots=[], devices=0, usb=[], ss_ports=0, hub=False),
            dict(roots=(["C4", 4],), usb=(1, 2), ss_ports=2, hub=False),
            dict(mgbe=False, c5="EP", roots=[("C7", 8)]),
            dict(devices=2, fanout=2, classification=HYPOTHETICAL),
        ):
            with self.subTest(patch=patch):
                self.assertEqual(
                    screen(**(self.base | patch)),
                    dict(count=3, mapping=HOLD, hardware="DENIED"),
                )
