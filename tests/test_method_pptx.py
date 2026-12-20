"""Check native PowerPoint structure without starting Office or the slide builder."""
from collections import Counter
from io import BytesIO
import json
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET
from zipfile import ZipFile


SKILL = Path(__file__).resolve().parents[1] / "skills/paper-writing-figures"
sys.path.insert(0, str(SKILL / "scripts"))
from method_pptx import prepare, validate

STEM = SKILL / "assets/method/clip-training"
PPTX = STEM.with_suffix(".pptx")
SLIDE = "ppt/slides/slide1.xml"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"


def copy_with_slide(root):
    """Keep corruption tests in memory, including on a read-only checkout."""
    result = BytesIO()
    with ZipFile(PPTX) as original, ZipFile(result, "w") as new:
        for name in original.namelist():
            new.writestr(name, ET.tostring(root) if name == SLIDE else original.read(name))
    result.seek(0)
    return result


class MethodPptx(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.svg = STEM.with_suffix(".svg").read_text(encoding="utf8")
        graph = json.loads(STEM.with_suffix(".json").read_text(encoding="utf8"))["graph"]
        cls.data = prepare(cls.svg, graph)

    def test_drawing_plan(self):
        data = self.data
        self.assertEqual((data["width"], data["height"]), (972, 239))
        self.assertEqual(Counter(e["kind"] for e in data["edges"]), dict(straight=8, elbow2=2, elbow3=4))
        self.assertEqual(sum(e["dashed"] for e in data["edges"]), 4)
        parts = {p["name"]: p for p in data["parts"]}
        ports = [e[k] for e in data["edges"] for k in ("from", "to")]
        self.assertEqual(len(set(ports)), 28)
        for ref in ports:
            self.assertEqual((parts[ref]["fill"], parts[ref]["stroke"]), ("none", "none"))
        self.assertEqual(
            [p["align"] for p in parts.values() if p.get("text") == "L₂"], ["center", "center"]
        )

    def test_malformed_routes_and_unusable_geometry(self):
        mini = """<svg viewBox="0 0 240 120">
        <g id="src"><rect x="10" y="15" width="60" height="40"/></g>
        <g id="dst"><text x="160" y="78" font-size="16">Text</text></g>
        <g id="wire"><polyline points="70,35 110,35 110,73 160,73" stroke="#323232"
        data-source="src" data-target="dst" data-arrow="end"/></g></svg>"""
        edge = prepare(mini)["edges"][0]
        self.assertEqual((edge["fromSide"], edge["toSide"]), ("right", "left"))
        for old, new in [
            ('data-target="dst"', ""),
            ('data-source="src"', 'data-source="unknown"'),
            ('data-arrow="end"', ""),
            ("110,35", "110,38"),
            ("110,35", "70,35"),
            ("110,73 160,73", "120,35 120,73"),
            ("160,73", "90,73"),
            ("160,73", "155,73 155,77"),
            ("70,35", "-1,35"),
            ('x="10"', 'x="nan"'),
            ('x="160"', 'x="240"'),
            ('font-size="16"', 'font-size="0"'),
            ("240 120", "240 62"),
            ("<rect ", '<rect transform="translate(1,2)" '),
        ]:
            with self.subTest(new=new), self.assertRaises(ValueError):
                prepare(mini.replace(old, new))

    def test_native_fixture_matches_svg(self):
        result = validate(self.data, PPTX)
        self.assertEqual((result["groups"], result["arrows"], result["labels"]), (17, 14, 28))
        with ZipFile(PPTX) as z:
            self.assertFalse(any(name.startswith("ppt/media/") for name in z.namelist()))
            slide = ET.fromstring(z.read(SLIDE))
        self.assertIsNone(slide.find(".//" + P + "pic"))
        self.assertIsNone(slide.find(".//" + A + "blip"))
        svg = ET.fromstring(self.svg)
        self.assertEqual(
            Counter(n.text for n in svg.findall(".//{*}text")), Counter(n.text for n in slide.iter(A + "t"))
        )
        # Resolve actual PowerPoint IDs, independently of the generated port names.
        children = {}
        tree = slide.find(".//" + P + "spTree")
        for group in tree.findall(P + "grpSp"):
            owner = group.find(P + "nvGrpSpPr/" + P + "cNvPr").get("name")
            for shape in group.findall(P + "sp"):
                key = shape.find(P + "nvSpPr/" + P + "cNvPr").get("id")
                children[key] = owner, shape
        expected = {(n.get("data-source"), n.get("data-target")): n for n in svg.findall(".//{*}polyline")}
        links = tree.findall(P + "cxnSp")
        self.assertEqual(len(links), len(expected))
        matrix = set()
        for link in links:
            refs = [link.find(".//" + A + k) for k in ("stCxn", "endCxn")]
            owners = tuple(children[n.get("id")][0] for n in refs)
            source = expected.pop(owners)
            xy = source.get("points").split()
            for ref, point in zip(refs, (xy[0], xy[-1])):
                owner, shape = children[ref.get("id")]
                transform = shape.find(P + "spPr/" + A + "xfrm")
                off, extent = transform.find(A + "off"), transform.find(A + "ext")
                # Native rectangle connection sites run top, left, bottom, right.
                uv = ((0.5, 0), (0, 0.5), (0.5, 1), (1, 0.5))[int(ref.get("idx"))]
                pos = tuple(
                    (int(off.get(k)) + t * int(extent.get("c" + k))) / 12700 for k, t in zip("xy", uv)
                )
                self.assertEqual(pos, tuple(map(float, point.split(","))))
                if owner == "logits":
                    matrix.add(pos)
        self.assertFalse(expected)
        self.assertEqual(matrix, {(647, 94), (647, 146), (737, 94), (737, 146)})

    def test_validation_rejects_damaged_export(self):
        with ZipFile(PPTX) as z:
            original = z.read(SLIDE)
        for change in ("disconnect", "wrong-site", "no-arrow", "picture", "text"):
            with self.subTest(change=change):
                slide = ET.fromstring(original)
                edge = slide.find(".//" + P + "cxnSp")
                if change == "disconnect":
                    parent = edge.find(".//" + P + "cNvCxnSpPr")
                    parent.remove(parent.find(A + "endCxn"))
                elif change == "wrong-site":
                    edge.find(".//" + A + "stCxn").set("idx", "99")
                elif change == "no-arrow":
                    edge.find(".//" + A + "tailEnd").set("type", "none")
                elif change == "picture":
                    ET.SubElement(slide.find(".//" + P + "spTree"), P + "pic")
                else:
                    slide.find(".//" + A + "t").text = "Changed"
                with self.assertRaises(ValueError):
                    validate(self.data, copy_with_slide(slide))
