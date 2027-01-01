import csv, json, unittest
from d01c1.interfaces import HERE, HOLD, HYPOTHETICAL, screen


class Resources(unittest.TestCase):
    def test_frozen_examples(self):
        protocol = json.loads((HERE / "checkpoint1_controls.json").read_text())[
            "interfaces"
        ]
        roots = [("C1", 1), ("C4", 4), ("C5", 4)]
        base = dict(
            config=1, roots=roots, devices=3, usb=[0, 1, 2], ss_ports=6, hub=True
        )
        expanded = dict(config=2, roots=roots + [("C0", 1)], devices=4, usb=[1, 2])
        cases = {
            "three_roots": {},
            "two_links_four_roots": expanded,
            "conditional_fanout": dict(
                devices=4, fanout=2, classification=HYPOTHETICAL
            ),
            "preserved_conflict": dict(
                c1=HOLD, labels=(3, 3, 1), roots=roots[1:], devices=2
            ),
            "duplicate_controller": dict(roots=roots + [("C1", 1)], devices=4),
            "unavailable_lane": dict(expanded, usb=[0, 1, 2]),
            "C1_resolution": dict(c1="LANE_3"),
            "unsupported_usb_sharing": dict(hub=False),
            "direct_count": dict(devices=4),
            "approved_hypothesis": dict(devices=4, fanout=2, classification="APPROVED"),
            "C1_source_changed": dict(labels=(3, 3, 3)),
            "c7_with_mgbe": dict(roots=roots + [("C7", 8)], devices=4),
            "c5_endpoint": dict(c5="EP"),
            "over_width": dict(roots=[("C1", 4), *roots[1:]]),
            "stale_source": dict(evidence="expired"),
        }
        self.assertEqual(set(cases), set(protocol["valid"] + protocol["invalid"]))
        for label, change in cases.items():
            with self.subTest(label=label):
                if label in protocol["invalid"]:
                    with self.assertRaises(ValueError):
                        screen(**(base | change))
                else:
                    result = screen(**(base | change))
                    self.assertEqual(
                        result,
                        dict(
                            count=4 if label == "two_links_four_roots" else 3,
                            mapping=HOLD,
                            hardware="DENIED",
                        ),
                    )

    def test_no_direct_four(self):
        from itertools import permutations

        for ids in permutations(["C0", "C1", "C4", "C5", "C7"], 4):
            with self.assertRaises(ValueError):
                screen(
                    config=1,
                    roots=[(n, 1) for n in ids],
                    devices=4,
                    usb=[0, 1, 2],
                    ss_ports=6,
                    hub=True,
                )

    def test_claims(self):
        path = HERE.parents[2] / "validation/D01C1_interface_conflicts.csv"
        with path.open() as f:
            entries = list(csv.DictReader(f))
        self.assertEqual(len(entries), len({r["id"] for r in entries}))
        self.assertTrue(
            all(all(r.values()) and r["release"] == "DENIED" for r in entries)
        )
        self.assertEqual(
            [
                r["physical_UPHY_lane"]
                for r in entries
                if r["id"] in ("DG1", "DG2", "DG3")
            ],
            ["UPHY0 L3", "UPHY0 L3", "UPHY0 L1"],
        )
        self.assertTrue(
            {
                "DS",
                "DG1",
                "DG2",
                "DG3",
                "PIN",
                "MUX",
                "SCH",
                "ALG",
                "ODB",
                "LINUX",
                "A06V",
            }
            <= {r["id"] for r in entries}
        )
