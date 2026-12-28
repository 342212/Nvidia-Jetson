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
                self.assertEqual((r,x,y-h,w), (row,61+108*col,(53,147,195,269,361)[row],42))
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


@unittest.skipUnless(os.getenv("C02B_NATIVE") and os.getenv("C02B_MANIFEST"), "Private inspection output required")
class ContainmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from check_orin_private_preview import preflight, inspect
        from validate_kicad_structure import read_tree
        cls.units = preflight(os.environ["C02B_MANIFEST"])
        cls.folder = os.environ["C02B_NATIVE"]
        inspect(cls.folder,cls.units)
        cls.library = read_tree(Path(cls.folder)/spec.LIBRARY,"kicad_symbol_lib","20251024")[3]

    def test_reject_private_library_mutations(self):
        from copy import deepcopy
        from check_orin_private_preview import check_definition
        from validate_kicad_structure import fields, one
        for case in ("promote","alias","quarantine","pair","overlap","legacy","hidden","missing","warning","footprint"):
            with self.subTest(case=case):
                lib = deepcopy(self.library)
                units = fields(lib,"symbol")
                pin = {one(p,"number")[1]:p for unit in units for p in fields(unit,"pin")}
                if case=="promote":
                    pin["E26"][1]="input"
                elif case=="alias":
                    one(pin["L53"],"name")[1]="OTHER"
                elif case=="quarantine":
                    next(t for u in units for t in fields(u,"text") if t[1]=="QUAR")[1]="OK"
                elif case=="pair":
                    one(pin["E26"],"number")[1],one(pin["E27"],"number")[1]="E27","E26"
                elif case=="overlap":
                    a,b = fields(units[1],"pin")[:2]
                    one(a,"at")[1:]=one(b,"at")[1:]
                elif case=="legacy":
                    pin["L41"][1]="passive"
                elif case=="hidden":
                    pin["J62"].append(["hide","yes"])
                elif case=="missing":
                    units[1].remove(fields(units[1],"pin")[-1])
                elif case=="warning":
                    fields(units[0],"text")[2][1]=""
                else:
                    lib.append(["property","Footprint","unexpected"])
                with self.assertRaises((ValueError,IndexError)):
                    check_definition(lib,self.units)

    def test_reject_sheet_changes(self):
        from unittest.mock import patch
        from check_orin_private_preview import inspect, read_tree
        for token in ("wire","no_connect","label","junction","bus","power","sheet","unknown"):
            def altered(path,kind,version):
                tree = read_tree(path,kind,version)
                if kind=="kicad_sch":
                    tree.insert(-1,[token])
                return tree
            with self.subTest(token=token),patch("check_orin_private_preview.read_tree",altered):
                with self.assertRaisesRegex(ValueError,"Forbidden schematic"):
                    inspect(self.folder,self.units)

    def test_diagnostic_projection(self):
        from collections import Counter
        from orin_native_evidence import expected_erc
        self.assertEqual(Counter(t for _,t in expected_erc(self.units)),
                         {"pin_not_connected":662,"power_pin_not_driven":295,"pin_not_driven":119})

    def test_default_worksheet_clearance(self):
        """Include the A1 drawing sheet that the inspection PDF intentionally omits."""
        import shutil
        import subprocess
        import fitz

        # KiCad can write a local .kicad_prl beside the source. Keep the input immutable.
        with tempfile.TemporaryDirectory() as tmp:
            source = shutil.copytree(self.folder, Path(tmp) / "worksheet copy")
            pages = []
            for name, flags in (("frame", []), ("art", ["-e"])):
                pdf = Path(tmp) / (name + ".pdf")
                subprocess.run(["kicad-cli", "sch", "export", "pdf", *flags,
                                "--exclude-pdf-property-popups", "-o", str(pdf),
                                str(source / spec.SHEET)], check=True,
                               capture_output=True)
                with fitz.open(pdf) as doc:
                    boxes = [d["rect"] for d in doc[0].get_drawings()]
                    words = [fitz.Rect(w[:4]) for w in doc[0].get_text("words")]
                    pages.append((boxes, words))
        (framed, _), (art, words) = pages
        mm = 72 / 25.4

        def worksheet_box(bounds):
            # Read the actual KiCad 10 default frame and title block from the plot.
            matches = [r for r in framed if all(abs(x/mm-y) < 0.05 for x,y in zip(r, bounds))]
            self.assertEqual(len(matches), 1)
            return matches[0]

        inner = worksheet_box((12, 12, 829, 582))
        title = worksheet_box((721, 550, 829, 582))
        self.assertGreater(len(words), 699 * 2)
        # Skip the full-page background. Include strokes and a 1 mm safety margin.
        for box in words + [r for r in art if r.width < 840 * mm]:
            padded = box + (-mm, -mm, mm, mm)
            self.assertTrue(inner.contains(padded), f"Drawing frame collision at {box}")
            self.assertFalse(title.intersects(padded), f"Title block collision at {box}")
