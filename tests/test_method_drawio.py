"""Exercise the diagrams.net writer independently of the method layout."""
from importlib.util import module_from_spec, spec_from_file_location
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET


SCRIPT = Path(__file__).resolve().parents[1] / "skills/paper-writing-figures/scripts/method_drawio.py"
SPEC = spec_from_file_location("method_drawio", SCRIPT)
writer = module_from_spec(SPEC)
SPEC.loader.exec_module(writer)

SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 110" width="130pt" height="55pt">
<title id="title">Mini example</title><desc>Independent fixture</desc>
<g id="heading">
 <rect x="0" y="0" width="260" height="110" fill="#ffffff"/>
 <text x="235" y="17" font-size="12" text-anchor="end">output</text>
</g>
<g id="edge-one">
 <polyline points="90,45 140,45 140,75 190,75" stroke="#123456" fill="none"
    stroke-dasharray="5 4" data-source="left" data-target="right" data-arrow="end"/>
 <polygon points="190,75 182,71 182,79" fill="#123456" data-arrow="tip"/>
</g>
<g id="left">
 <rect x="10" y="25" width="80" height="40" rx="5" fill="#efefef" stroke="#111111"/>
 <text x="50" y="50.44" font-size="16" text-anchor="middle" font-family="Times New Roman, Times, serif"
       font-weight="bold">A &amp; B</text>
 <line x1="14" x2="80" y1="60" y2="60" stroke="#678901" stroke-dasharray="none"/>
</g>
<g id="right">
 <circle cx="210" cy="75" r="20" fill="#aabbcc" stroke="none"/>
 <text x="200" y="76" font-size="14" text-anchor="start">字</text>
</g></svg>"""


class DrawioWriter(unittest.TestCase):
    def setUp(self):
        self.xml = writer.export_drawio(SVG)
        self.model = ET.fromstring(self.xml).find("diagram/mxGraphModel")
        self.cells = self.model.findall("root/mxCell")
        self.by_id = {c.get("id"): c for c in self.cells}

    def test_native_cells_and_anchors(self):
        self.assertEqual(self.xml, writer.export_drawio(SVG))
        self.assertNotIn("<svg", self.xml)
        self.assertNotIn("image=", self.xml)
        self.assertEqual(len(self.cells), len(self.by_id))
        self.assertEqual(self.model.get("pageWidth"), "260")
        self.assertEqual(self.model.get("background"), "#FFFFFF")
        self.assertEqual({c.get("id") for c in self.cells if c.get("style") == "group;"},
                         {"g-left", "g-right", "g-heading"})
        left = self.by_id["g-left"].find("mxGeometry")
        self.assertEqual([left.get(k) for k in ("x", "y", "width", "height")], ["10", "25", "80", "40"])
        labels = {c.get("value"): c for c in self.cells if c.get("value")}
        self.assertEqual(set(labels), {"字", "A & B", "output"})
        self.assertIn("align=left;", labels["字"].get("style"))
        self.assertIn("align=right;", labels["output"].get("style"))
        text = labels["A & B"]
        self.assertEqual(text.get("parent"), "g-left")
        for part in ("fontFamily=Times New Roman;", "fontStyle=1;", "align=center;", "html=0;"):
            self.assertIn(part, text.get("style"))
        geo = text.find("mxGeometry")
        self.assertAlmostEqual(float(geo.get("x")) + float(geo.get("width")) / 2, 40)
        self.assertAlmostEqual(float(geo.get("y")) + float(geo.get("height")) / 2, 20)
        self.assertIn("ellipse;", self.xml)
        self.assertIn("arcSize=10;", self.xml)

    def test_waypoints_bound_terminals_and_local_line(self):
        link, line = [c for c in self.cells if c.get("edge") == "1"]
        self.assertEqual([link.get(k) for k in ("parent", "source", "target")], ["1", "g-left", "g-right"])
        for token in ("exitX=1;", "exitY=0.5;", "entryX=0;", "entryY=0.5;", "entryPerimeter=0;",
                      "endArrow=block;", "dashPattern=5 4;"):
            self.assertIn(token, link.get("style"))
        pts = link.findall("mxGeometry/Array[@as='points']/mxPoint")
        self.assertEqual([(p.get("x"), p.get("y")) for p in pts], [("140", "45"), ("140", "75")])
        self.assertEqual(link.find("mxGeometry/mxPoint[@as='targetPoint']").get("x"), "190")
        self.assertEqual(line.get("parent"), "g-left")
        self.assertEqual(line.find("mxGeometry/mxPoint[@as='sourcePoint']").get("x"), "4")
        self.assertIn("endArrow=none;", line.get("style"))
        self.assertNotIn("dashed=1;", line.get("style"))

    def test_unsupported_or_ambiguous_inputs_fail(self):
        for old, new in [
            ("<svg ", "<!DOCTYPE svg><svg "), ("<circle ", '<circle transform="rotate(10)" '),
            ("<circle ", "<image "), ('id="right"', 'id="left"'), ("<circle ", "<path "),
            ('data-target="right"', 'data-target="missing"'), ('data-arrow="tip"', ""),
            ("#aabbcc", "#aabbcc;opacity=0"), ("Times New Roman", "Times;html=1"),
            ("90,45", "90"), ('r="20"', 'r="nan"'), ("0 0 260", "4 0 260"),
        ]:
            with self.subTest(new=new), self.assertRaises(ValueError):
                writer.export_drawio(SVG.replace(old, new))

    def test_cli_protects_sources_and_existing_outputs(self):
        with TemporaryDirectory() as folder:
            src, dst = Path(folder) / "输入.svg", Path(folder) / "output.drawio"

            def run(expected, *args):
                result = subprocess.run([sys.executable, str(SCRIPT), src, *args], capture_output=True)
                self.assertEqual(result.returncode, expected, result.stderr)

            src.write_text(SVG, encoding="utf-8-sig")
            run(0, dst)
            self.assertEqual(dst.read_text(encoding="utf-8"), self.xml)
            dst.write_text("previous", encoding="utf-8")
            run(2, dst)
            self.assertEqual(dst.read_text(encoding="utf-8"), "previous")
            run(0, dst, "--force")
            run(2, src, "--force")
            src.write_text("invalid", encoding="utf-8")
            run(2, dst, "--force")
            self.assertEqual(dst.read_text(encoding="utf-8"), self.xml)
            src.write_text(SVG, encoding="utf-8")
            linked = Path(folder) / "alias.drawio"
            os.link(src, linked)
            run(2, linked, "--force")
            self.assertEqual(src.read_text(encoding="utf-8"), SVG)


if __name__ == "__main__":
    unittest.main()
