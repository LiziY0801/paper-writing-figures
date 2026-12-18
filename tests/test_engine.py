"""Engine regression checks, including plots when Matplotlib is installed."""
from importlib.util import find_spec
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
import plots
import proof
import themes


def load(name):
    return json.loads((SKILL / "assets" / (name + ".json")).read_text("utf8"))


class Engine(unittest.TestCase):
    def test_profiles_keep_values_and_geometry(self):
        for name, height in {"case":87, "case-trace":92, "F":103.5, "H":93,
                             "I":112, "I-compact":108.5}.items():
            d = load(name)
            geometries, colors = set(), set()
            for key in themes.THEMES:
                root = ET.fromstring(draw.render(d, palette=key))
                self.assertEqual(root.attrib.pop("data-palette"), key)
                self.assertEqual(root.get("height"), f"{height:g}pt")
                colors.add(tuple(node.get("fill") for node in root.iter()))
                for node in root.iter():
                    for attr in ("fill", "stroke"):
                        node.attrib.pop(attr, None)
                geometries.add(ET.tostring(root))
            self.assertEqual(len(geometries), 1)
            self.assertEqual(len(colors), 5)

    def test_diagrams_omit_ancillary_calculations_but_keep_the_claim(self):
        def content(svg):
            return ["".join(n.itertext()) for n in ET.fromstring(svg).findall(".//{*}text")]
        for name, keep, extra in [("case","Answer present","Top 20"),
                                ("case-trace","$57","Groceries"),
                                ("F","8 pieces","18 missing a step"),
                                ("I","sailboat","0.173"),
                                ("H","Document C","RRF × 1000"),
                                ("I-compact","Output for fly","0.284")]:
            with self.subTest(name=name):
                d = load(name)
                paper = draw.render(d)
                audit = draw.render(d,view="audit")
                self.assertEqual(paper,draw.render(dict(d,view="audit"),view="paper"))
                self.assertIn(keep,content(paper))
                self.assertIn(keep,content(audit))
                self.assertNotIn(extra,content(paper))
                self.assertIn(extra,content(audit))
                self.assertLessEqual(len(content(paper)),len(content(audit)))
                with self.assertRaises(ValueError):
                    draw.render(d,view="typo")

    def test_case_can_stand_alone(self):
        d = load("case")
        del d["rates"]
        self.assertIn(b"Answer present",draw.render(d))
        with self.assertRaises(ValueError):
            draw.render(d,view="audit")

    def test_palette_precedence(self):
        spec = load("case")
        default = draw.render(spec)
        spec["palette"] = "plum"
        self.assertNotEqual(default, draw.render(spec))
        self.assertEqual(default, draw.render(spec, palette="pine"))
        with self.assertRaises(ValueError):
            draw.render(spec, palette="unknown")

    def test_duplicate_keys_refused(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "input.json"
            svg = path.with_suffix(".svg")
            path.write_text('{"style":"H","style":"case"}', encoding="utf8")
            proc = subprocess.run([sys.executable, str(SKILL/"scripts/draw.py"), str(path), str(svg)],
                                  capture_output=True)
            self.assertIn(b"Duplicate JSON key", proc.stderr)
            self.assertFalse(svg.exists())

    def test_proof_protects_companions_and_input(self):
        with TemporaryDirectory() as tmp:
            svg = Path(tmp) / "plot.svg"
            backup = svg.with_suffix(".qa.json")
            backup.write_text("original", encoding="utf8")
            for force, source in [(False, None), (True, backup)]:
                with self.assertRaises(ValueError):
                    proof.export(b"", svg, force, source)
                self.assertFalse(svg.exists())
                self.assertEqual(backup.read_text(encoding="utf8"), "original")

    def test_intervals_preserve_zero_and_asymmetry(self):
        spec = load("plots/interval")
        row = spec["rows"][0]
        row.update(low=-1, high=0)
        self.assertEqual(plots.intervals(spec)[0]["high"], 0)
        self.assertEqual(plots.fmt(-3.125), "−3.13")
        self.assertEqual(plots.fmt(-.0001, True), "0.00")
        for change in [dict(high=-2), dict(n=0), dict(n=True), dict(estimate=float("nan")),
                       dict(low=-float("inf")), dict(label="Long"), dict(subgroup=1)]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                plots.intervals(dict(spec, rows=[dict(row, **change), spec["rows"][-1]]))

    def test_denominators(self):
        d = load("plots/rate")
        rows = d["rows"]
        rows[0]["percent"] = 52.50
        plots.rate_rows(d)
        for change in [dict(percent=52.51), dict(count=81), dict(count=-1), dict(count=True),
                       dict(count=41,percent=51.25), dict(n=84,percent=50)]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                plots.rate_rows(dict(d,rows=[dict(rows[0], **change), *rows[1:]]))
        with self.assertRaises(ValueError):
            plots.rate_rows(dict(d,partition=False,rows=[dict(label="Empty",n=0,count=0,percent=0)]))

    def test_breakdown_uses_event_denominator(self):
        spec = load("plots/rate-pair")
        plots.pair_rows(spec)
        for change in [dict(boundary_before="missing"),dict(subtotal={"members":["Index","Index"]}),
                       dict(rows=[dict(spec["rows"][0],count=0),*spec["rows"][1:]])]:
            with self.assertRaises(ValueError):
                plots.pair_rows(dict(spec,**change))


@unittest.skipUnless(find_spec("matplotlib"), "optional Matplotlib plots")
class Plots(unittest.TestCase):
    def test_views_keep_live_text_and_provenance(self):
        for mode in ("interval", "rate", "rate-pair"):
            spec = load("plots/" + mode)
            for view in ("paper", "audit"):
                with self.subTest(mode=mode, view=view):
                    root = ET.fromstring(draw.render(dict(spec, view=view)))
                    self.assertEqual(root.get("width"), "234pt")
                    self.assertIn("Synthetic example", root.find("{*}desc").text)
                    self.assertIn("Synthetic example", [v.text for v in root.findall(".//{*}text")])
                    self.assertFalse(root.findall(".//{*}image"))
                    with self.assertRaises((ValueError,KeyError)):
                        draw.render(dict(spec, demo=False, view=view))

    def test_audit_is_opt_in(self):
        checks = {"interval": ("n", "+4.00"), "rate": ("Count / n", "42 / 80"),
                  "rate-pair": ("24 / 160", "280 queries")}
        for mode, labels in checks.items():
            spec = load("plots/" + mode)
            paper = draw.render(spec)
            audit = draw.render(dict(spec, view="audit"))
            self.assertEqual(paper, draw.render(dict(spec, view="audit"), view="paper"))
            for value in labels:
                self.assertIn(value, [n.text for n in ET.fromstring(audit).findall(".//{*}text")])
                self.assertNotIn(value, [n.text for n in ET.fromstring(paper).findall(".//{*}text")])
            with self.assertRaises(ValueError):
                draw.render(dict(spec, view="unknown"))

    def test_paper_pair_marks_only_a_contiguous_subtotal(self):
        d = load("plots/rate-pair")
        d["boundary_before"] = d["rows"][-1]["label"]
        paper = ET.fromstring(draw.render(d))
        self.assertIn("70%", [n.text for n in paper.findall(".//{*}text")])
        d["breakdown"][0], d["breakdown"][1] = d["breakdown"][1], d["breakdown"][0]
        ungrouped = ET.fromstring(draw.render(d))
        self.assertNotIn("70%", [n.text for n in ungrouped.findall(".//{*}text")])
        with self.assertRaises(ValueError):
            draw.render(dict(d, axis_labels=["One axis"]))

    def test_plot_distinguishes_missing_from_zero(self):
        d = load("plots/rate")
        d.update(partition=False, rows=[dict(label="Empty",n=0,count=0),dict(label="Zero",n=30,count=0)])
        text = [n.text for n in ET.fromstring(draw.render(d)).findall(".//{*}text")]
        self.assertIn("N/A",text)
        self.assertIn("0%",text)
        audit = ET.fromstring(draw.render(d, view="audit"))
        self.assertIn("0.00%", [n.text for n in audit.findall(".//{*}text")])

    def test_full_share_in_narrow_pair(self):
        d = load("plots/rate-pair")
        for row in d["breakdown"]:
            row["count"] = 60 if row["label"] == "Parse" else 0
        text = [n.text for n in ET.fromstring(draw.render(d, view="audit")).findall(".//{*}text")]
        self.assertEqual(text.count("100%"), 2)
        ET.fromstring(draw.render(d, view="paper"))

    def test_no_silent_clipping(self):
        d = load("plots/rate")
        d["rows"][0]["label"] = "This label covers the bar"
        with self.assertRaisesRegex(ValueError, "plotting area"):
            draw.render(d)
        with self.assertRaisesRegex(ValueError, "bounds|Overlapping"):
            draw.render(dict(load("plots/rate"),view="audit",title="A long title that collides with the synthetic notice"))


if __name__ == "__main__":
    unittest.main()
