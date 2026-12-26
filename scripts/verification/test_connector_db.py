"""A06-C synthetic regressions, plus controlled full builds with A06C_FILES."""
import csv
import os
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "generation"))
import build_connector_db as build
import connector_rules as rules
from validate_connector_db import check_uphy, validate, verify_pairs


def synthetic():
    """Synthetic population with deliberate holes. Only published regression keys are fixed."""
    matrix = {1: {chr(i+66): letter for i, letter in enumerate("ABCDEFGHJKL")}}
    positions = []
    for n in range(1, 66):
        row = matrix[n+1] = {"A": str(n)}
        for col, letter in matrix[1].items():
            if n in (1, 2, 64, 65) and letter in "ABKL":
                continue
            k = letter+str(n)
            positions.append(k)
            row[col] = rules.EXCEPTIONS.get(k, rules.CRITICAL.get(k, "TEST_"+k))
    with (build.ROOT / build.baseline.HISTORY["contacts"]).open(encoding="utf-8") as stream:
        old = {r["contact"]: r for r in csv.DictReader(stream)}
    table, mux = {}, {}
    for k in positions:
        current = rules.CRITICAL.get(k, "TEST_"+k)
        alias = "OLD_"+k
        table[int(old[k]["PIN_row"]) if k in old else 2000+len(table)] = {
            "C": k, "D": current, "E": alias}
        if k in old and k != "H48":
            mux[int(old[k]["MUX_row"])] = {"A": k, "B": alias if k in rules.LEGACY else current}
    for k in ["F51"] + [k for k in positions if k not in old and k != "F51"]:
        if len(mux) == 389:
            break
        mux[3000+len(mux)] = {"A": k, "B": rules.CRITICAL.get(k, "TEST_"+k),
                              "BK": "H48" if k == "F51" else "ZZ2"}
    return table, matrix, mux


class ContactTests(unittest.TestCase):
    def setUp(self):
        self.pins, self.grid, self.mux = synthetic()

    def audit(self):
        return build.reconcile(self.pins, self.grid, self.mux, {})

    def test_inventory(self):
        a, b, c = self.audit()
        self.assertEqual(len(a), 699)
        self.assertEqual(set(a), set(b))
        self.assertEqual(len(c), 389)

    def test_missing(self):
        del self.pins[78]
        self.assertRaisesRegex(ValueError, "inventory", self.audit)

    def test_duplicate(self):
        self.pins[12345] = self.pins[78]
        self.assertRaisesRegex(ValueError, "duplicate", self.audit)

    def test_unexpected(self):
        self.grid[2]["B"] = "TEST_A1"
        self.assertRaisesRegex(ValueError, "inventory", self.audit)

    def test_label_corruption(self):
        self.grid[4]["C"] += " "
        self.assertRaisesRegex(ValueError, "matrix annotation", self.audit)

    def test_positions(self):
        self.assertEqual(build.position("H6"), ("H", 6))
        for invalid in ("H06", "h6", " H6", "H6 ", "H6\n", "H６", "Ｈ6", "H0", "H\u200b6", "6H", "AA4"):
            with self.subTest(invalid=invalid):
                self.assertRaises(ValueError, build.position, invalid)

    def test_package_is_not_connector(self):
        next(r for r in self.mux.values() if r["A"] == "F51")["BK"] = "F51"
        self.assertRaisesRegex(ValueError, "package", self.audit)

    def test_unresolved_legacy(self):
        self.pins[400]["E"] = "UNRELATED"
        self.assertRaisesRegex(ValueError, "legacy", self.audit)

    def test_alias_promotion(self):
        self.mux[1109]["B"] = "RSVD"
        self.assertRaisesRegex(ValueError, "alias", self.audit)

    def test_reserved(self):
        for pos in ("L53", "L41", "J62"):
            props = rules.electrical({"C":pos, "K":"Input", "L":"Power: 3.3V"}, {}, "RSVD")
            self.assertIsNone(props[0])
            self.assertIsNone(props[3])
            self.assertEqual(rules.candidate(pos, "RESERVED", props[0], None)[0], "unspecified")
            self.assertEqual("zero-ohm" in props[12], pos == "J62")

    def test_never_infer_tolerance(self):
        row = dict(C="A4", K="Bidir", L="Open-Drain, 1.8V (3.3V tolerant)", M="DD", N="0")
        result = rules.electrical(row, {}, "SYNTHETIC_N")
        self.assertEqual(result[3:6], ("1.8", None, None))
        self.assertIsNone(result[7])
        self.assertEqual(result[10], "0")

    def test_pair_polarity(self):
        pin = dict(D="USB8_N", J="USB 2.0 Port 8 Data+", L="USB2 Diff pair", K="Bidir")
        self.assertRaisesRegex(ValueError, "polarity", rules.pair_member, pin, {})

    def test_missing_pair_member(self):
        self.assertRaisesRegex(ValueError, "missing", list,
                               build.pair_rows({"TEST": {"P": ("ABC", (), [], 1)}}))

    def test_duplicate_pair(self):
        contacts = {s:dict(module_signal_name="TEST_"+s, electrical_direction="Input") for s in "PN"}
        pair = ("PAIR-TEST", "P", "N", "TEST", None, None, "Input", "MODULE", "P/N",
                "fixture", "SOURCE_MATCH_ONLY")
        self.assertRaisesRegex(ValueError, "reused", verify_pairs, [pair, pair], contacts, {})

    def test_controller(self):
        self.assertRaisesRegex(ValueError, "controller", check_uphy, "UPHY_TX12", "UPHY1",
                               "0", [("PCIE", "C7", "0")])

    def test_lane(self):
        self.assertRaisesRegex(ValueError, "lane", check_uphy, "UPHY_RX12", "UPHY1", "1", [])

    def test_hash(self):
        self.assertRaisesRegex(ValueError, "SHA-256", build.checked, b"bad", {"MUX":{"sha256":"0"}}, "MUX")

    def test_foreign_key_and_type(self):
        conn = sqlite3.connect(":memory:")
        self.addCleanup(conn.close)
        conn.executescript(build.INIT.read_text())
        for kind, expected in [("input", "FOREIGN KEY"), ("bogus", "CHECK")]:
            with self.assertRaisesRegex(sqlite3.IntegrityError, expected):
                conn.execute("INSERT INTO kicad_pin_type_candidates VALUES "
                             "('orphan',?,'MODULE','fixture','LOW','INDEPENDENT_REVIEW','test')", (kind,))


@unittest.skipUnless(os.getenv("A06C_FILES"), "Set A06C_FILES for controlled integration tests")
class ControlledTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        files = Path(os.environ["A06C_FILES"])
        cls.sources = build.read_sources(files / "MUX.xlsm", files / "DG.pdf")
        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name)
        cls.report = build.generate(cls.root, cls.sources)
        cls.path = cls.root / build.DATA / build.NAME

    def setUp(self):
        self.conn = sqlite3.connect(self.path)
        self.addCleanup(self.conn.close)
        self.conn.execute("PRAGMA foreign_keys=ON")
        self.conn.execute("BEGIN")

    def reject(self, sql, error):
        with self.assertRaisesRegex((ValueError, sqlite3.IntegrityError), error):
            self.conn.execute(sql)
            validate(self.conn, self.sources)

    def test_inventory(self):
        self.assertEqual(self.report["physical_contacts"], 699)
        self.assertEqual(self.report["mux"], {"ABSENT":310, "EXACT":383, "LEGACY_ONLY":6})
        self.assertEqual(self.report["pair_count"], 93)
        self.assertEqual(self.report["pair_status"]["DIRECTION_HOLD"], 1)
        self.assertFalse(self.conn.execute("PRAGMA foreign_key_check").fetchall())
        self.assertEqual(self.conn.execute("SELECT count(*) FROM contacts WHERE "
                         "contact_id='ORIN-PIN-'||connector_position").fetchone()[0], 699)

    def test_source_reference(self):
        self.reject("UPDATE contact_sources SET source_row=1 WHERE role='MATRIX'", "contact_sources")

    def test_reserved_misuse(self):
        self.reject("UPDATE kicad_pin_type_candidates SET candidate_type='no_connect' "
                    "WHERE contact_id='ORIN-PIN-H48'", "reserved")

    def test_legacy_promotion(self):
        self.reject("UPDATE contact_functions SET disposition='REFERENCE_ONLY' "
                    "WHERE contact_id='ORIN-PIN-L41'", "reserved function")

    def test_industrial_leakage(self):
        self.reject("UPDATE contact_registry SET module_signal_name='SYS_VIN_SV' "
                    "WHERE contact_id='ORIN-PIN-L53'", "CHECK")

    def test_voltage(self):
        self.reject("UPDATE contact_electrical_properties SET nominal_voltage='5' "
                    "WHERE contact_id='ORIN-PIN-H6'", "contact_electrical_properties")

    def test_package_join(self):
        self.reject("UPDATE contact_registry SET soc_package_ball=connector_position "
                    "WHERE contact_id='ORIN-PIN-F51'", "contact_registry")

    def test_unknown_requirement(self):
        self.reject("INSERT INTO contact_requirements VALUES ('ORIN-PIN-L53','REQ-FAKE-0000','SIGNAL')",
                    "FOREIGN KEY")

    def test_deterministic(self):
        with TemporaryDirectory() as tmp:
            second = Path(tmp)
            self.assertEqual(build.generate(second, self.sources), self.report)
            for file in self.root.rglob("*"):
                if file.is_file():
                    self.assertEqual(file.read_bytes(), (second / file.relative_to(self.root)).read_bytes(),
                                     file.name)
