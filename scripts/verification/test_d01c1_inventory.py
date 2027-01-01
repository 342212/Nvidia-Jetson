import unittest, json, tempfile
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from d01c1 import coverage as audit


class Coverage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        private = tempfile.TemporaryDirectory()
        cls.addClassCleanup(private.cleanup)
        cls.folder = Path(private.name) / "frozen"
        cls.expected = audit.witness(cls.folder)

    def test_coverage(self):
        self.assertEqual(
            audit.coverage(self.expected, *audit.inputs()), audit.inv.read(audit.TARGET)
        )

    def test_original_controls(self):
        with redirect_stdout(StringIO()):
            audit.inv.check(self.folder)
        self.assertEqual(
            len(json.loads((self.folder / "inventory.json").read_text())["rejected"]), 9
        )

    def test_policy(self):
        protocol = json.loads((audit.HERE / "checkpoint1_controls.json").read_text())[
            "inventory"
        ]
        for label in protocol["valid"] + protocol["invalid"]:
            with self.subTest(label=label):
                data = audit.inputs()
                loads, cases, matrix, rails, assumptions = data
                index = {r["id"]: r for r in loads}
                lock = audit.LOCK.copy()
                if label == "reordered":
                    loads.reverse()
                elif label == "missing_consumer":
                    loads.remove(index["USB_HUB"])
                elif label == "duplicate_owner":
                    loads.append(dict(index["SEQ"], subsystem="SUB-11"))
                elif label == "wrong_domain":
                    index["FAN1"]["domain"] = "IO"
                elif label == "wrong_voltage":
                    index["CPU_HV"]["required_voltage"] = "EL013"
                elif label == "split_claim":
                    index["CPU_MV"]["classification"] = "VERIFIED_REQUIREMENT"
                elif label == "split_value":
                    for r in matrix:
                        if r["scenario"] == "S12" and r["id"] in ["CPU_HV", "CPU_MV"]:
                            r["high_W"] = "30"
                elif label == "missing_rail":
                    rails.pop(1)
                elif label == "commercial_sv":
                    rails.append(dict(rails[1], supply="SYS_VIN_SV"))
                elif label == "missing_rtc":
                    loads.remove(index["BACKUP"])
                elif label == "reserve":
                    next(r for r in assumptions if r["id"] == "G13a")["nominal"] = ".5"
                elif label == "bad_state":
                    cases[0]["state"] = "RUN"
                elif label == "standby_dynamic":
                    next(
                        r
                        for r in matrix
                        if r["scenario"] == "S01" and r["id"] == "SSD1"
                    )["activation"] = "ON"
                elif label == "stale_hash":
                    lock[next(iter(lock))] = "0" * 64

                def check():
                    audit.verify_lock(lock)
                    audit.qualify(self.expected, *data)

                if label in protocol["invalid"]:
                    with self.assertRaises(AssertionError):
                        check()
                else:
                    check()
