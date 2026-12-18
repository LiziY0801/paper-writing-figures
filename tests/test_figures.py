"""Use python -m unittest discover -s tests from the repository root."""
import csv
from collections import Counter
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "paper-writing-figures"
SCRIPTS = SKILL / "scripts"
spec = importlib.util.spec_from_file_location("draw", SCRIPTS / "draw.py")
draw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(draw)


def demo(style):
    return json.loads((SKILL / "assets" / (style + ".json")).read_text("utf8"))


class FigureTests(unittest.TestCase):
    def test_committed_examples_are_reproducible(self):
        for k in "FHI":
            image = draw.render(demo(k))
            self.assertEqual(image, (ROOT / "examples" / (k + ".svg")).read_bytes())
            svg = ET.fromstring(image)
            self.assertTrue(svg.findall(".//{*}text"))
            self.assertIn("Synthetic example", "".join(svg.itertext()))
            self.assertEqual(svg.findall(".//{*}image"), [])
            keys = [e.get("id") for e in svg.iter() if e.get("id")]
            self.assertEqual(len(keys), len(set(keys)))

    def test_same_example_across_figures(self):
        f, h, i = map(demo, "FHI")
        self.assertEqual((f["population"], f["subset"], f["cases"]), (50, 20, 7))
        for j, field in enumerate(["before", "after"]):
            best = max(h["entries"], key=lambda row: row[field])
            self.assertEqual(best["label"], f["branches"][j][1])
        self.assertEqual(best["id"], h["focus"])
        # This example takes the maximum over old and new scores for each document.
        self.assertTrue(all(row["after"] >= row["before"] for row in h["entries"]))
        self.assertEqual(i["insets"][1]["steps"],
                         [f"{best['before']} and {best['after']}", f"keep {best['after']}"])

    def test_f_units_and_range(self):
        d = demo("F")
        d.update(subset=100, population=200, cases=33)
        svg = ET.fromstring(draw.render(d))
        population = svg.find(".//{*}g[@id='population']")
        self.assertEqual(len(population.findall("{*}circle")), 102)  # 100 observations + 2 keys
        d.update(subset=101)
        self.assertIn(b"Share of subset", draw.render(d))
        for k, v in (("cases", 0), ("cases", 102), ("subset", True), ("population", 1)):
            with self.assertRaises(ValueError):
                draw.render({**d, k: v})

    def test_identity_survives_permutation(self):
        d = demo("H")
        for seq in (d["entries"], list(reversed(d["entries"]))):
            i = next(j for j, x in enumerate(seq) if x["id"] == d["focus"])
            svg = ET.fromstring(draw.render({**d, "entries": seq}))
            group = svg.find(f".//{{*}}g[@id='item-{i+1}']")
            self.assertEqual([t.text for t in group.findall("{*}text")],
                             ["3", "Book drop guide", "0.59", "1", "Book drop guide", "0.94"])

    def test_unsafe_assumptions_rejected(self):
        for field, val in (("id", "hours"), ("after", .87), ("before", float("inf")),
                           ("label", "x" * 100)):
            h = demo("H")
            h["entries"][1][field] = val
            with self.assertRaises(ValueError):
                draw.render(h)
        d = demo("I")
        d["insets"].reverse()
        with self.assertRaises(ValueError):
            draw.render(d)

    def test_svg_is_escaped(self):
        d = demo("I")
        d.update(title="A < B & C", demo=False)
        svg = ET.fromstring(draw.render(d))
        self.assertEqual(svg.find("{*}title").text, d["title"])
        self.assertNotIn("Synthetic example", "".join(svg.itertext()))

    def test_output_collision_keeps_original(self):
        with TemporaryDirectory() as folder:
            dst = Path(folder) / "sample.svg"
            dst.write_bytes(b"preserve")
            result = subprocess.run([sys.executable, str(SCRIPTS / "draw.py"),
                                     str(SKILL / "assets" / "H.json"), str(dst)],
                                    capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(dst.read_bytes(), b"preserve")


class AtlasTests(unittest.TestCase):
    def test_metadata(self):
        with (SKILL / "references" / "atlas.csv").open(encoding="utf-8-sig", newline="") as f:
            data = list(csv.DictReader(f))
        self.assertEqual(Counter(d["venue"] for d in data), {"ACL":24, "ICML":28, "ICLR":42})
        for field in ["official", "pdf", "id", "title"]:
            self.assertEqual(len({d[field] for d in data}), 94)
        for d in data:
            self.assertEqual(d["year"], "2026")
            self.assertTrue(d["pdf"].endswith("#page=" + d["pdf_page"]))
            self.assertTrue(d["figure"] and d["observation_zh"] and d["takeaway_zh"])

    def test_offline_search(self):
        for args, first in ((["--style", "I"], "ICLR03"), (["--style", "F"], "ICLR29"),
                            (["--venue", "ICML", "--style", "H", "ranking"], "ICML14")):
            out = subprocess.check_output([sys.executable, str(SCRIPTS / "find_figures.py"),
                                           *args, "--limit", "1", "--json"])
            hits = json.loads(out)
            self.assertEqual([x["id"] for x in hits], [first])


if __name__ == "__main__":
    unittest.main()
