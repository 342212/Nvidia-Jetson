"""Offline C02-G regression tests. Native probes have a separate executable suite."""
from collections import Counter
import json
from pathlib import Path
import unittest

from check_preview_containment import ARCH, Audit, CONTRACT, LIB, SCH, production_digest, PRODUCTION
from qualify_preview_mutations import create, mutate, refuse_both, scratch
from generate_restricted_preview import generate


class ContainmentTests(unittest.TestCase):
    def setUp(self):
        ctx=scratch()
        self.d=ctx.__enter__()
        self.addCleanup(ctx.__exit__,None,None,None)
        for name,value in generate().items():
            (self.d/name).write_text(value+"\n")

    def test_no_native_claim_from_source_check(self):
        report=Audit().run(self.d)
        self.assertFalse(report["violations"])
        self.assertFalse(report["contained"])
        self.assertEqual(report["unique_endpoints"],699)
        self.assertEqual(report["rules"]["ERC"],"NOT_RUN")

    def test_production_tree(self):
        self.assertEqual(production_digest(PRODUCTION),CONTRACT["production_sha256"])

    def test_manifest_and_frozen_rules(self):
        units=json.loads((ARCH/"inventory.json").read_text())["units"]
        pins=[p for group in units for p in group["pins"]]
        self.assertEqual(len({p["id"] for p in pins}),699)
        self.assertEqual(Counter(p["status"] for p in pins),
                         Counter(CANDIDATE=420,HOLD=169,REVIEW=88,BLOCK=22))
        self.assertEqual(len(json.loads((ARCH/"mutations.json").read_text())),48)

    def test_existing_output_rejected(self):
        self.assertEqual(refuse_both(self.d)["violations"][0]["rule"],"PATH")
        with self.assertRaises(ValueError):
            create(str(self.d)+"/../alias")

    def test_release_exclusion(self):
        mutate(self.d,25)
        self.assertEqual(Audit().run(self.d)["violations"][0]["rule"],"EXCLUSION")

    def test_unapproved_graphic(self):
        file=self.d/LIB
        file.write_text(file.read_text().replace("(rectangle", "(polyline",1))
        self.assertEqual(Audit().run(self.d)["violations"][0]["rule"],"SYMBOL")

    def test_injected_wire(self):
        mutate(self.d,1)
        self.assertEqual(Audit().run(self.d)["violations"][0]["pin"],"S001")

    def test_aliased_file(self):
        with scratch() as other:
            (self.d/SCH).rename(other/SCH)
            (self.d/SCH).symlink_to(other/SCH)
            self.assertEqual(Audit().run(self.d)["violations"][0]["rule"],"FILES")

    def test_independent_runs_do_not_reuse_decisions(self):
        auditor=Audit()
        self.assertFalse(auditor.run(self.d/"unknown")["contained"])
        self.assertEqual(auditor.run(self.d)["violations"],[])
        self.assertFalse(auditor.destination(self.d)["contained"])
        self.assertEqual(auditor.rules["INVENTORY"],"NOT_RUN")

    def test_protected_directory_classes(self):
        for folder in ("hardware/kicad", "hardware/kicad/libraries/symbols",
                       "hardware/kicad/libraries/footprints", "hardware/kicad/pcb",
                       "manufacturing", "release", "releases", "assembly"):
            with self.subTest(folder=folder):
                target=self.d/folder/"preview"
                target.parent.mkdir(parents=True,exist_ok=True)
                self.assertEqual(refuse_both(target)["violations"][0]["rule"],"PATH")
                self.assertFalse(target.exists())
