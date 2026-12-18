"""Check role-based type changes without depending on any installed font."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree as ET

SKILL = Path(__file__).resolve().parents[1] / "skills" / "paper-writing-figures"
sys.path.insert(0, str(SKILL / "scripts"))
import draw


def load(name):
    return json.loads((SKILL / "assets" / (name + ".json")).read_text("utf8"))


def values(root, key):
    return [float(n.get(key)) for n in root.iter() if key in n.attrib]


class Typography(unittest.TestCase):
    def test_edition_changes_only_annotation_fonts(self):
        for name in ("I", "I-compact", "H", "F", "case", "case-trace"):
            spec = load(name)
            for mode in ["paper", "audit", "focus"] if name.startswith("I") else ["paper", "audit"]:
                with self.subTest(name=name, view=mode):
                    ref = ET.fromstring(draw.render(spec, view=mode))
                    alt = ET.fromstring(draw.render(spec, view=mode, typography="mixed"))
                    self.assertTrue(alt.findall(".//{*}text[@data-role='annotation']"))
                    for original, node in zip(ref.iter(), alt.iter()):
                        if node.get("data-role") == "annotation":
                            self.assertIn("Comic Sans MS", node.get("font-family"))
                            self.assertTrue(any(c.isalpha() for c in node.text))
                            node.attrib.pop("data-role")
                            node.set("font-family", original.get("font-family"))
                    self.assertEqual(ET.tostring(alt), ET.tostring(ref))

    def test_focus_examples_and_label_roles(self):
        for name, example, fixed, notes in [
            ("I", "clip", {"Image", "cos", "0.840", "0.5"}, {"A photo of a sailboat.", "sailboat"}),
            ("I-compact", "attention", {"Scaled scores", "0.62", "−1.5", "softmax"}, {"Birds", "fly"}),
        ]:
            data = load(name)
            svg = draw.render(dict(data, typography="mixed", view="focus"))
            self.assertEqual(svg, (SKILL / "assets" / "mixed" / (example + ".svg")).read_bytes())
            root = ET.fromstring(svg)
            labels = {n.text: n.get("font-family") for n in root.findall(".//{*}text")}
            for text in fixed:
                self.assertTrue(labels[text].startswith("Arial"))
            for text in notes:
                self.assertTrue(labels[text].startswith("Comic Sans MS"))
            self.assertIn(data["source"], root.find("{*}desc").text)
            self.assertEqual(
                draw.render(data), draw.render(dict(data, typography="mixed"), typography="standard")
            )

    def test_focus_uses_existing_operators(self):
        for i in range(3):
            d = dict(load("I-compact"), focus=i)
            full = ET.fromstring(draw.render(d))
            selected = ET.fromstring(draw.render(d, view="focus", typography="mixed", palette="navy"))
            self.assertEqual(values(full, "data-weight")[i * 3 : i * 3 + 3], values(selected, "data-weight"))
            self.assertEqual(values(full, "data-score"), values(selected, "data-logit"))
        d = load("I")
        d["texts"].reverse()
        d["texts"][0] = [-v for v in d["image"]]
        paper, focus = [ET.fromstring(draw.render(d, view=m)) for m in ("paper", "focus")]
        for key in ("data-cosine", "data-component"):
            self.assertEqual(values(paper, key), values(focus, key))
        self.assertAlmostEqual(values(focus, "data-cosine")[0], -1)

    def test_validation_and_cli_override(self):
        with self.assertRaises(ValueError):
            draw.render(load("I"), typography="unrecognized")
        with self.assertRaises(ValueError):
            draw.render(load("H"), view="focus")
        with self.assertRaises(ValueError):
            draw.render(dict(load("I-compact"), focus=True), view="focus")
        with self.assertRaises(ValueError):
            draw.render(dict(load("I"), image=[0] * 8), view="focus")
        with TemporaryDirectory() as temp:
            src = Path(temp) / "input.json"
            target = Path(temp) / "result.svg"
            data = dict(load("I"), typography="standard")
            src.write_text(json.dumps(data), encoding="utf-8")
            subprocess.run(
                [
                    sys.executable,
                    str(SKILL / "scripts" / "draw.py"),
                    str(src),
                    str(target),
                    "--typography",
                    "mixed",
                    "--view",
                    "focus",
                ],
                check=True,
            )
            self.assertEqual(target.read_bytes(), draw.render(data, typography="mixed", view="focus"))


if __name__ == "__main__":
    unittest.main()
