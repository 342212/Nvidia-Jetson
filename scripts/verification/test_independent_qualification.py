"""Permanent portable regressions for the independently observed C02-SV failures."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from independent_qualification.corpus import cases, freeze, MANIFEST
from kicad_source.reconcile import verify


class IndependentQualification(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.examples = {c.key: c for c in cases()}

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def run_case(self, key, xml=None):
        for name, data in self.examples[key].files().items():
            (self.root/name).write_bytes(data)
        if xml:
            (self.root/"net.xml").write_text(xml)
        return verify(self.root/"probe.kicad_sch", self.root/"probe.kicad_pro",
                      {"QA": self.root/"QA.kicad_sym"}, self.root/"rules.json",
                      self.root/"net.xml" if xml else None)

    def expect(self, key, rule, status=1):
        model = self.run_case(key)
        self.assertIn(rule, {f["rule"] for f in model["findings"]})
        self.assertEqual(status, model["exit"])
        self.assertFalse(model["electrically_qualified"])

    def test_primary_specification(self):
        self.assertEqual(freeze(), MANIFEST.read_bytes())
        self.assertEqual(len(json.loads(freeze())["cases"]), 131)

    def test_unpopulated_endpoints(self):
        self.expect("P_driver_dnp", "MANDATORY_OPEN")
        self.expect("R_dnp_return", "WRONG_DESTINATION")
        for name in ("P_signal", "R_valid"):
            self.assertEqual(self.run_case(name)["exit"], 0)

    def test_loose_strap(self):
        self.expect("R_junction_stub", "RESISTOR_BYPASS")

    def test_duplicate_segment(self):
        self.expect("G_duplicate", "DUPLICATE_SEGMENT", 3)
        self.assertEqual(self.run_case("G_collinear")["exit"], 0)

    def test_interior_pin(self):
        result = self.run_case("G_bare_pin")
        self.assertEqual(result["exit"], 3)
        self.assertIn([("Z11", "1")], result["source_nets"])
        self.assertEqual(self.run_case("G_interior")["exit"], 0)

    def test_label_conflict(self):
        self.expect("G_conflict", "CONFLICTING_LABELS", 3)
        for key in ("G_multiple", "H_nested", "H_repeated"):
            self.assertEqual(self.run_case(key)["exit"], 0)

    def test_required_units(self):
        self.expect("I_unplaced", "UNPLACED_UNIT")
        self.assertEqual(self.run_case("H_distributed")["exit"], 0)

    def test_unknown_semantics(self):
        for key in ("U_wire_field", "U_lib_field", "U_dynamic_power"):
            with self.subTest(case=key):
                self.expect(key, "UNSUPPORTED_FEATURE", 3)

    def test_altered_component_value(self):
        key = "E_value"
        symbols = self.run_case(key)["symbols"]
        parts = "".join(f'<comp ref="{s["ref"]}"><value>Jack</value>'
                        f'<libsource lib="QA" part="Jack"/><sheetpath tstamps="/"/>'
                        f'<tstamps>{s["uuid"]}</tstamps><units><unit name="A">'
                        '<pins><pin num="1"/></pins></unit></units></comp>' for s in symbols)
        xml = (f'<export><components>{parts}</components><nets><net><node ref="Z7" pin="1"/>'
               '<node ref="Z8" pin="1"/></net></nets></export>')
        self.assertFalse(self.run_case(key, xml)["xml"]["differences"])
        bad = self.run_case(key, xml.replace("Jack</value>", "Wrong</value>", 1))
        self.assertIn("Z7 component value", bad["xml"]["differences"])

    def test_distributed_uuid_coverage(self):
        key = "H_distributed"
        uid = next(s["uuid"] for s in self.run_case(key)["symbols"] if s["unit"] == 1)
        xml = ('<export><components><comp ref="Z7"><value>Split</value>'
               '<libsource lib="QA" part="Split"/><sheetpath tstamps="/"/>'
               f'<tstamps>{uid}</tstamps><units>'
               '<unit name="A"><pins><pin num="1"/></pins></unit>'
               '<unit name="B"><pins><pin num="2"/></pins></unit></units></comp></components>'
               '<nets><net><node ref="Z7" pin="1"/></net><net><node ref="Z7" pin="2"/></net></nets></export>')
        model = self.run_case(key, xml)
        self.assertTrue(model["xml"]["omitted_unit_uuids"])
        self.assertIn("EXPECTED_EXPORT_DIFFERENCE", model["classifications"])
        self.assertIn("REVIEW_REQUIRED", model["classifications"])
        self.assertEqual(model["exit"], 4)
        self.assertIn("NETLIST_ONLY_DISCREPANCY",
                      self.run_case(key, xml.replace(uid, "foreign"))["classifications"])
