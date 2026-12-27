"""C02-V. Synthetic association tests and optional controlled qualification checks."""
import copy
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "generation"))
import connector_rules
import validate_electrical_policy as validator
from validate_symbol_architecture import reader


class Traceability(unittest.TestCase):
    def links(self, key, group, name, family, options=()):
        pin = dict(A=group, C=key, H="UPHY" if options else "SYSTEM", M="ST", L="CMOS", K="Input")
        return connector_rules.requirement_links(pin, {}, name, family, options)

    def test_management_has_no_line_rate(self):
        for k, group, name in (("H51", "MGBE_00", "GPIO26"), ("K49", "MGBE_01", "GPIO25")):
            links = self.links(k, group, name, "ETHERNET")
            self.assertNotIn("REQ-ETH-0202", links)
            self.assertNotIn("REQ-ETH-0203", links)
            self.assertIn("REQ-CON-0201", links)

    def test_rate_kept_conditional(self):
        links = self.links("Z1", "LANE", "PAIR", "MULTIFUNCTION", [("MGBE", "MGBE0", None, None)])
        self.assertEqual(links["REQ-ETH-0202"], "CONDITIONAL")

    def test_rgmii_unchanged(self):
        self.assertEqual(self.links("Z2", "GBE", "RGMII_TXC", "ETHERNET")["REQ-ETH-0203"], "SIGNAL")


@unittest.skipUnless(os.getenv("C02V_POLICY") and os.getenv("C02A_REVIEW") and os.getenv("C02A_PLAN"),
                     "Set C02V_POLICY, C02A_PLAN and C02A_REVIEW for controlled tests")
class PolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import json
        import validate_symbol_architecture as arch
        cls.plan = json.loads((Path(os.environ["C02A_PLAN"])/"architecture.json").read_text())
        cls.evidence = arch.evidence(Path(os.environ["C02A_REVIEW"]))[0]
        db = reader(Path(os.environ["C02V_POLICY"])/"electrical_policy.sqlite")
        cls.records = [dict(r) for r in db.execute("SELECT * FROM electrical_policy")]
        cls.edges = [tuple(r) for r in db.execute("SELECT contact_id,scope FROM requirement_links "
                                                "WHERE requirement_id='REQ-ETH-0202'")]
        db.close()

    def test_actual_links(self):
        self.assertEqual(len(self.edges), 4)
        for contact, scope in self.edges:
            pair = self.evidence[contact.removeprefix("ORIN-PIN-")]["pair"]
            self.assertEqual(scope, "CONDITIONAL")
            self.assertTrue(any(role[0] == "MGBE" for role in pair["options"]))

    def test_all_decisions(self):
        report = validator.verify_rows(self.records, self.plan, self.evidence)
        self.assertEqual((report["changed_types"], report["isolated"], report["overlap"]), (40, 279, 0))

    def mutate(self, position, reason, **fields):
        records = copy.deepcopy(self.records)
        next(r for r in records if r["connector_position"] == position).update(fields)
        with self.assertRaisesRegex(ValueError, reason):
            validator.verify_rows(records, self.plan, self.evidence)

    def test_missing_source(self):
        self.mutate("L53", "evidence", source_reference="")

    def test_duplicate(self):
        with self.assertRaisesRegex(ValueError, "coverage"):
            validator.verify_rows(self.records + self.records[:1], self.plan, self.evidence)

    def test_type_override(self):
        self.mutate("E26", "type", reviewed_candidate_type="output")

    def test_approval(self):
        self.mutate("L55", "approval", approval_status="APPROVED_FOR_ARCHITECTURE")

    def test_l52_direction_separate(self):
        self.mutate("L52", "L52", output_topology="PUSH_PULL")

    def test_quarantine(self):
        sample = next(r for r in self.records if r["pinmux_status"] == "QUARANTINED")
        self.mutate(sample["connector_position"], "quarantine", pinmux_status="ENABLED")

    def test_actual_domain(self):
        self.mutate("D37", "voltage", voltage_domain="SYS_VIN_HV")

    def test_missing_role_evidence(self):
        self.mutate("H51", "release", firmware_qualification="QUALIFIED")
