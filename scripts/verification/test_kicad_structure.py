"""Exercise the A07-P validator on disposable copies only."""

import shutil
import tempfile
import unittest
from pathlib import Path

from validate_kicad_structure import CAD, ROOT, validate


class StructureTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cad = shutil.copytree(CAD, Path(tmp.name) / "relocated project")
        self.group = self.cad / "sheets/G01_Module.kicad_sch"
        self.child = self.cad / "sheets/01_Module_Connector.kicad_sch"

    def reject_edit(self, path, before, after, message):
        source = path.read_text(encoding="utf-8")
        self.assertIn(before, source)
        path.write_text(source.replace(before, after, 1), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, message):
            validate(self.cad)

    def test_relocation(self):
        self.assertEqual(validate(self.cad)["pages"], 50)

    def test_missing(self):
        self.child.unlink()
        with self.assertRaisesRegex(ValueError, "Missing child"):
            validate(self.cad)

    def test_orphan(self):
        shutil.copyfile(self.child, self.cad / "orphan.kicad_sch")
        with self.assertRaisesRegex(ValueError, "Orphaned"):
            validate(self.cad)

    def test_cycle(self):
        self.reject_edit(self.group, self.child.name, self.group.name, "cycle")

    def test_uuid(self):
        other = self.child.with_name("02_Module_Power.kicad_sch")
        old, new = [f.read_text().split('(uuid "')[1].split('"')[0] for f in (self.child, other)]
        self.reject_edit(self.child, old, new, "duplicate or nil UUID")

    def test_duplicate_name(self):
        self.reject_edit(self.group, '"Module connector"', '"Module power"', "Duplicate")

    def test_absolute_path(self):
        self.reject_edit(self.group, self.child.name, "C:/local/sheet.kicad_sch", "Nonportable")

    def test_bad_library(self):
        self.reject_edit(self.cad / "fp-lib-table", ".pretty", ".missing", "URI")

    def test_unexpected_symbol(self):
        self.reject_edit(self.child, "(lib_symbols)", "(lib_symbols) (symbol)", "Unexpected")

    def test_unexpected_pcb_net(self):
        self.reject_edit(self.cad / "ORION-X64.kicad_pcb", "(layers", '(net "x") (layers', "Unexpected")

    def test_unclosed_schematic(self):
        self.reject_edit(self.child, "(lib_symbols)", "(lib_symbols", "invalid tree")

    def test_title(self):
        self.reject_edit(self.child, "PRELIMINARY", "", "title block")
