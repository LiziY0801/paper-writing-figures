"""Regression checks for the paper figure, not just a screenshot comparison."""
import json
import math
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET

F = Path(__file__).resolve().parents[1] / "skills/paper-writing-figures"
sys.path.insert(0, str(F / "scripts"))
from clip_training import batch
from draw import render
from method_drawio import export_drawio
from method_graph import verify

STEM = F / "assets/method/clip-training"


class Diagram(unittest.TestCase):
    def setUp(self):
        self.spec = json.loads(STEM.with_suffix(".json").read_text(encoding="utf8"))
        self.graph = self.spec["graph"]
        self.svg = render(self.spec).decode("utf8")
        self.root = ET.fromstring(self.svg)

    def test_editable_example(self):
        self.assertEqual(self.svg, STEM.with_suffix(".svg").read_text(encoding="utf8"))
        native = export_drawio(self.svg)
        self.assertEqual(native, STEM.with_suffix(".drawio").read_text(encoding="utf8"))
        expected = verify(self.graph, self.root)
        self.assertEqual(expected, dict(nodes=14, forward=10, training=4))
        self.assertNotIn("image=", native)
        cells = ET.fromstring(native).findall(".//mxCell")
        self.assertEqual(sorted(n.text for n in self.root.findall(".//{*}text")),
                         sorted(n.get("value") for n in cells if n.get("value")))
        self.assertEqual({(c.get("source"), c.get("target")) for c in cells if c.get("source")},
                         {("g-"+n.get("data-source"),"g-"+n.get("data-target"))
                          for n in self.root.findall(".//{*}polyline")})

    def test_pairs_not_predictions(self):
        images, texts, scores = batch(self.spec)
        for v in images+texts:
            self.assertAlmostEqual(math.hypot(*v), 1)
        self.assertGreater(scores[1][2], scores[1][1])
        # No trained encoder. Check a single logit independently from the fixture.
        self.assertAlmostEqual(scores[0][0], math.e * 43 / math.sqrt(51*39))
        boxes = self.root.find("{*}g[@id='logits']").findall("{*}rect[@fill='none']")
        self.assertEqual(len(boxes), 6)
        self.assertTrue(all(int(b.get("x"))-int(b.get("y")) == 573 for b in boxes))

    def test_rerender_and_reject_invalid_inputs(self):
        self.spec["pairs"].reverse()
        self.assertNotEqual(self.svg, render(self.spec).decode("utf8"))
        for broken in [[0]*6, [True]*6, [1]*5, [float("nan")]*6, [-1]*6]:
            self.spec["pairs"][0]["image"] = broken
            with self.assertRaises(ValueError):
                render(self.spec)

    def test_missing_branch(self):
        self.root.remove(self.root.find("{*}g[@id='edge-logits-row-loss']"))
        with self.assertRaisesRegex(ValueError, "Missing connectors"):
            verify(self.graph, self.root)

    def test_forward_leak(self):
        self.graph["forward"].extend(self.graph["training"])
        self.graph["training"] = []
        with self.assertRaisesRegex(ValueError, "training-only outputs"):
            render(self.spec)

    def test_supervision_input_and_visible_line_type(self):
        self.graph["training_inputs"] = ["labels"]
        self.graph["training"].append(["labels", "row-loss"])
        ET.SubElement(self.root, "g", id="labels")
        edge = ET.SubElement(self.root, "polyline", {
            "data-source": "labels", "data-target": "row-loss", "data-arrow": "end",
            "data-phase": "training", "stroke-dasharray": "5 3"})
        self.assertEqual(verify(self.graph, self.root)["training"], 5)
        edge.set("stroke-dasharray", "none")
        with self.assertRaisesRegex(ValueError, "line style"):
            verify(self.graph, self.root)

    def test_reversed_duplicate_and_cycle(self):
        edge = self.root.find(".//{*}polyline")
        edge.set("data-phase", "training")
        with self.assertRaisesRegex(ValueError, "phase"):
            verify(self.graph, self.root)
        edge.set("data-phase", "forward")
        self.root.append(edge)
        with self.assertRaisesRegex(ValueError, "Duplicate connector"):
            verify(self.graph, self.root)
        self.graph["training"].append(["loss", "image"])
        with self.assertRaisesRegex(ValueError, "cycle"):
            render(self.spec)
