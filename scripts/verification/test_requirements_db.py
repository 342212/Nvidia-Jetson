"""Exercise the real A06-P data, with mutations confined to temporary copies."""
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "generation"))
import build_requirements_db as db


class RequirementsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.folder = Path(tmp.name)
        cls.summary = db.generate(cls.folder)
        cls.path = cls.folder / db.DB / db.NAME
        cls.sheets = db.hierarchy()

    def setUp(self):
        self.conn = sqlite3.connect(self.path)
        self.addCleanup(self.conn.close)
        self.conn.execute("PRAGMA foreign_keys=ON")
        self.conn.execute("BEGIN")  # close rolls each mutation back

    def reject(self, sql, match=None):
        with self.assertRaisesRegex((ValueError, sqlite3.IntegrityError), match or "."):
            self.conn.execute(sql)
            db.validate(self.conn, self.sheets)

    def test_build(self):
        self.assertEqual(self.summary["result"], "PASS")
        self.assertEqual(self.summary["limits"], 77)
        self.assertEqual(self.summary["atomic_limit_rows"], 79)
        self.assertEqual(self.summary["guide_topics"], 30)
        self.assertEqual(self.summary["sheets"], 41)
        self.assertEqual(self.summary["variants"]["JAOi only"], 4)
        self.assertEqual(self.conn.execute("SELECT count(*) FROM commercial_baseline "
                                           "WHERE parameter='SYS_VIN_SV'").fetchone()[0], 0)
        self.assertEqual(self.conn.execute("SELECT minimum_value,maximum_value FROM requirements "
                                           "WHERE requirement_id='REQ-SEQ-0049'").fetchone(),
                         (None, "≤0 to 25"))

    def test_deterministic(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp)
            self.assertEqual(db.generate(out), self.summary)
            for path in self.folder.rglob("*"):
                if path.is_file():
                    self.assertEqual(path.read_bytes(), (out / path.relative_to(self.folder)).read_bytes(),
                                     path.name)

    def test_bad_header(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            path.write_text("unknown,header\n")
            with self.assertRaisesRegex(ValueError, "header mismatch"):
                db.load(self.conn, "requirements", path)

    def test_missing_reference(self):
        self.reject("DELETE FROM requirement_sources WHERE requirement_id='REQ-USB-0205'",
                    "missing source")

    def test_duplicate(self):
        self.reject("INSERT INTO requirements SELECT * FROM requirements LIMIT 1", "UNIQUE")

    def test_range(self):
        self.reject("UPDATE requirements SET minimum_value='11' WHERE requirement_id='REQ-USB-0205'",
                    "invalid range")

    def test_illegal_status(self):
        self.reject("UPDATE requirements SET engineering_status='DONE'", "CHECK")

    def test_premature_approval(self):
        self.reject("UPDATE requirements SET engineering_status='APPROVED_FOR_DESIGN' "
                    "WHERE requirement_id='REQ-USB-0205'", "unauthorized state")

    def test_unit(self):
        self.reject("UPDATE requirements SET unit='watts?' WHERE requirement_id='REQ-USB-0205'",
                    "invalid unit")

    def test_sv_leak(self):
        self.reject("UPDATE requirements SET applicable_variant='JAO commercial 64GB' "
                    "WHERE requirement_id='REQ-PWR-0014'", "changed limit")

    def test_sv_dependency(self):
        self.reject("INSERT INTO requirement_dependencies VALUES "
                    "('REQ-PWR-0201','REQ-SEQ-0035','incorrect')", "variant leakage")

    def test_variant(self):
        self.reject("UPDATE requirements SET applicable_variant='Thor'", "CHECK")

    def test_orphan_sheet(self):
        self.reject("UPDATE requirements SET subsystem_id='SUB-99'", "FOREIGN KEY")

    def test_stale_file(self):
        self.reject("UPDATE subsystem_registry SET schematic_filename='fake' "
                    "WHERE subsystem_id='SUB-01'", "native hierarchy")

    def test_acceptance(self):
        self.reject("UPDATE requirement_verification SET acceptance_criteria=''", "missing acceptance")

    def test_conflict_promotion(self):
        self.reject("UPDATE requirements SET source_status='SOURCE_VERIFIED' "
                    "WHERE requirement_id='REQ-USB-0203'", "contradictory evidence")

    def test_unlinked_conflict(self):
        self.reject("DELETE FROM requirement_conflicts WHERE conflict_id='C020'", "unlinked")

    def test_absolute_target(self):
        self.reject("UPDATE requirements SET requirement_type='PROJECT_TARGET' "
                    "WHERE requirement_id='REQ-PWR-0001'", "stress rating misuse")

    def test_absolute_reclassification(self):
        self.reject("UPDATE requirements SET value_class='NOMINAL' "
                    "WHERE requirement_id='REQ-PWR-0001'", "wrong limit class")

    def test_missing_condition(self):
        self.reject("UPDATE requirements SET applicability_condition=NULL", "NOT NULL")

    def test_unknown_source_record(self):
        self.reject("UPDATE requirement_sources SET original_record_id='DG99' "
                    "WHERE original_record_id='DG17'", "unknown original")

    def test_changed_limit(self):
        self.reject("UPDATE requirements SET maximum_value='51' "
                    "WHERE requirement_id='REQ-SPI-0053'", "changed limit")

    def test_missing_prerequisite(self):
        self.reject("INSERT INTO requirement_dependencies VALUES "
                    "('REQ-PWR-0201','REQ-PWR-9999','missing')", "FOREIGN KEY")

    def test_cycle(self):
        self.reject("INSERT INTO requirement_dependencies VALUES "
                    "('REQ-PWR-0012','REQ-PWR-0201','cycle')", "cycle")
