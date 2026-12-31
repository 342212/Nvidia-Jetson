"""Commercial power guards and synthetic physics. No private sources needed."""

from pathlib import Path
from fractions import Fraction as F
import sys, unittest, json

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "power"))
import contracts, domains, sequence, examples
from flow import (
    solve,
    sensitivity as s,
    value,
    conversion,
    wiring,
    contact,
    check_limit,
    startup,
)


class Power(unittest.TestCase):
    def setUp(self):
        self.g = domains.domains()
        self.t = sequence.transitions()
        self.x = examples.example()

    def reject_domain(self, name, **values):
        next(r for r in self.g if r["id"] == name).update(values)
        self.assertRaises(ValueError, domains.validate, self.g)

    def test_coverage(self):
        domains.validate(self.g)
        self.assertEqual(
            set.union(*(set(n["sheets"].split()) for n in self.g)),
            {"SUB-%02d" % i for i in range(1, 42)},
        )

    def test_omitted_sheet(self):
        self.reject_domain("FAN", sheets="SUB-08")

    def test_industrial(self):
        self.reject_domain("HV", purpose="SYS_VIN_SV")

    def test_missing(self):
        self.reject_domain("HV", source="GHOST")

    def test_duplicate(self):
        self.reject_domain("MV", consumer="Module high input")

    def test_startup_loop(self):
        self.reject_domain("CTRL", requires="IO")

    def test_unsupported(self):
        self.reject_domain("CTRL", current="0")

    def test_stress_voltage(self):
        self.reject_domain("HV", voltage="EL001")

    def test_backfeed(self):
        self.reject_domain("GPIO", backfeed="NONE")

    def test_early(self):
        self.reject_domain("IO", enable="ALWAYS")

    def test_shutdown(self):
        self.reject_domain("IO", shutdown="NONE")

    def test_stale(self):
        lock = json.loads((contracts.A / "evidence.lock.json").read_text())
        self.assertEqual(lock, contracts.evidence())
        key = next(iter(lock))
        lock[key] = "stale"
        contracts.check_evidence()
        self.assertRaises(ValueError, contracts.check_evidence, lock)

    def test_stress_current(self):
        for ref in ["EL005", "EL006", "EL008", "REQ-PWR-0006", "EL014"]:
            self.assertRaises(
                ValueError,
                value,
                (6, "A", ref),
                "A",
                "VERIFIED",
                {ref: (6, "A", "OPERATING")},
            )

    def test_unreviewed(self):
        self.assertRaises(ValueError, value, (6, "A", "UNKNOWN"), "A", "VERIFIED")
        self.assertRaises(ValueError, value, s(6, "A"), "A", "VERIFIED")

    def test_supply_table(self):
        r = contracts.read(contracts.A / "MODULE_POWER_REQUIREMENTS.csv")
        self.assertEqual(
            r, [{k: str(v) for k, v in q.items()} for q in contracts.requirements()]
        )
        self.assertEqual([v["contacts"] for v in r], ["39", "10", "1"])
        self.assertTrue(
            all(
                v["peak_A"] == v["normal_A"] == "UNKNOWN" and v["sizing"] == "DENIED"
                for v in r
            )
        )

    def test_states(self):
        self.assertEqual(sequence.validate(self.t), (19, 64))

    def test_control_owner(self):
        self.t[6]["owner"] = "module"
        self.assertRaises(ValueError, sequence.validate, self.t)

    def test_active_polarity(self):
        next(t for t in self.t if t["signal"] == "L55")["polarity"] = "HIGH"
        self.assertRaises(ValueError, sequence.validate, self.t)

    def test_drive(self):
        self.t[5]["topology"] = "PUSH_PULL"
        self.assertRaises(ValueError, sequence.validate, self.t)

    def test_missing_drain(self):
        self.assertRaises(
            ValueError,
            sequence.validate,
            [r for r in self.t if not (r["start"] == "SOFT" and r["end"] == "DRAIN")],
        )

    def test_timing(self):
        v = {
            r["id"]: r for r in contracts.read(contracts.A / "POWER_TIMING_GUARDS.csv")
        }
        self.assertEqual(
            [v[x]["usage"] for x in ["EL047", "EL048", "EL049"]],
            ["OBSERVE_ONLY", "OBSERVE_ONLY", "AMBIGUOUS"],
        )
        self.assertEqual(v["EL049"]["max"], "UNKNOWN")
        self.assertNotIn("SOFT", v["EL052"]["cases"])

    def test_units(self):
        self.assertEqual(value(s(45, "mA"), "A").lo, F(9, 200))
        self.assertEqual(value(s(50, "uA"), "A").lo, F(1, 20000))
        self.assertRaises(ValueError, value, s(1, "A"), "V")
        self.assertRaises(ValueError, value, s(1, "kV"), "V")

    def test_efficiency(self):
        a, b = conversion(value(s(8, "W"), "W"), value(s(80, "%"), "ratio"))
        self.assertEqual((a.lo, b.hi), (10, 2))

    def test_bad_eta(self):
        for v in [0, 1.1]:
            self.assertRaises(
                ValueError, conversion, None, value(s(v, "ratio"), "ratio")
            )

    def test_contact(self):
        c = contact(6, 10, 1.25, 0.04)
        self.assertEqual(c["peak_A"], F(3, 4))
        self.assertEqual(c["peak_V"], F(3, 100))
        self.assertEqual(c["total_W"], F(145, 1000))
        self.assertEqual(c["peak_A"] + 9 * c["other_A"], 6)
        self.assertRaises(ValueError, contact, 1, 0, 1, 0.04)

    def test_wire(self):
        drop, loss = wiring(value(s(2, "A"), "A"), value(s(25, "mohm"), "ohm"))
        self.assertEqual((drop.lo, loss.hi), (F(1, 20), F(1, 10)))

    def evaluate(self, state="RUN"):
        return solve(self.x, state, {"stage": "bench"})

    def test_loss_and_bias(self):
        r = self.evaluate()
        self.assertEqual(r["bench"]["input_W"].hi, F(635, 100))
        self.assertEqual(r["stage"]["iq_W"].hi, F(1, 10))
        self.assertEqual(r["cable"]["input_W"].hi, 5)

    def test_duplicate_bias(self):
        self.x[2]["iq_policy"] = "INCLUDED"
        self.assertRaises(ValueError, self.evaluate)

    def test_missing_iq(self):
        self.x[2].pop("iq")
        self.assertIsNone(self.evaluate()["bench"]["input_W"])

    def test_unknown(self):
        self.x[4].pop("current")
        self.assertIsNone(self.evaluate()["bench"]["input_W"])
        self.assertIsNone(examples.unresolved()["EXT"]["input_W"])

    def test_invalid_voltage(self):
        self.x[0]["voltage"] = s(0, "V")
        self.assertRaises(ValueError, self.evaluate)

    def test_drop_mismatch(self):
        self.x[3]["resistance"] = s(150, "mohm")
        r = self.evaluate()
        self.assertEqual(r["cable"]["headroom"], "DEFICIT")
        self.assertIsNone(r["bench"]["input_W"])

    def test_exclusive(self):
        self.assertRaises(ValueError, solve, self.x, "RUN")
        r = solve(self.x, "RUN", {"stage": "alternate"})
        self.assertEqual(r["bench"]["input_W"].hi, 0)
        self.assertEqual(r["alternate"]["input_W"].hi, F(635, 100))

    def test_consumer_duplication(self):
        self.x[5]["consumer"] = "test load"
        self.assertRaises(ValueError, self.evaluate)

    def test_energy(self):
        self.assertNotIn("pulse", self.evaluate("START"))
        self.assertEqual(self.evaluate("START")["storage"]["event_J"].lo, F(1, 800))
        self.assertEqual(self.evaluate("PULSE")["pulse"]["event_J"].hi, F(1, 100))
        self.assertNotIn("storage", self.evaluate("PULSE"))

    def test_limit(self):
        self.x[0]["limit"] = s(1, "A")
        self.assertEqual(self.evaluate("PULSE")["bench"]["limit"], "EXCEEDED")
        self.assertEqual(self.evaluate()["bench"]["limit"], "WITHIN_SCENARIO")

    def test_network_loop(self):
        self.x[2]["parents"] = ["cable"]
        self.assertRaises(ValueError, self.evaluate)

    def test_missing_upstream(self):
        self.x[4]["parents"] = ["missing"]
        self.assertRaises(ValueError, self.evaluate)

    def test_omitted_monitor(self):
        self.reject_domain("MV", requires="CTRL")

    def test_switched_bypass(self):
        self.reject_domain("CAM", source="BUS")

    def test_window(self):
        self.reject_domain("HV", states="OFF START")

    def test_positive_verified(self):
        src = {"bench measurement": (5, "V", "OPERATING")}
        self.assertEqual(
            value((5, "V", "bench measurement"), "V", "VERIFIED", src).lo, 5
        )

    def test_bus_voltage(self):
        self.x.append(dict(id="bus", kind="bus", parents=["cable"]))
        self.x[4]["parents"] = ["bus"]
        self.assertEqual(self.evaluate()["bench"]["input_W"].hi, F(635, 100))
        self.x[-1]["voltage"] = s(11, "V")
        self.assertRaises(ValueError, self.evaluate)

    def test_duration(self):
        self.x[5]["duration"] = s(0, "ms")
        self.assertRaises(ValueError, self.evaluate, "PULSE")

    def test_case_separation(self):
        cases = {k: sequence.guards(k) for k in ["SOFT", "BUTTON", "FAULT", "START"]}
        self.assertEqual(set(cases["SOFT"]), {"EL051", "IO_OFF"})
        self.assertEqual(set(cases["START"]), {"EL046", "MV_FIRST"})
        self.assertEqual(cases["BUTTON"]["BTN_MAIN"]["origin"], "L54 fall")
        self.assertEqual(cases["FAULT"]["EL052"]["origin"], "Event")
        self.assertTrue(all("EL049" not in g for g in cases.values()))
