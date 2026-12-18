"""Evidence must survive the visual simplifications in the manuscript examples."""
from pathlib import Path
import json
import sys
import unittest
from xml.etree import ElementTree as ET

SKILL = Path(__file__).resolve().parents[1] / "skills" / "paper-writing-figures"
sys.path.insert(0, str(SKILL / "scripts"))
import draw


def spec(name):
    return json.loads((SKILL / "assets" / f"{name}.json").read_text(encoding="utf-8"))


def group(svg, name):
    return svg.find(f".//{{*}}g[@id='{name}']")


class PaperEvidence(unittest.TestCase):
    def test_single_subgroup_bracket_and_aggregate_counts(self):
        for correct in (1, 6, 20):
            d = dict(spec("F"), cases=correct)
            svg = ET.fromstring(draw.render(d))
            bars = group(svg, "reviewed-errors").findall("{*}rect")
            spans = [float(r.get("width")) for r in bars]
            self.assertAlmostEqual(spans[0]/sum(spans), d["subset"]/d["population"], places=4)
            pop = group(svg, "population")
            links = pop.findall("{*}path")
            self.assertEqual(len(links), 1)
            self.assertEqual(links[0].get("fill"), "none")
            dots = pop.findall("{*}circle")
            key = group(svg, "outcomes").find("{*}circle").get("fill")
            self.assertEqual(len(dots), d["subset"])
            self.assertEqual(sum(dot.get("fill") == key for dot in dots), correct)

    def test_tip_branch_reconstructed_from_amounts_and_ordered_by_model(self):
        d = spec("case-trace")
        d.update(tip=12, models=d["models"][::-1], groceries=80, service_pct=25)
        svg = ET.fromstring(draw.render(d))
        self.assertIn("$103", list(group(svg, "receipt").itertext()))
        for j, model in enumerate(d["models"], 1):
            branch = group(svg, f"calculation-{j}")
            text = [node.text for node in branch.findall("{*}text")]
            self.assertIn(model, text)
            missing = bool(branch.findall("{*}line[@stroke-dasharray='5 4']"))
            self.assertEqual(missing, not d["tip_included"][model])
            self.assertEqual("+ $12 tip" in text, not missing)
            self.assertIn("$103" if missing else "$115", text)

    def test_retrieval_underlines_are_explicit_term_matches(self):
        d = spec("case")
        d["passages"].reverse()
        svg = ET.fromstring(draw.render(d))
        for name in ("task", "bm25-passage"):
            terms = group(svg, name).findall(".//{*}tspan[@text-decoration='underline']")
            self.assertEqual([term.text for term in terms], d["places"])
        result = group(svg, "dpr-passage")
        self.assertEqual(result.find(".//{*}tspan").text, d["answer"])
        self.assertNotIn("Answer absent", list(result.itertext()))

    def test_clip_prediction_is_independent_of_ground_truth(self):
        d = spec("I")
        d["texts"][:2] = reversed(d["texts"][:2])
        for view in ("paper", "audit"):
            svg = ET.fromstring(draw.render(d, view=view))
            prediction = group(svg, "prediction")
            self.assertEqual([node.text for node in prediction], ["Top match", "bicycle"])
            self.assertIsNone(prediction.find("{*}path"))

    def test_custom_prompt_does_not_replace_the_class(self):
        d = spec("I")
        d["prompts"] = ["A bike.", "A sailing boat.", "A train."]
        for mode in ("paper", "audit"):
            svg = ET.fromstring(draw.render(d, view=mode))
            self.assertEqual(group(svg, "prompt-2").find("{*}text").text, d["prompts"][1])
            self.assertIn("sailboat", group(svg, "prediction").itertext())
        d["classes"][0] = "A photo of a bicycle."
        with self.assertRaisesRegex(ValueError, "prompts"):
            draw.render(d)

    def test_clip_signs_survive_grayscale(self):
        d = spec("I")
        d["image"][1] = 0
        svg = ET.fromstring(draw.render(d))
        for name, values in zip(["image-features", "prompt-1", "prompt-2", "prompt-3"],
                                [d["image"], *d["texts"]]):
            row = group(svg, name)
            baseline = next(float(m.get("y1")) for m in row.findall("{*}line")
                            if float(m.get("x2")) - float(m.get("x1")) > 200)
            marks = row.findall("*[@data-component]")
            self.assertEqual([float(m.get("data-component")) for m in marks], values)
            for value, mark in zip(values, marks):
                if value == 0:
                    self.assertEqual(float(mark.get("cy")), baseline)
                elif value > 0:
                    self.assertLess(float(mark.get("y")), baseline)
                    self.assertAlmostEqual(float(mark.get("y"))+float(mark.get("height")), baseline)
                else:
                    self.assertEqual(float(mark.get("y")), baseline)
                    self.assertGreater(float(mark.get("height")), 0)

    def test_unmasked_attention_rounding_does_not_create_a_mask(self):
        d = spec("I-compact")
        d["Q"] = [[9, 9]]*3
        d["K"] = [[9, 9], [-9, -9], [0, 0]]
        for view, high, low in [("paper", ">0.99", "<0.01"), ("audit", ">0.999", "<0.001")]:
            svg = ET.fromstring(draw.render(d, view=view))
            labels = group(svg, "row-3").findall("{*}text")
            self.assertEqual([node.text for node in labels], [high, low, low])

    def test_examples_remain_readable_at_reduced_column_width(self):
        for name, width in (("case", 218.27), ("case-trace", 218.27), ("F", 453.54),
                            ("H", 453.54), ("I", 453.54), ("I-compact", 453.54)):
            with self.subTest(name=name):
                svg = ET.fromstring(draw.render(spec(name)))
                smallest = min(float(t.get("font-size")) for t in svg.findall(".//{*}text"))
                self.assertGreaterEqual(smallest*width/float(svg.get("viewBox").split()[2]), 7)


if __name__ == "__main__":
    unittest.main()
