"""Exercise rendered geometry, print scaling and optional PDF diagnostics."""
from importlib.util import find_spec
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[1] / "skills" / "paper-writing-figures"
sys.path.insert(0, str(SKILL / "scripts"))
import pdf_check
import proof


def svg(content):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="180pt" height="90pt" '
            'viewBox="0 0 180 90"><g font-family="Arial" font-size="8">' +
            content + '</g></svg>').encode()


class ProofSafety(unittest.TestCase):
    def test_invalid_final_width(self):
        with TemporaryDirectory() as tmp:
            for width in (True, "bad", 0, -1, float("nan"), float("inf"), 1501):
                with self.subTest(width=width), self.assertRaisesRegex(ValueError, "final width"):
                    proof.export(b"", Path(tmp)/"a.svg", final_width_pt=width)
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_missing_pdf_dependency(self):
        with patch.dict(sys.modules, {"pymupdf": None}):
            result = pdf_check.inspect_pdf("unused", 180, 90, b"")
        self.assertEqual(result["status"], "skipped")

    @unittest.skipUnless(find_spec("pymupdf"), "PDF inspection needs PyMuPDF")
    def test_pdf_is_checked_independently_of_svg(self):
        import pymupdf
        with TemporaryDirectory() as tmp:
            file = Path(tmp)/"bad.pdf"
            with pymupdf.open() as pdf:
                page = pdf.new_page(width=150, height=90)
                page.insert_text((30, 24), "Wrong", fontsize=6)
                page.draw_line((31, 12), (31, 40), width=4)
                pdf.new_page()
                pdf.save(file)
            result = pdf_check.inspect_pdf(file, 180, 90, svg('<text>Original</text>'))
            self.assertEqual(result["pages"], 2)
            self.assertTrue({"pdf-page-count", "pdf-small-type", "pdf-page-size", "pdf-missing-glyphs",
                             "pdf-text-stroke"} <= {item["type"] for item in result["warnings"]})

    def render(self, source, width=None):
        if not shutil.which("node"):
            self.skipTest("optional proof requires Node")
        with TemporaryDirectory() as tmp:
            target = Path(tmp)/"test.svg"
            try:
                proof.export(source, target, final_width_pt=width)
            except RuntimeError as exc:
                if any(s in str(exc) for s in ("Proofs need Node Playwright", "Executable doesn't exist")):
                    self.skipTest(str(exc))
                raise
            self.assertEqual(target.read_bytes(), source)
            return json.loads(target.with_suffix(".qa.json").read_bytes())

    def test_collisions_and_contained_label(self):
        source = svg("""
          <path id="bar" d="M 32 21 L 32 5" fill="none" stroke="#829ABA" stroke-width="12"/>
          <text x="33" y="14">Parsing failure</text>
          <line id="axis" x1="43" x2="43" y1="21" y2="38" stroke="#827879"/>
          <text x="32" y="32">Estimate</text>
          <text x="33" y="53">Prediction</text>
          <polygon id="tip" points="30,45 46,49 30,55" fill="#424E59"/>
          <line id="spill" x1="-8" y1="81" x2="60" y2="81" stroke="black"/>
          <rect x="110" y="42" width="60" height="17" fill="#334455"/>
          <text x="117" y="53" fill="white">Contained</text>""")
        report = self.render(source)
        marks = {i["mark"] for i in report["warnings"] if i["type"] == "text-mark-overlap"}
        self.assertEqual(marks, {"bar", "axis", "tip"})
        self.assertTrue(any(i["type"] == "mark-bounds" and i["mark"] == "spill" for i in report["warnings"]))
        self.assertFalse(any(i.get("title") == "Contained" for i in report["warnings"]))
        if report["pdf"]["status"] == "checked":
            self.assertTrue(any(i["type"] == "pdf-text-stroke" and "Parsing" in i["title"]
                                for i in report["pdf"]["warnings"]))

    def test_size_reflects_manuscript_width(self):
        report = self.render(svg('<text x="30" y="35">Scale</text>'), 135)
        self.assertEqual(report["source_width_pt"], 180)
        self.assertEqual(report["width_pt"], 135)
        self.assertAlmostEqual(report["min_pt"], 6, places=1)
        self.assertTrue(any(w["type"] == "small-type" for w in report["warnings"]))
        if report["pdf"]["status"] == "checked":
            self.assertAlmostEqual(report["pdf"]["width_pt"], 135, delta=.8)
            self.assertAlmostEqual(report["pdf"]["min_pt"], 6, delta=.05)
            self.assertEqual(report["pdf"]["images"], 0)


if __name__ == "__main__":
    unittest.main()
