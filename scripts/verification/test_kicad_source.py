"""Portable C02-S checks. Native qualification is a separate CLI run."""
from contextlib import redirect_stdout, redirect_stderr
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from kicad_source import erc_evidence, pin_policy_checker
from kicad_source.coordinate_transform import point
from kicad_source.qualification import factory
from kicad_source.reconcile import verify
from kicad_source.schematic_reader import sha
from verify_kicad_source import main


class NativeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)

    def make(self, n):
        self.d = self.base/str(n)
        factory.make(self.d, n)
        self.sch = self.d/"test.kicad_sch"
        self.project = self.d/"test.kicad_pro"
        self.lib = self.d/"Lab.kicad_sym"
        self.policy = self.d/"policy.json"

    def inspect(self, **kwargs):
        return verify(self.sch, self.project, {"Lab":self.lib}, self.policy, **kwargs)

    def change(self, old, new):
        content = self.sch.read_text()
        self.assertIn(old, content)
        self.sch.write_text(content.replace(old, new, 1))

    def test_source_oracles(self):
        for n in range(1, len(factory.ORACLE)+1):
            with self.subTest(n=n):
                self.make(n)
                model = self.inspect()
                wanted = factory.expected(n)["expected_diagnostic"]
                rules = [f["rule"] for f in model["findings"]]
                if wanted == "-" or n == 30:
                    self.assertFalse(rules)
                else:
                    self.assertIn(wanted, rules)
                self.assertFalse(model["electrically_qualified"])
                for f in model["findings"]:
                    self.assertTrue(f["file"] and f["uuid"] and f["sheet"])

    def test_transform_endpoints(self):
        for n, target in [(21,(17,18)), (22,(23,22)), (23,(18,17)), (49,(17,22)),
                          (50,(22,23)), (57,(22,17))]:
            self.make(n)
            result = self.inspect()
            self.assertEqual(result["objects"][0]["xy"], tuple(k*254000 for k in target))
            self.assertEqual(len(result["source_nets"]), 1)

    def test_exact_coordinates(self):
        self.make(5)
        self.change("50.80000 50.80000", "50.80001 50.80000")
        self.assertEqual(len(self.inspect()["source_nets"]), 2)
        with self.assertRaises(ValueError):
            point(["at","0.000001","0"])

    def test_paths_and_order(self):
        self.make(25)
        result = self.inspect()
        self.assertEqual(result["source_nets"], [[("X1","1"),("X3","1")], [("X2","1"),("X4","1")]])
        self.assertEqual(result, self.inspect())

    def test_hierarchy_cycle(self):
        self.make(24)
        self.change("middle.kicad_sch", "test.kicad_sch")
        with self.assertRaisesRegex(ValueError, "Recursive"):
            self.inspect()

    def test_invalid_source(self):
        self.make(1)
        self.sch.write_text(self.sch.read_text()[:-1])
        with self.assertRaises(ValueError):
            self.inspect()

    def test_unknown_features(self):
        self.make(1)
        self.change("(unit 1)", "(unit 1) (unknown_pin_override yes)")
        self.assertEqual(self.inspect()["exit"], 3)

    def test_missing_baseline(self):
        self.make(1)
        self.assertEqual(verify(self.sch, self.project, {}, self.policy)["exit"], 4)

    def test_semantic_library(self):
        self.make(1)
        original = self.inspect()
        self.lib.write_text(self.lib.read_text().replace("0.00000", "0"))
        result = self.inspect()
        self.assertNotEqual(original["libraries"], result["libraries"])
        self.assertFalse(result["findings"])

    def test_duplicate_markers(self):
        self.make(38)
        self.assertEqual(len(self.inspect()["objects"][0]["markers"]), 2)

    def test_mandatory_domain(self):
        self.make(53)
        self.policy.write_text(self.policy.read_text().replace("MUST_REMAIN_UNCONNECTED","MUST_CONNECT_GROUND"))
        self.assertFalse(self.inspect()["findings"])
        self.change('"GND"', '"OTHER"')
        self.assertIn("WRONG_DOMAIN", [f["rule"] for f in self.inspect()["findings"]])

    def test_dnp_resistor(self):
        self.make(15)
        self.sch.write_text(self.sch.read_text().replace("(dnp no)", "(dnp yes)"))
        self.assertIn("MISSING_RESISTOR", [f["rule"] for f in self.inspect()["findings"]])

    def test_direction_and_modes(self):
        self.make(42)
        for rule in ["FIRMWARE_DEPENDENT", "MODE_DEPENDENT", "CONDITIONAL_CONNECTION",
                     "INTERNAL_CONNECTION", "OPTIONAL_CONNECTION"]:
            data = json.loads(self.policy.read_text())
            data["symbols"]["X1"]["pins"]["1"]["rules"] = [rule]
            self.policy.write_text(json.dumps(data))
            self.assertEqual(self.inspect()["exit"], 4)

    def test_policy_digest(self):
        path = self.base/"bad.sqlite"
        path.write_bytes(b"invalid")
        with self.assertRaisesRegex(ValueError, "Revalidate"):
            pin_policy_checker.load(path)

    def test_policy_adapter(self):
        generic = {"1": dict(connection_policy="MUST_CONNECT MUST_CONNECT_THROUGH_COMPONENT",
                              reviewed_candidate_type="passive", path=dict(destination="GND"))}
        with patch.object(pin_policy_checker, "policies", return_value=generic):
            pin = pin_policy_checker.load(Path("generic.sqlite"))["symbols"]["U1"]["pins"]["1"]
        self.assertEqual(pin["destination"], "GND")
        self.assertIn("NO_RELEASE", pin["rules"])

    def test_configuration(self):
        self.make(1)
        self.project.write_text('{"erc":{"pin_map":[[1]],"rule_severities":{"pin_to_pin":"ignore"}}}')
        result = self.inspect()
        self.assertEqual(result["disabled_rules"], ["pin_to_pin"])
        self.assertEqual(result["pin_matrix"], [[1]])
        self.assertIn("ERC_CONFIGURATION_DIFFERENCE", result["classifications"])

    def test_partial_xml_cannot_clear_wire(self):
        self.make(2)
        path = self.d/"net.xml"
        path.write_text("<export><nets/></export>")
        result = self.inspect(netlist=path)
        self.assertEqual(result["exit"], 4)
        self.assertIn("FORBIDDEN_CONNECTION", [f["rule"] for f in result["findings"]])
        self.assertIn("NETLIST_ONLY_DISCREPANCY", result["classifications"])

    def test_bad_manifest(self):
        self.make(24)
        doc = dict(sheets=[], ignored_checks=[], included_severities=[])
        manifest = dict(commands=[], time="2026-01-01T00:00:00+00:00", inputs={})
        stale = erc_evidence.validate(manifest, {"leaf.kicad_sch":sha(self.d/"leaf.kicad_sch")},
                                      self.sch, self.project, self.lib, self.lib, {}, doc)
        self.assertTrue({"leaf.kicad_sch", "commands", "report_sha256", "config_sha256"} <= set(stale))

    def test_offline_cli(self):
        self.make(1)
        args = ["--offline","--schematic",str(self.sch),"--project",str(self.project),
                "--library","Lab="+str(self.lib),"--policy",str(self.policy)]
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()), patch("subprocess.run") as run:
            self.assertEqual(main(args), 0)
            self.assertEqual(main(args+["--strict"]), 4)
            self.assertEqual(main(args+["--output",str(self.sch)]), 2)
            run.assert_not_called()
