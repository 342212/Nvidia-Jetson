"""Deliberate wiring faults. Only aggregate test verdicts may leave the private workspace."""
import argparse
import json
import os
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import check_connection_policy as checker
from validate_symbol_architecture import VAL


def node(ref, pin, kind="passive"):
    return dict(ref=ref, pin=pin, type=kind)


def graph(nets=None, parts=None, assignments=None):
    return dict(nets=nets or {}, components=parts or {}, assignments=assignments or {})


def strap(value="0R", fitted=True, destination="GND"):
    nets = {"TEST_STRAP": [node("U1", "J62"), node("R1", "1")],
            destination: [node("R1", "2"), node("Z1", "1")]}
    return graph(nets, {"R1": dict(kind="RESISTOR", fitted=fitted, value=value), "Z1": {}})


def loop():
    return graph({"GND": [node("U1", "A3"), node("Z1", "1")],
                  "BUTTON_RETURN": [node("U1", "L63"), node("S1", "1")]},
                 {"S1": dict(kind="SWITCH"), "Z1": {}})


def cases(policy):
    yield "series_resistor", ["J62"], strap(), None
    yield "reverse_resistor", ["J62"], graph(
        {"REF": [node("U1", "J62"), node("R1", "2")], "GND": [node("R1", "1"), node("Z1", "1")]},
        {"R1": dict(kind="RESISTOR", value="0.0", fitted=True), "Z1": {}}), None
    yield "floating", ["J62"], graph(), "FLOATING_STRAP"
    yield "direct_ground", ["J62"], graph({"GND": [node("U1", "J62")]}), "GROUND_BYPASS"
    yield "missing_resistor", ["J62"], graph({"SIG": [node("U1", "J62")]}), "MISSING_RESISTOR"
    yield "not_fitted", ["J62"], strap(fitted=False), "MISSING_RESISTOR"
    yield "wrong_value", ["J62"], strap("10k"), "RESISTANCE"
    yield "unrelated_signal", ["J62"], strap(destination="CLOCK"), "MISSING_GROUND_PATH"
    wire = strap()
    wire["nets"].pop("GND")
    yield "one_terminal", ["J62"], wire, "RESISTOR_TERMINALS"
    wire = strap()
    wire["nets"]["GND"].pop()
    yield "no_ground_node", ["J62"], wire, "MISSING_GROUND_PATH"
    wire = strap()
    wire["nets"]["TEST_STRAP"].append(node("Z1", "2", "output"))
    yield "additional_load", ["J62"], wire, "STRAP_BRANCH"
    wire = strap()
    wire["nets"]["GND"].extend(wire["nets"].pop("TEST_STRAP"))
    yield "parallel_bypass", ["J62"], wire, "GROUND_BYPASS"
    yield "loop_unused", ["A3", "L63"], graph(), None
    yield "reference_loop", ["A3", "L63"], loop(), None
    wire = loop()
    wire["nets"]["BUTTON_RETURN"][1]["type"] = "output"
    yield "loop_drive", ["A3", "L63"], wire, "LOOP_DRIVE"
    wire = loop()
    wire["nets"]["GND"].extend(wire["nets"].pop("BUTTON_RETURN"))
    yield "loop_short", ["A3", "L63"], wire, "LOOP_BYPASS"
    yield "loop_missing_end", ["A3", "L63"], graph({"GND": [node("U1", "A3")]}), "LOOP_TOPOLOGY"
    yield "open_reserved", ["L53"], graph(), None
    yield "industrial_rail", ["L53"], graph({"SYS_VIN_SV": [node("U1", "L53")]}), "INDUSTRIAL_SUPPLY"
    yield "commercial_power", ["L53"], graph({"VCC": [node("U1", "L53")]}), "RESERVED_USE"
    yield "industrial_variant", ["L53"], dict(graph(), variant="JAOi"), "VARIANT_MIX"
    yield "reserved_gpio", ["H48"], graph(assignments={"H48": {"function": "GPIO"}}), "RESERVED_USE"
    yield "legacy_alias", ["L41"], graph(assignments={"L41": {"legacy_alias": True}}), "LEGACY_PROMOTION"
    for key in ("E26", "E27"):
        yield "clock_override_"+key, [key], graph(assignments={key: {"direction": "Output"}}), "DIRECTION_OVERRIDE"
    yield "active_high", ["L55"], graph(assignments={"L55": {"drive": "HIGH"}}), "ACTIVE_HIGH"
    yield "push_pull_fault", ["L55"], graph({"N": [node("U1", "L55", "input"), node("Z", "1", "output")]},
                                          {"Z": {}}), "ACTIVE_HIGH"
    yield "rtc_interval", ["D37"], graph(assignments={"D37": {"range_v": [1.8, 5.4]}}), "RTC_RANGE"
    yield "rtc_source", ["D37"], graph(assignments={"D37": {"source": "SUPERCAPACITOR"}}), "RTC_SOURCE"
    yield "wrong_domain", ["A61"], graph(assignments={"A61": {"voltage_domain": "3.3"}}), "WRONG_DOMAIN"
    yield "role_selection", ["H51"], graph(assignments={"H51": {"mode": "automatic"}}), "UNSUPPORTED_SELECTION"
    yield "promotion", ["J60"], graph(assignments={"J60": {"type": "output"}}), "TYPE_OVERRIDE"
    yield "approval", ["L52"], graph(assignments={"L52": {"approval": "APPROVED"}}), "UNAUTHORIZED_APPROVAL"
    yield "missing_evidence", ["A61"], graph(assignments={"A61": {"evidence": ""}}), "UNAVAILABLE"
    yield "no_production_netlist", ["J62"], None, "UNAVAILABLE"
    yield "duplicate_pin", ["J62"], graph({"GND": [node("U1", "J62")]*2}), "DUPLICATE_TERMINAL"
    for key, p in policy.items():
        if p["pinmux_status"] == "QUARANTINED":
            yield "quarantined_template", [key], graph(assignments={key: {"pinmux": "enable"}}), "PINMUX_QUARANTINE"
        if "MUST_REMAIN_UNCONNECTED" in p["connection_policy"].split():
            yield "reserved_attachment", [key], graph({"SIGNAL": [node("U1", key, "no_connect")]}), "RESERVED_USE"
        if p["isolation"] == "LEGACY_OPEN":
            yield "obsolete_role", [key], graph(assignments={key: {"function": p["legacy_signal_name"]}}), "LEGACY_PROMOTION"
        if p.get("path", {}).get("path") == "DIRECT":
            net = p["path"]["destination"]
            yield "valid_"+net, [key], graph({net: [node("U1", key, "power_in"), node("Z", "1")]}, {"Z": {}}), None
            yield "missing_"+net, [key], graph(), "MISSING_RETURN" if net == "GND" else "MISSING_SUPPLY"
        if "ELECTRICAL_BLOCKED" in p["connection_policy"].split():
            yield "critical_net", [key], graph({"SIGNAL": [node("U1", key)]}), "BLOCKED_USE"


def exercise(policy):
    results = Counter()
    for name, keys, fixture, expected in cases(policy):
        result = checker.audit({key: policy[key] for key in keys}, fixture, synthetic=True)
        if expected == "UNAVAILABLE":
            ok = result["result"] == "INSUFFICIENT_EVIDENCE" and result["unavailable"]
        elif expected:
            ok = result["result"] == "FAIL" and expected in {r["rule"] for r in result["errors"]}
        else:
            ok = result["result"] == "SYNTHETIC_PASS"
        if not ok or result["electrical_design_verified"]:
            raise AssertionError((name, expected, result))
        results[name, expected or "SYNTHETIC_PASS", result["result"]] += 1
    outcomes = Counter()
    for (_, _, observed), count in results.items():
        outcomes[observed] += count
    return dict(total=sum(results.values()), outcomes=outcomes, all_matched=True,
                expected_rejections=outcomes["FAIL"], production_verified=False,
                cases=[dict(case=k[0], expected=k[1], observed=k[2], passed=n) for k, n in sorted(results.items())])


class ExportTests(unittest.TestCase):
    def test_kicad_xml(self):
        with TemporaryDirectory() as d:
            path = Path(d)/"example.xml"
            path.write_text('''<export><components><comp ref="R1"><value>0R</value>
              <libsource lib="Device" part="R"/><property name="dnp"/></comp></components>
              <nets><net name="TEST"><node ref="R1" pin="1" pintype="passive"/></net></nets></export>''')
            graph = checker.read_xml(path)
            self.assertFalse(graph["components"]["R1"]["fitted"])
            self.assertEqual(graph["nets"]["TEST"][0]["pin"], "1")

    def test_erc_matrix(self):
        doc = json.loads((VAL/"C02V_erc_experiments.json").read_text())
        self.assertEqual(doc["kicad"], "10.0.9")
        self.assertEqual(len(doc["experiments"]), 91)
        d = {r["case"]: {v["rule"] for v in r["violations"]} for r in doc["experiments"]}
        self.assertIn("pin_to_pin", d["output-output"])
        self.assertIn("no_connect_connected", d["output-no_connect"])
        self.assertIn("power_pin_not_driven", d["power_in-power_in"])
        self.assertFalse(d["power_in-marked"])


@unittest.skipUnless(os.getenv("C02V_POLICY"), "Set C02V_POLICY for full fixture sweep")
class ConnectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.policy = checker.policies(Path(os.environ["C02V_POLICY"])/"electrical_policy.sqlite")

    def test_fixtures(self):
        report = exercise(self.policy)
        counts = {r["case"]: r["passed"] for r in report["cases"]}
        self.assertEqual(counts["reserved_attachment"], 37)
        self.assertEqual(counts["quarantined_template"], 55)
        self.assertEqual(counts["obsolete_role"], 6)
        self.assertEqual(counts["critical_net"], 6)

    def test_production_denied(self):
        result = checker.audit({"J62": self.policy["J62"]}, strap())
        self.assertIn("CONNECTION_NOT_RELEASED", {r["rule"] for r in result["errors"]})
        self.assertIn("SOURCE_ERC_REQUIRED", result["unavailable"])
        self.assertFalse(result["electrical_design_verified"])

    def test_split_nc_requires_erc(self):
        sample = graph({"unconnected-(U1-RSVD-PadL53)": [node("U1", "L53", "no_connect")]}, {"U1": {}})
        result = checker.audit({"L53": self.policy["L53"]}, sample)
        self.assertIn("SOURCE_ERC_REQUIRED", result["unavailable"])
        self.assertEqual(result["result"], "INSUFFICIENT_EVIDENCE")
        erc = {"kicad_version": "10.0.9", "included_severities": ["error", "warning"],
               "ignored_checks": [], "sheets": [{"violations": [{"type": "no_connect_connected"}]}]}
        result = checker.audit({"L53": self.policy["L53"]}, sample, erc=erc)
        self.assertIn("no_connect_connected", {r["rule"] for r in result["errors"]})


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--policy", required=True, type=Path)
    cli.add_argument("--report", required=True, type=Path)
    args = cli.parse_args()
    report = exercise(checker.policies(args.policy))
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")
    print(report["total"], report["outcomes"])
