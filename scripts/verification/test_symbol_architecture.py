"""C02-A regressions. Negative tests change temporary copies only."""
import contextlib
import copy
import hashlib
import io
import json
import os
import sys
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "generation"))
import plan_module_symbol as planner
import validate_symbol_architecture as check


class PlanningTests(unittest.TestCase):
    def test_suffix_rollover(self):
        self.assertEqual([planner.address(i) for i in (1, 26, 27, 30)], ["U1A", "U1Z", "U1AA", "U1AD"])

    def test_atomic_pairs(self):
        fixture = [dict(contact_id=k, pair_id="example", pair_polarity=k) for k in "NP"]
        self.assertEqual(planner.atoms(fixture), [fixture[::-1]])

    def test_public_boundary(self):
        for name in ("unit_exceptions", "contact_ownership", "unit_pair_mapping"):
            self.assertEqual(check.csv_rows(check.ARCH / (name + ".csv")), [])
        html = check.ROOT / "documentation/architecture/ORION_Symbol_Architecture.html"
        self.assertIn("embedded=null", html.read_text())
        with self.assertRaisesRegex(ValueError, "outside"):
            planner.export({}, (), check.ARCH)

    def test_public_register(self):
        rows = check.csv_rows(check.ARCH / "unit_registry.csv")
        self.assertEqual(len({u["target_sheet"] for u in rows}), 20)
        self.assertEqual(sum(int(u["physical_contact_count"]) for u in rows), 699)
        self.assertEqual(sum(int(u["differential_pair_count"]) for u in rows), 93)
        self.assertEqual(sum(int(u["restricted_contact_count"]) for u in rows), 279)


@unittest.skipUnless(os.getenv("C02A_REVIEW"), "Set C02A_REVIEW for controlled tests")
class ControlledTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = check.evidence(Path(os.environ["C02A_REVIEW"]))
        cls.clean = planner.build(cls.inputs)
        cls.audit = check.validate(cls.clean, cls.inputs)

    def setUp(self):
        self.plan = copy.deepcopy(self.clean)
        self.pins = self.plan["contact_ownership"]
        self.by_pos = {r["connector_position"]: r for r in self.pins}
        self.holds = {r["contact_id"]: r for r in self.plan["unit_exceptions"]}
        self.units = self.plan["unit_registry"]
        self.pages = self.plan["unit_sheet_mapping"]
        self.pair = self.plan["unit_pair_mapping"][0]
        self.positive, self.negative = [self.by_pos[self.pair[k].removeprefix("ORIN-PIN-")]
                                        for k in ("positive", "negative")]

    def reject(self, reason):
        with self.assertRaisesRegex(ValueError, reason):
            check.validate(self.plan, self.inputs)

    def change_hold(self, pin, **fields):
        # Alter both records to exercise policy checks beyond table consistency.
        pin.update(fields)
        self.holds[pin["contact_id"]].update(fields)

    def test_conservation(self):
        self.assertEqual(set(self.by_pos), set(self.inputs[0]))
        self.assertEqual(len(self.pins), len(self.by_pos))
        self.assertEqual(self.audit["unique"], 699)
        self.assertEqual(self.audit["pairs"], 93)
        self.assertEqual(len({r["page"] for r in self.pages}), 20)
        self.assertEqual(Counter(r["review_disposition"] for r in self.pins),
                         dict(zip(check.STATUS, (475, 40, 178, 6))))
        for key in ("duplicates", "unassigned", "unexpected", "hidden", "stacked",
                    "assigned_protocols", "connection_permissions"):
            self.assertEqual(self.audit[key], 0)
        self.assertEqual(sum(r["restriction"] == "TEMPLATE_QUARANTINE" for r in self.pins), 55)
        self.assertEqual(len(self.holds), 279)

    def test_duplicate_owner(self):
        self.pins[0]["contact_id"] = self.pins[1]["contact_id"]
        self.reject("duplicate ownership")

    def test_missing_position(self):
        self.pins.pop()
        self.reject("contact conservation")

    def test_unexpected_position(self):
        self.pins[0]["connector_position"] = "Z999"
        self.reject("contact conservation")

    def test_empty_unit(self):
        self.units.append(dict(self.units[0], unit_id="EMPTY", unit_index=31, display_identifier="U1AE"))
        self.reject("empty or missing unit")

    def test_invalid_identifier(self):
        self.units[0]["unit_id"] = "U1!"
        self.reject("invalid unit")

    def test_pair_separation(self):
        # Move a leg with its hold so only the pair relationship is broken.
        if self.negative["contact_id"] in self.holds:
            self.change_hold(self.negative, unit_id="GPIO")
        else:
            self.negative["unit_id"] = "GPIO"
        self.reject("adjacency|pair metadata")

    def test_pair_polarity(self):
        self.positive["pair_polarity"], self.negative["pair_polarity"] = "N", "P"
        self.reject("polarity")

    def test_pair_spacing(self):
        self.negative["y_mm"] += check.GRID
        self.reject("adjacency")

    def test_missing_pair_source(self):
        self.pair["source_reference"] = ""
        self.reject("pair evidence")

    def test_ground_count(self):
        next(r for r in self.pins if r["unit_id"] == "GND1")["unit_id"] = "GND2"
        self.reject("GND1 count")

    def test_battery_grouping(self):
        self.change_hold(self.by_pos["D37"], unit_id="MAIN")
        self.reject("backup")

    def test_commercial_exclusion(self):
        self.change_hold(self.by_pos["L53"], restriction="RESERVED_OPEN")
        self.reject("L53 exclusion")

    def test_industrial_supply(self):
        self.change_hold(self.by_pos["L53"], unit_id="MAIN")
        self.reject("L53 exclusion")

    def test_reserved_promotion(self):
        pin = next(r for r in self.pins if r["restriction"] == "RESERVED_OPEN")
        self.change_hold(pin, unit_id="GPIO")
        self.reject("reserved policy")

    def test_legacy_alias(self):
        self.assertEqual({k for k, r in self.by_pos.items() if r["restriction"] == "LEGACY_OPEN"},
                         {"L41", "L42", "L44", "L45", "L47", "L59"})
        self.pins.append(dict(self.by_pos["L41"], contact_id="alias"))
        self.reject("contact conservation")

    def test_missing_hold(self):
        self.plan["unit_exceptions"].pop()
        self.reject("isolation")

    def test_direction_conflict(self):
        self.assertEqual(self.by_pos["E26"]["pair_id"], self.by_pos["E27"]["pair_id"])
        for k in ("E26", "E27", "J60", "A61", "L52", "L55"):
            with self.subTest(position=k):
                pin = self.by_pos[k]
                previous = pin["restriction"]
                self.change_hold(pin, restriction="DRIVE_HOLD" if previous == "DIRECTION_HOLD" else "DIRECTION_HOLD")
                self.reject(k)
                self.change_hold(pin, restriction=previous)

    def test_j62(self):
        self.change_hold(self.by_pos["J62"], unit_id="GND1")
        self.reject("reserved policy")

    def test_loop_terminals(self):
        for k in ("A3", "L63"):
            with self.subTest(position=k):
                self.change_hold(self.by_pos[k], restriction="RESERVED_OPEN")
                self.reject(k + " loop")
                self.change_hold(self.by_pos[k], restriction="PRESENCE_LOOP")

    def test_template_quarantine(self):
        pin = next(r for r in self.pins if r["restriction"] == "TEMPLATE_QUARANTINE")
        self.change_hold(pin, restriction="MODE_REVIEW")
        self.reject("quarantine")

    def test_changed_review(self):
        self.by_pos["E27"]["review_disposition"] = check.STATUS[0]
        self.reject("authority")

    def test_missing_source(self):
        self.pins[0]["source_reference"] = ""
        self.reject("evidence")

    def test_missing_finding(self):
        self.plan["findings"].pop()
        self.reject("finding schedule")

    def test_hidden_supply(self):
        self.pins[0]["visible"] = 0
        self.reject("authority")

    def test_connection(self):
        self.pins[0]["connection_permission"] = "GRANTED"
        self.reject("authority")

    def test_protocol_assignment(self):
        next(r for r in self.plan["unit_pair_mapping"] if r["family"] == "UPHY")["selected_protocol"] = "USB"
        self.reject("electrical assignment")

    def test_invalid_target(self):
        self.pages[0]["target_sheet"] = "missing.kicad_sch"
        self.reject("MAIN sheet")

    def test_overlapping_sheets(self):
        self.pages[1]["origin_x_mm"] = self.pages[0]["origin_x_mm"]
        self.reject("intersecting envelopes")

    def test_sheet_escape(self):
        self.pages[0]["origin_y_mm"] = 254
        self.reject("sheet capacity")

    def test_overlap(self):
        self.pins[1]["y_mm"] = self.pins[0]["y_mm"]
        self.reject("overlap")

    def test_grid(self):
        self.pins[0]["x_mm"] += 1.27
        self.reject("grid")

    def test_reproducibility(self):
        def regenerate(folder):
            with contextlib.redirect_stdout(io.StringIO()):
                planner.export(planner.build(self.inputs), self.inputs, folder)
            data = json.loads((folder / "architecture.json").read_text())
            check.check_files(folder, data)
            self.assertEqual(check.validate(data, self.inputs), data["audit"])
            return {f.relative_to(folder): hashlib.sha256(f.read_bytes()).hexdigest()
                    for f in folder.rglob("*") if f.is_file()}

        with TemporaryDirectory() as directory:
            first = regenerate(Path(directory) / "first")
            self.assertEqual(first, regenerate(Path(directory) / "second"))
            public = json.loads((check.VAL / "C02A_architecture.json").read_text())
            self.assertEqual(first[Path("architecture.json")], public["digest"])
