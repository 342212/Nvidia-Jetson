"""Private profile regressions. Do not write any controlled fixture to the repository."""
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

from verify_orin_preview_manifest import ROOT, build, encode, load, private, validate
import orin_preview_profile as spec
sys.path.insert(0, str(ROOT/"scripts/generation"))
from generate_orin_private_preview import inputs, layout, badge, write_files


class BoundaryTests(unittest.TestCase):
    def test_reject_outputs(self):
        for path in (ROOT, ROOT/"hardware/kicad", ROOT/"manufacturing", "/workspace/c02g-preview-X",
                     "/workspace/c02b-native-X/../Y", "/tmp/c02b-native-X"):
            with self.assertRaises(ValueError):
                private(path,"native")

    def test_exclusive_output(self):
        with tempfile.TemporaryDirectory(dir="/workspace", prefix="c02b-native-") as folder:
            with self.assertRaises((FileExistsError, ValueError)):
                write_files(folder, dict.fromkeys(spec.NATIVE, "test"))
            self.assertFalse(list(Path(folder).iterdir()))

    def test_alias(self):
        with tempfile.TemporaryDirectory() as folder:
            link = Path(folder)/"c02b-native-Test"
            link.symlink_to(ROOT)
            with self.assertRaises(ValueError):
                private(link,"native")

    def test_holds(self):
        for reason in spec.HOLDS:
            marker, style = badge(dict(hold=reason,disposition="REVIEW_REQUIRED",quarantine=False,type="input"))
            self.assertTrue(marker and style)


@unittest.skipUnless(os.getenv("C02B_MANIFEST"), "Private controlled manifest required")
class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.manifest = os.environ["C02B_MANIFEST"]
        self.units = inputs(self.manifest)
        self.pins = [p for u in self.units for p in u["pins"]]

    def test_original_sources(self):
        self.assertEqual(encode(build(Path(os.environ["C02B_SOURCES"]))),
                         (Path(self.manifest)/"manifest.json").read_bytes())

    def test_independent_sheet_fit(self):
        g = layout(self.units)
        self.assertEqual(sorted(g), list(range(1,31)))
        for row, (_, ids) in enumerate(spec.ROWS):
            for col, i in enumerate(ids):
                r,x,y,w,h = g[i]
                self.assertEqual((r,x,y-h,w), (row,61+108*col,(53,149,199,275,369)[row],42))
                self.assertLess((x+w+4)*1.27,841)
                self.assertLess((y+h)*1.27,577)
                self.assertLessEqual(2*(w+4),108)
                for pin in self.units[i-1]["pins"]:
                    self.assertGreaterEqual(2*h-12-pin["slot"],12)
                    self.assertLess(len(pin["name"])*1.2+1,w-18)

    def test_markers(self):
        self.assertEqual(sum(bool(badge(p)[1]) for p in self.pins),279)
        self.assertEqual(sum(badge(p)[1]=="block" for p in self.pins),6)
        self.assertEqual(sum(badge(p)[1]=="quarantine" for p in self.pins),55)

    def test_precise_ground_banks(self):
        for u in self.units[1:6]:
            self.assertEqual(len(u["pins"]),49)
            self.assertEqual({p["name"] for p in u["pins"]},{"GND"})

    def test_prohibit_legacy_change(self):
        next(p for p in self.pins if p["hold"]=="LEGACY_OPEN")["name"]="BAD"
        with self.assertRaises(ValueError):
            validate(self.pins)

    def test_held_input(self):
        item = next(p for p in self.pins if p["id"]=="L55")
        self.assertEqual((item["type"],badge(item)),("input",("BLOCK","block")))
