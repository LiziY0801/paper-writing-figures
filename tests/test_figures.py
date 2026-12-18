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


class LayoutTests(unittest.TestCase):
    def test_renderers_match_public_examples(self):
        for k, width in [("case", 234), ("case-trace", 234), ("I-compact", 486)]:
            with self.subTest(k=k):
                svg = draw.render(demo(k))
                self.assertEqual(svg, (ROOT / "examples" / (k + ".svg")).read_bytes())
                doc = ET.fromstring(svg)
                self.assertEqual(doc.get("width"), f"{width}pt")
                self.assertEqual(float(doc.get("viewBox").split()[2]), 2*width)
                texts = doc.findall(".//{*}text")
                self.assertTrue(any("Synthetic example" in el.text for el in texts))
                self.assertGreaterEqual(min(float(el.get("font-size")) for el in texts), 14)
                self.assertFalse(doc.findall(".//{*}image"))
                ids = [el.get("id") for el in doc.iter() if el.get("id")]
                self.assertEqual(len(ids), len(set(ids)))

    def test_case_bars_retain_their_denominator(self):
        d = demo("case")
        d["coverage"].update(top_k=[[1, 0], [3, 7], [5, 20]])
        doc = ET.fromstring(draw.render(d))
        for k, n in d["coverage"]["top_k"]:
            group = doc.find(f".//{{*}}g[@id='top-{k}']")
            rects = group.findall("{*}rect")
            self.assertEqual(len(rects), 1 + int(n > 0))
            if n:
                self.assertAlmostEqual(float(rects[1].get("width")) /
                                       float(rects[0].get("width")), n / 20)
            self.assertIn(f"{n} / 20", "".join(group.itertext()))

    def test_case_rejects_invalid_counts_and_ambiguous_endings(self):
        d = demo("case")
        for bad in ({"top_k": [[1, 7], [3, 6]]}, {"top_k": [[2, 1], [1, 2]]},
                    {"top_k": [[1, 1], [2, 21]]}, {"population": 19}, {"subset": True}):
            with self.assertRaises(ValueError):
                draw.render({**d, "coverage": {**d["coverage"], **bad}})
        with self.assertRaises(ValueError):
            draw.render({**d, "trace": demo("case-trace")["trace"]})
        with self.assertRaises(ValueError):
            draw.render({**d, "letters": "false"})

    def test_trace_order_and_optional_decoration(self):
        d = demo("case-trace")
        d.update(icons=False, letters=False, demo=False, task="Question A & B?")
        doc = ET.fromstring(draw.render(d))
        self.assertIsNone(doc.find(".//{*}g[@id='reader']"))
        self.assertNotIn("Synthetic example", "".join(doc.itertext()))
        self.assertIsNone(doc.find(".//{*}g[@id='coverage']"))
        text = [el.text for el in doc.findall(".//{*}text")]
        self.assertIn(d["task"], text)
        self.assertIn(d["captions"][0], text)
        expected = [item for row in d["trace"]["events"] for item in row]
        observed = [s for s in text if s in expected]
        self.assertEqual(observed, expected)
        self.assertIn("(a) "+d["captions"][0],
                      ET.fromstring(draw.render({**d, "letters": True})).itertext())

    def test_compact_computes_maxima_and_rank_by_id(self):
        d = demo("I-compact")
        d["entries"][0]["expanded"] = 0.98
        d["entries"].reverse()
        doc = ET.fromstring(draw.render(d))
        by_name = {}
        for group in doc.findall(".//{*}g"):
            if group.get("id", "").startswith("document-"):
                name, _, _, score, rank = [t.text for t in group.findall("{*}text")]
                by_name[name] = float(score), int(rank)
        self.assertEqual(by_name["Desk hours"], (0.98, 1))
        self.assertEqual(by_name["Book drop guide"], (0.94, 2))
        self.assertEqual(by_name["Late fees"], (0.34, 4))
        d["entries"][-1]["expanded"] = 0.94
        with self.assertRaises(ValueError):
            draw.render(d)

    def test_compact_matches_document_scores(self):
        d = demo("I-compact")
        h = {row["id"]: row for row in demo("H")["entries"]}
        for r in d["entries"]:
            self.assertEqual(r["original"], h[r["id"]]["before"])
            self.assertEqual(max(r["original"], r["expanded"]), h[r["id"]]["after"])
        for patch in ({"id": "hours"}, {"expanded": float("nan")}, {"expanded": 2.5}):
            with self.assertRaises(ValueError):
                draw.render({**d, "entries": [d["entries"][0], {**d["entries"][1], **patch},
                                                *d["entries"][2:]]})
        with self.assertRaises(ValueError):
            draw.render({**d, "match": ["return", "closing"]})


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
