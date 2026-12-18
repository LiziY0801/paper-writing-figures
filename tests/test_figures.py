"""Use python -m unittest discover -s tests from the repository root."""
import csv
from collections import Counter
import importlib.util
import json
import math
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


def direct_scores():
    """Legacy H accepts two scores per item, independent of either retrieval operator."""
    return {
        "style": "H", "demo": True, "title": "Rank change", "context": "A query",
        "item": "Document", "before": "Original", "after": "Merged",
        "score_label": "Score", "focus": "c",
        "entries": [
            {"id": "a", "label": "Doc A", "before": .87, "after": .87},
            {"id": "b", "label": "Doc B", "before": .71, "after": .76},
            {"id": "c", "label": "Doc C", "before": .59, "after": .94},
            {"id": "d", "label": "Doc D", "before": .34, "after": .34},
        ],
    }


def maximum_case():
    return {
        "style": "I-compact", "title": "Merge by ID", "demo": True, "context": "Two searches",
        "query": ["find", "nearby", "rail", "stops"], "match": ["rail", "stops"],
        "synonym": ["train", "stations"], "index": "Route index",
        "entries": [{"id": r["id"], "label": r["label"], "original": r["before"],
                     "expanded": v}
                    for r, v in zip(direct_scores()["entries"], [.64, .76, .94, .22])],
    }


def count_case():
    d = demo("case")
    del d["rates"]
    d["coverage"] = {"unit": "queries", "population": 45, "subset_label": "Subset",
                     "subset": 20, "top_k": [[1, 6], [2, 11], [3, 15]]}
    return d


def group_text(svg, key):
    return [t.text for t in svg.find(f".//{{*}}g[@id='{key}']").findall("{*}text")]


class FigureTests(unittest.TestCase):
    def test_f_units_and_range(self):
        d = demo("F")
        self.assertEqual((d["population"], d["subset"], d["cases"]), (45, 20, 6))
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
        d = direct_scores()
        for seq in (d["entries"], list(reversed(d["entries"]))):
            i = next(j for j, x in enumerate(seq) if x["id"] == d["focus"])
            svg = ET.fromstring(draw.render({**d, "entries": seq}))
            self.assertEqual(group_text(svg, f"item-{i+1}"),
                             ["3", "Doc C", "0.59", "1", "Doc C", "0.94"])

    def test_rrf_uses_rank_positions_and_identity(self):
        d = demo("H")
        self.assertEqual(d["operator"], "rrf")
        lists = d["rankings"]
        self.assertEqual(len(lists), 3)
        ids = {r["id"] for r in d["entries"]}
        for ranking in lists:
            self.assertCountEqual(ranking, ids)
        for entries in (d["entries"], list(reversed(d["entries"]))):
            svg = ET.fromstring(draw.render({**d, "entries": entries}))
            expected = {key: [] for key in ids}
            for n in (2, 3):
                values = {key: math.fsum(1 / (61 + ranking.index(key))
                                         for ranking in lists[:n]) for key in ids}
                for rank, key in enumerate(sorted(ids, key=values.get, reverse=True), 1):
                    expected[key].extend([str(rank), f"{1000 * values[key]:.2f}"])
            for j, row in enumerate(entries, 1):
                first, old, last, new = expected[row["id"]]
                self.assertEqual(group_text(svg, f"item-{j}"),
                                 [first, row["label"], old, last, row["label"], new])

    def test_rrf_rejects_incomplete_duplicate_and_ambiguous_inputs(self):
        d = demo("H")
        ids, second, third = d["rankings"]
        # Cyclic shifts of the last three IDs give distinct two-list scores,
        # then exactly equal sums with three lists, regardless of addition order.
        shift1 = ids[:-3] + ids[-2:] + ids[-3:-2]
        shift2 = ids[:-3] + ids[-1:] + ids[-3:-1]
        for rankings in ([ids[:-1], second, third], [ids, second, third[:-1]+third[:1]],
                         [ids, second], [ids, shift1, shift2]):
            with self.subTest(rankings=rankings), self.assertRaises(ValueError):
                draw.render({**d, "rankings": rankings})
        for name in ("before", "after"):
            d = demo("H")
            d["entries"][0][name] = 0.42
            with self.assertRaises(ValueError):
                draw.render(d)

    def test_unsafe_assumptions_rejected(self):
        for field, val in (("id", "a"), ("after", .87), ("before", float("inf")),
                           ("label", "x" * 100)):
            h = direct_scores()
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
        for k in ("F", "H", "I", "case", "case-trace", "I-compact"):
            with self.subTest(k=k):
                width = 234 if k.startswith("case") else 486
                svg = draw.render(demo(k))
                self.assertEqual(svg, (ROOT / "examples" / (k + ".svg")).read_bytes())
                doc = ET.fromstring(svg)
                self.assertIn(demo(k)["source"], doc.find("{*}desc").text)
                self.assertIn("https://", demo(k)["source"])
                self.assertEqual(doc.get("width"), f"{width}pt")
                self.assertEqual(float(doc.get("viewBox").split()[2]), 2*width)
                texts = doc.findall(".//{*}text")
                self.assertEqual(any("Synthetic example" in el.text for el in texts),
                                 demo(k)["demo"])
                self.assertGreaterEqual(min(float(el.get("font-size")) for el in texts), 14)
                self.assertFalse(doc.findall(".//{*}image"))
                ids = [el.get("id") for el in doc.iter() if el.get("id")]
                self.assertEqual(len(ids), len(set(ids)))

    def test_unknown_operators_require_explicit_handling(self):
        for k in ("H", "I-compact"):
            with self.subTest(k=k), self.assertRaises(ValueError):
                draw.render({**demo(k), "operator": "unknown"})

    def test_case_bars_retain_their_denominator(self):
        d = count_case()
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
        d = count_case()
        for bad in ({"top_k": [[1, 7], [3, 6]]}, {"top_k": [[2, 1], [1, 2]]},
                    {"top_k": [[1, 1], [2, 21]]}, {"population": 19}, {"subset": True}):
            with self.assertRaises(ValueError):
                draw.render({**d, "coverage": {**d["coverage"], **bad}})
        with self.assertRaises(ValueError):
            draw.render({**d, "trace": demo("case-trace")["trace"]})
        with self.assertRaises(ValueError):
            draw.render({**d, "letters": "false"})

    def test_case_percentages_have_a_fixed_scale(self):
        d = demo("case")
        self.assertEqual(d["rates"]["top_k"], [[1, 44.9], [5, 66.8], [20, 78.1], [100, 85.0]])
        for rows in (d["rates"]["top_k"], [[1, 0], [3, 50], [4, 50], [7, 100]]):
            svg = ET.fromstring(draw.render({**d, "rates": {**d["rates"], "top_k": rows}}))
            self.assertEqual(group_text(svg, "rates"), [d["rates"]["label"], d["rates"]["scope"]])
            for k, pct in rows:
                g = svg.find(f".//{{*}}g[@id='top-{k}']")
                bars = g.findall("{*}rect")
                self.assertEqual(len(bars), 1 + int(pct > 0))
                if pct:
                    self.assertAlmostEqual(float(bars[1].get("width")) /
                                           float(bars[0].get("width")), pct / 100)
                self.assertIn(f"{pct}%", group_text(svg, f"top-{k}"))

    def test_rates_reject_invalid_cutoffs_values_and_mixed_endings(self):
        d = demo("case")
        invalid = ([[True, 12], [2, 20]], [[1, False], [2, 20]], [[1, -1], [2, 20]],
                   [[1, 12], [1, 16]], [[2, 12], [1, 16]], [[0, 12], [1, 16]],
                   [[1, 12], [1.5, 17]], [[1, 12], [2, 11]], [[1, 12], [2, 100.1]],
                   [[1, 12], [2, float("nan")]], [[1, 12], [2, float("inf")]])
        for rows in invalid:
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                draw.render({**d, "rates": {**d["rates"], "top_k": rows}})
        for name, source in (("coverage", count_case()), ("trace", demo("case-trace"))):
            with self.assertRaises(ValueError):
                draw.render({**d, name: source[name]})
        del d["rates"]
        with self.assertRaises(ValueError):
            draw.render(d)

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
        d = maximum_case()
        d["entries"][0]["expanded"] = 0.98
        d["entries"].reverse()
        doc = ET.fromstring(draw.render(d))
        by_name = {}
        for group in doc.findall(".//{*}g"):
            if group.get("id", "").startswith("document-"):
                name, _, _, score, rank = [t.text for t in group.findall("{*}text")]
                by_name[name] = float(score), int(rank)
        self.assertEqual(by_name["Doc A"], (0.98, 1))
        self.assertEqual(by_name["Doc C"], (0.94, 2))
        self.assertEqual(by_name["Doc D"], (0.34, 4))
        d["entries"][-1]["expanded"] = 0.94
        with self.assertRaises(ValueError):
            draw.render(d)

    def test_compact_matches_document_scores(self):
        d = maximum_case()
        h = {row["id"]: row for row in direct_scores()["entries"]}
        for r in d["entries"]:
            self.assertEqual(r["original"], h[r["id"]]["before"])
            self.assertEqual(max(r["original"], r["expanded"]), h[r["id"]]["after"])
        for patch in ({"id": "a"}, {"expanded": float("nan")}, {"expanded": 2.5}):
            with self.assertRaises(ValueError):
                draw.render({**d, "entries": [d["entries"][0], {**d["entries"][1], **patch},
                                                *d["entries"][2:]]})
        with self.assertRaises(ValueError):
            draw.render({**d, "match": ["find", "stops"]})

    def test_attention_scales_before_softmax_and_multiplies_unrounded_weights(self):
        d = demo("I-compact")
        self.assertEqual(d["operator"], "attention")
        for i in range(3):
            svg = ET.fromstring(draw.render({**d, "focus": i}))
            q = d["Q"][i]
            scores = [(q[0]*k[0] + q[1]*k[1]) / math.sqrt(2) for k in d["K"]]
            denom = sum(map(math.exp, scores))
            weights = [math.exp(s) / denom for s in scores]
            for j, w in enumerate(weights):
                key = group_text(svg, f"key-{j+1}")
                self.assertEqual(key[0], d["tokens"][j])
                self.assertEqual(key[-2:], [f"{scores[j]:.3f}".replace("-", "−"), f"{w:.3f}"])
            out = [sum(w*r[j] for w, r in zip(weights, d["V"])) for j in (0, 1)]
            self.assertEqual(group_text(svg, "context-vectors")[2*i+2],
                             f"[{out[0]:.3f}, {out[1]:.3f}]".replace("-", "−"))
        d["V"][1][1] = 2
        svg = ET.fromstring(draw.render(d))
        self.assertIn("[0.926, 0.454]", group_text(svg, "context-vectors"))
        d["Q"] = [[0, 0]]*3
        svg = ET.fromstring(draw.render(d))
        self.assertEqual(group_text(svg, "context-vectors").count("[0.667, 1.000]"), 3)

    def test_attention_rejects_invalid_values_and_shapes(self):
        d = demo("I-compact")
        for patch in ({"tokens": ["A", "A", "B"]}, {"focus": True}, {"focus": 3},
                      {"Q": [[1, 2]]}, {"K": [[1]]*3}, {"V": [[True, 0]]*3},
                      {"K": [[0, float("nan")]]*3}, {"Q": [[0, 10]]*3}):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                draw.render({**d, **patch})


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
