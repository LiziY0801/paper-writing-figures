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


def generic_f():
    return {
        "style": "F", "title": "Route retrieval", "context": "Example", "demo": True,
        "population": 45, "subset": 20, "subset_label": "Queries with two stops",
        "unit": "queries", "cases": 6, "hit_label": "Found", "other_label": "Missed",
        "example_label": "One example", "example": "Find the nearest station",
        "branches": [["Original", "Bus stop", "Miss"], ["Expanded", "Rail stop", "Hit"]],
    }


def generic_i():
    return {
        "style": "I", "title": "Route search", "context": "Example", "demo": True,
        "input": ["Request", "station"], "paths": [["Lookup", "name"], ["Lookup", "location"]],
        "merge": ["Merge", "unique IDs"], "output": ["Rank", "by distance"],
        "insets": [
            {"target": "lower", "title": "Location", "steps": ["GPS", "Radius"], "note": "Filter."},
            {"target": "merge", "title": "Merge", "steps": ["Sort", "Deduplicate"], "note": "Combine."},
        ],
    }


def generic_case(ending="coverage"):
    endings = {
        "coverage": {"unit": "queries", "population": 45, "subset_label": "Subset",
                     "subset": 20, "top_k": [[1, 6], [2, 11], [3, 15]]},
        "rates": {"label": "Retrieval", "scope": "Dev", "top_k": [[1, 0], [3, 50], [4, 50], [7, 100]]},
        "trace": {"label": "Events", "events": [["Read", "Two routes."], ["Rank", "Nearest first."]]},
    }
    return {
        "style": "case", "title": "Route search", "context": "Example", "demo": True,
        "task_label": "Query", "task": "Where is the nearest station?",
        "evidence_label": "Routes", "excerpts": [["First", "Orange line"], ["Second", "Blue line"]],
        "choices": [["Route 1", "Stop A"], ["Route 2", "Stop B"]],
        "mechanism_label": "Search", "steps": ["Read map", "Compute", "Sort"],
        "feedback": "Stop B is closer.", "captions": ["Routes", "Distance", "Outcome"],
        ending: endings[ending],
    }


def group(svg, key):
    node = svg.find(f".//{{*}}g[@id='{key}']")
    if node is None:
        raise AssertionError(f"Missing SVG group {key}")
    return node


def group_text(svg, key):
    return ["".join(t.itertext()) for t in group(svg, key).findall("{*}text")]


class FigureTests(unittest.TestCase):
    def test_f_units_and_range(self):
        d = generic_f()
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
        d = dict(demo("H"), view="audit")
        self.assertEqual(d["operator"], "rrf")
        lists = d["rankings"]
        self.assertEqual(len(lists), 3)
        ids = {r["id"] for r in d["entries"]}
        for ranking in lists:
            self.assertCountEqual(ranking, ids)
        for entries in (d["entries"], list(reversed(d["entries"]))):
            svg = ET.fromstring(draw.render({**d, "entries": entries}))
            for j, ranking in enumerate(lists, 1):
                self.assertEqual(group_text(svg, f"list-{j}")[1:], ranking)
            self.assertIn("RRF × 1000", group_text(svg, "columns"))
            footer = " ".join(group_text(svg, "contributions"))
            self.assertIn("1,000 ×", footer)
            for ranking in lists:
                self.assertIn(f"1/{61+ranking.index(d['focus'])}", footer)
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
                if row["id"] == d["focus"]:
                    self.assertIn(new, footer)
        plain = ET.fromstring(draw.render({**d, "show_lists": False}))
        self.assertIsNone(plain.find(".//{*}g[@id='inputs']"))
        self.assertEqual(group_text(plain, "item-3")[::3], ["3", "1"])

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

    def test_rrf_expands_with_list_size_and_moves_focus_by_id(self):
        for n in range(1, 9):
            ids = list("ABCDEFGH"[:n])
            d = dict(demo("H"), view="audit", entries=[{"id": key, "label": "Document " + key} for key in ids],
                     rankings=[ids, ids, ids[::-1]], focus=ids[-1])
            svg = ET.fromstring(draw.render(d))
            self.assertEqual(float(svg.get("height")[:-2]), (89 + 35 * n) / 2)
            self.assertEqual(group_text(svg, "contributions")[1], f"({n}, {n}, 1)")
            self.assertEqual(group_text(svg, f"list-3")[1], ids[-1])
            self.assertIn(f"Document {ids[-1]}", group_text(svg, f"item-{n}"))
        with self.assertRaises(ValueError):
            draw.render({**direct_scores(), "rankings": demo("H")["rankings"]})

    def test_unsafe_assumptions_rejected(self):
        for field, val in (("id", "a"), ("after", .87), ("before", float("inf")),
                           ("label", "x" * 100)):
            h = direct_scores()
            h["entries"][1][field] = val
            with self.assertRaises(ValueError):
                draw.render(h)
        d = generic_i()
        d["insets"].reverse()
        with self.assertRaises(ValueError):
            draw.render(d)

    def test_svg_is_escaped(self):
        d = generic_i()
        d.update(title="A < B & C", demo=False)
        svg = ET.fromstring(draw.render(d))
        self.assertEqual(svg.find("{*}title").text, d["title"])
        self.assertNotIn("Synthetic example", "".join(svg.itertext()))

    def test_optional_insets_and_path_counts(self):
        d = generic_i()
        paths = d["paths"] + [["Rerank", "distance"]]
        lower, merge = d["insets"]
        for n in (1, 2, 3):
            for insets in ([], [lower], [merge], [lower, merge]):
                with self.subTest(paths=n, insets=len(insets)):
                    spec = {**d, "paths": paths[:n], "insets": insets}
                    svg = ET.fromstring(draw.render(spec))
                    expected = [s for pair in [d["input"], *paths[:n], d["merge"], d["output"]]
                                for s in pair]
                    self.assertCountEqual(group_text(svg, "main-path"), expected)
                    details = [g.get("id") for g in svg.findall(".//{*}g")
                               if g.get("id", "").endswith("-detail")]
                    self.assertEqual(details, [r["target"]+"-detail" for r in insets])
                    for r in insets:
                        self.assertIn(r["title"], group_text(svg, r["target"]+"-detail"))
                    if not insets:
                        del spec["insets"]
                        self.assertEqual(draw.render(spec), draw.render({**spec, "insets": []}))
        for patch in ({"paths": []}, {"paths": paths*2}, {"insets": [lower, lower]},
                      {"insets": [lower, merge, lower]}, {"insets": [{**lower, "target": "top"}]}):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                draw.render({**d, **patch})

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
    def test_gallery_is_self_contained_and_attributed(self):
        """The editable compositions travel with the skill independently of the renderer."""
        gallery = SKILL / "assets" / "gallery"
        review = (SKILL / "references" / "figure-review.md").read_text("utf8")
        for item in (SKILL / "assets").glob("*.json"):
            with self.subTest(example=item.stem):
                data = demo(item.stem)
                file = gallery / (item.stem + ".svg")
                self.assertIn("../assets/gallery/" + file.name, review)
                svg = ET.parse(file).getroot()
                self.assertIn(data["source"], svg.find("{*}desc").text)
                text = svg.findall(".//{*}text")
                self.assertTrue(text and svg.findall(".//{*}g[@id]"))
                self.assertEqual(any("Synthetic example" in "".join(t.itertext())
                                     for t in text), data["demo"])
                self.assertFalse(svg.findall(".//{*}image"))
                self.assertFalse(svg.findall(".//{*}script"))
                self.assertFalse(any(attr.split("}")[-1] == "href" and not value.startswith("#")
                                     for el in svg.iter() for attr, value in el.attrib.items()))
                width = 234 if data["style"] == "case" else 486
                self.assertEqual(svg.get("width"), f"{width}pt")
                self.assertGreaterEqual(min(float(t.get("font-size")) for t in text), 14)

    def test_renderers_match_public_examples(self):
        sources = {"F": ("Wei", "Fig"), "H": ("Cormack", "10.1145"),
                   "I": ("Radford", "radford21a"), "case": ("Karpukhin", "Table 5", "Table 7"),
                   "case-trace": ("Wei", "Fig. 10"), "I-compact": ("Vaswani", "1706.03762")}
        for k, keywords in sources.items():
            with self.subTest(k=k):
                width = 234 if k.startswith("case") else 486
                data = demo(k)
                svg = draw.render(data)
                self.assertEqual(svg, (ROOT / "examples" / (k + ".svg")).read_bytes())
                self.assertEqual(svg, (ROOT / "skills" / "paper-writing-figures" / "assets" /
                                       "paper" / (k + ".svg")).read_bytes())
                doc = ET.fromstring(svg)
                self.assertIn(data["source"], doc.find("{*}desc").text)
                for item in ("https://", *keywords):
                    self.assertIn(item, data["source"])
                self.assertEqual(data["demo"], k in ("H", "I", "I-compact"))
                self.assertEqual(doc.get("width"), f"{width}pt")
                self.assertEqual(float(doc.get("viewBox").split()[2]), 2*width)
                texts = doc.findall(".//{*}text")
                self.assertEqual(any("Synthetic example" in "".join(el.itertext()) for el in texts),
                                 data["demo"])
                self.assertGreaterEqual(min(float(el.get("font-size")) for el in texts), 14)
                self.assertFalse(doc.findall(".//{*}image"))
                ids = [el.get("id") for el in doc.iter() if el.get("id")]
                self.assertEqual(len(ids), len(set(ids)))

    def test_unknown_operators_require_explicit_handling(self):
        for k in ("F", "H", "I", "I-compact", "case"):
            with self.subTest(k=k), self.assertRaises(ValueError):
                draw.render({**demo(k), "operator": "unknown"})

    def test_wire_counts_ticks_and_units(self):
        d = dict(demo("F"), view="audit")
        self.assertEqual((d["population"], d["subset"], d["cases"]), (45, 20, 6))
        for feet, size in ((4, 6), (3, 4)):
            svg = ET.fromstring(draw.render({**d, "feet": feet, "piece_inches": size}))
            dots = group(svg, "population").findall("{*}circle")
            colors = [el.get("fill") for el in group(svg, "outcomes").findall("{*}circle")]
            self.assertEqual(Counter(el.get("fill") for el in dots), {colors[0]: 6, colors[1]: 14})
            self.assertEqual(svg.get("height"), "103.5pt")
            self.assertEqual(group_text(svg, "reviewed-errors"),
                             ["45 reviewed PaLM 62B errors", "20 semantic", "18 missing a step", "7 other"])
            self.assertEqual(len(group(svg, "population").findall("{*}path")), 1)
            self.assertIn("6 correct", group_text(svg, "outcomes"))
            self.assertIn("14 still incorrect", group_text(svg, "outcomes"))
            ruler = group(svg, "wire-ruler")
            ticks = group_text(svg, "wire-ruler")
            self.assertEqual([int(s.split()[0]) for s in ticks if s.endswith(" ft")],
                             list(range(feet + 1)))
            labels = [int(s.split()[0]) for s in ticks if s.endswith(" in")]
            self.assertEqual(labels, list(range(0, 12*feet+1, size)))
            parts = 12*feet//size
            self.assertEqual(len(ruler.findall("{*}rect[@rx='3']")), parts)
            results = group_text(svg, "wire-comparison")
            self.assertIn(f"{feet*size} pieces", results)
            self.assertIn(f"{parts} pieces", results)
        for patch in ({"piece_inches": 5}, {"subset": 21}, {"cases": 22}, {"feet": True},
                      {"missedStep": 26}, {"missedStep": -1}, {"missedStep": True},
                      {"cases": True}, {"cases": 0}, {"wire_operations": {}}):
            with self.assertRaises(ValueError):
                draw.render({**d, **patch})

    def test_wire_identity_and_unobserved_counts(self):
        d = dict(demo("F"), view="audit")
        reviewed, other = d["models"]
        svg = ET.fromstring(draw.render({**d, "models": [other, reviewed]}))
        labels = group_text(svg, "wire-comparison")
        self.assertEqual(labels[::5], [other, reviewed])
        self.assertEqual(labels[4::5], ["8 pieces", "24 pieces"])
        self.assertIn(reviewed, group_text(svg, "reviewed-errors")[0])
        self.assertIn(other, group_text(svg, "population"))
        # Neither model converts feet to inches in this counterexample.
        ops = dict.fromkeys(d["models"], "multiply_mixed")
        svg = ET.fromstring(draw.render({**d, "wire_operations": ops, "cases": 0, "demo": True}))
        self.assertEqual(group_text(svg, "wire-comparison")[4::5], ["24 pieces"] * 2)
        self.assertIn("0 correct", group_text(svg, "outcomes"))
        for patch in ({"wire_operations": ops, "cases": d["subset"]},
                      {"wire_operations": {reviewed: "multiply_mixed", other: "unspecified"}},
                      {"reviewed_model": other}, {"models": [other, other]}):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                draw.render({**d, **patch})
        for key in ("wire_operations", "reviewed_model", "missedStep"):
            with self.subTest(missing=key), self.assertRaises(ValueError):
                draw.render({k: v for k, v in d.items() if k != key})

    def test_receipt_follows_the_missing_tip(self):
        d = dict(demo("case-trace"), view="audit")
        for tip in (4, 6):
            svg = ET.fromstring(draw.render({**d, "tip": tip}))
            self.assertIn("$10", group_text(svg, "receipt"))
            self.assertEqual(group_text(svg, "tip"), ["Driver tip", f"${tip}"])
            self.assertEqual(group_text(svg, "calculation-1"),
                             ["PaLM 62B", "$40", "$50", "$53", "Tip omitted", "$53"])
            self.assertEqual(group_text(svg, "calculation-2"),
                             ["PaLM 540B", "$40", "$50", "$53", f"+ ${tip}", f"${53+tip}"])
            self.assertEqual(svg.get("height"), "146pt")
        for patch in ({"groceries": 41}, {"delivery": False}, {"tip": -1}):
            with self.assertRaises(ValueError):
                draw.render({**d, **patch})

    def test_receipt_binds_the_tip_to_model_ids(self):
        d = dict(demo("case-trace"), view="audit")
        d.update(demo=True, models=["B", "A"], groceries=80, service_pct=10, delivery=5, tip=9)
        for a, b in ((True, False), (False, True), (True, True), (False, False)):
            recorded = {"A": a, "B": b}
            for order in (["A", "B"], ["B", "A"]):
                svg = ET.fromstring(draw.render({**d, "tip_included": recorded, "models": order}))
                for j, model in enumerate(order, 1):
                    name = f"calculation-{j}"
                    outcome = ["+ $9", "$102"] if recorded[model] else ["Tip omitted", "$93"]
                    self.assertEqual(group_text(svg, name), [model, "$80", "$88", "$93", *outcome])
                    status = "correct" if recorded[model] else "incorrect"
                    self.assertEqual(group(svg, name).find("{*}title").text, f"{model} · {status}")
        del d["tip_included"]
        for patch in ({}, {"tip_included": {"A": False}}, {"tip_included": {"A": 0, "B": True}},
                      {"tip_included": {"A": True, "B": None}}, {"tip_included": {"A": True, "C": False}},
                      {"tip_included": {"A": True}, "models": ["A", "A"]}):
            with self.subTest(patch=patch), self.assertRaisesRegex(ValueError, "tip_included"):
                draw.render({**d, **patch})

    def test_dpr_marks_two_different_kinds_of_evidence(self):
        d = dict(demo("case"), view="audit")
        svg = ET.fromstring(draw.render(d))
        self.assertEqual(svg.get("height"), "175.5pt")
        for name, spans in (("task", ["body of water", "England", "Ireland"]),
                            ("bm25-passage", ["England", "Ireland"]), ("dpr-passage", ["Irish Sea"])):
            self.assertEqual([t.text for t in group(svg, name).findall(".//{*}tspan")], spans)
        for name, row, outcome in zip(("bm25-passage", "dpr-passage"), d["passages"],
                                      ("Answer absent", "Answer present")):
            text = group_text(svg, name)
            for term in (row["method"], row["title"], row["excerpt"], outcome):
                self.assertIn(term, text)
        self.assertIn("Table 7", " ".join(group_text(svg, "task")))
        self.assertIn("Table 5", " ".join(group_text(svg, "rates")))
        bad = dict(d["passages"][0])
        del bad["hit"]
        for patch in ({"passages": [bad, d["passages"][1]]}, {"places": ["Ireland", "England"]},
                      {"water_term": "ocean"}, {"answer": None}, {"passages": [bad, bad]},
                      {"passages": [{**bad, "hit": None}, d["passages"][1]]},
                      {"passages": [{**bad, "hit": 1}, d["passages"][1]]},
                      {"passages": [{**bad, "hit": False, "excerpt": "Irish Sea"}, d["passages"][1]]},
                      {"rates": {**d["rates"], "method": "X"}},
                      {"passages": [d["passages"][0], {**d["passages"][1], "excerpt": "No evidence."}]}):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                draw.render({**d, **patch})

    def test_dpr_uses_verified_spans_in_either_order(self):
        d = dict(demo("case"), view="audit")
        d.update(demo=True, source="Synthetic counterexamples.", task="Which sea?", answer="Irish Sea")
        del d["places"], d["water_term"]
        d["rates"].update(method="BM25", scope="Test", label="Example",
                          top_k=[[1, 0], [3, 50.5], [5, 100]])
        records = [{"title": "Cycling", "excerpt": "Cycle race results", "hit": False},
                   {"title": "Geography", "excerpt": "Waters of the Irish Sea.", "hit": True}]
        for a, b in ((1, 0), (0, 1), (0, 0), (1, 1)):
            annotated = [dict(records[a], method="BM25"), dict(records[b], method="DPR")]
            for order in (annotated, annotated[::-1]):
                svg = ET.fromstring(draw.render({**d, "passages": order}))
                self.assertEqual(group_text(svg, "metric")[0], "BM25 retrieval accuracy")
                self.assertIn("Synthetic example", group_text(svg, "task"))
                self.assertNotIn("Table 7", group_text(svg, "task"))
                self.assertLess(float(group(svg, order[0]["method"].lower()+"-passage").find("{*}text").get("y")),
                                float(group(svg, order[1]["method"].lower()+"-passage").find("{*}text").get("y")))
                for row in order:
                    texts = group_text(svg, row["method"].lower()+"-passage")
                    self.assertIn("Answer present" if row["hit"] else "Answer absent", texts)
                    self.assertIn(row["excerpt"], texts)
                for k, pct in d["rates"]["top_k"]:
                    self.assertIn(f"{pct}%", group_text(svg, f"top-{k}"))

    def test_clip_cosines_align_prompts_vectors_and_scores(self):
        d = dict(demo("I"), view="audit")
        for order in ((0, 1, 2), (1, 2, 0)):
            labels = [d["classes"][j] for j in order]
            texts = [d["texts"][j] for j in order]
            svg = ET.fromstring(draw.render({**d, "classes": labels, "texts": texts}))
            similarity = []
            for j, (label, v) in enumerate(zip(labels, texts), 1):
                prompt = group(svg, f"prompt-{j}")
                self.assertIn(label, prompt.find("{*}text").text)
                tiles = prompt.findall("{*}rect")
                self.assertEqual(len([r for r in tiles if r.get("fill") != "none"]), 8)
                bar = group(svg, f"similarity-{j}").find("{*}rect")
                y = float(bar.get("y")) + float(bar.get("height"))/2
                self.assertTrue(all(float(tile.get("y")) + float(tile.get("height"))/2 == y
                                    for tile in tiles))
                self.assertEqual(float(prompt.find("{*}line").get("y1")), y)
                score = sum(x*t for x, t in zip(d["image"], v)) / (math.hypot(*v)*math.hypot(*d["image"]))
                self.assertEqual(group_text(svg, f"similarity-{j}"), [f"{score:.3f}".replace("-", "−")])
                similarity.append(score)
            best = labels[similarity.index(max(similarity))]
            self.assertEqual(best, "sailboat")
            self.assertIn(best, group_text(svg, "prediction"))

    def test_clip_mixed_signs_follow_a_shared_zero_and_the_top_row(self):
        d = dict(demo("I"), view="audit")
        d.update(image=[1.25]+[0]*7, texts=[[-1]+[0]*7, [0, 1]+[0]*6, [1.25, 1]+[0]*6])
        svg = ET.fromstring(draw.render(d))
        self.assertIn("train", group_text(svg, "prediction"))
        bars = [group(svg, f"similarity-{j}").find("{*}rect") for j in (1, 2, 3)]
        left, zero, right = [(float(b.get("x")), float(b.get("width"))) for b in bars]
        self.assertGreater(left[1], 0)
        self.assertAlmostEqual(left[0]+left[1], zero[0])
        self.assertEqual(zero[1], 0.)
        self.assertEqual(right[0], zero[0])
        self.assertAlmostEqual(right[1]/left[1], 1.25/math.hypot(1.25, 1))
        self.assertIn("1.25", [t.get("data-component") for t in group(svg, "image-features").findall("{*}text")])
        self.assertEqual(group_text(svg, "similarity-1"), ["−1.000"])
        self.assertEqual(group_text(svg, "similarity-2"), ["0.000"])
        self.assertEqual(group_text(svg, "similarity-3"), ["0.781"])

    def test_clip_scores_are_invariant_to_extreme_rescaling(self):
        d = dict(demo("I"), view="audit")
        for size in (1e308, 5e-324):
            d.update(image=[size]*8, texts=[[size]*8, [size, -size]+[0]*6, [-size]*8])
            svg = ET.fromstring(draw.render(d))
            self.assertEqual([group_text(svg, f"similarity-{j}")[0] for j in (1, 2, 3)],
                             ["1.000", "0.000", "−1.000"])

    def test_clip_needs_three_nonzero_embeddings_and_a_clear_winner(self):
        d = demo("I")
        for patch in ({"demo": False}, {"classes": ["cat", "cat", "dog"]},
                      {"image": [0]*8}, {"image": [True]*8}, {"image": [float("inf")]*8},
                      {"texts": d["texts"][:2]}, {"texts": [[1]]*3}, {"texts": [d["image"]]*3}):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                draw.render({**d, **patch})

    def test_case_bars_retain_their_denominator(self):
        d = generic_case()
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

    def test_case_steps_and_explicit_roles(self):
        d = generic_case("trace")
        steps = d["steps"] + ["Return"]
        for n in range(1, 5):
            spec = {**d, "steps": steps[:n]}
            neutral = {key: ["neutral"]*m for key, m in
                       [("choice_roles", 2), ("event_roles", 2), ("evidence_roles", 2), ("step_roles", n)]}
            self.assertEqual(draw.render(spec), draw.render({**spec, **neutral}))
            svg = ET.fromstring(draw.render(spec))
            mechanism = group(svg, "mechanism")
            self.assertEqual(group_text(svg, "mechanism")[1:n+1], steps[:n])
            self.assertEqual(len(mechanism.findall("{*}polygon")), n-1)
            for r in mechanism.findall("{*}rect"):
                self.assertLessEqual(float(r.get("x"))+float(r.get("width")), 468)
        pair = ["positive", "negative"]
        svg = ET.fromstring(draw.render({**d, "choice_roles": pair, "event_roles": pair,
                                        "evidence_roles": pair, "step_roles": pair+["neutral"]}))
        colors = [group(svg, "choice-"+n).find("{*}rect").get("stroke") for n in "12"]
        self.assertNotEqual(*colors)
        self.assertEqual([r.get("stroke") for r in group(svg, "mechanism").findall("{*}rect")][:2],
                         colors)
        self.assertEqual([group(svg, "event-"+n).find("{*}circle").get("stroke") for n in "12"],
                         colors)
        self.assertEqual([el.get("fill") for el in group(svg, "evidence").findall("{*}text")][2::2],
                         colors)
        for key in ("choice_roles", "event_roles", "evidence_roles", "step_roles"):
            for invalid in (["positive"], ["invalid"]*(3 if key == "step_roles" else 2)):
                with self.subTest(key=key, invalid=invalid), self.assertRaises(ValueError):
                    draw.render({**d, key: invalid})
        for invalid in ([], steps*2, "A string"):
            with self.assertRaises(ValueError):
                draw.render({**d, "steps": invalid})

    def test_case_rejects_invalid_counts_and_ambiguous_endings(self):
        d = generic_case()
        for bad in ({"top_k": [[1, 7], [3, 6]]}, {"top_k": [[2, 1], [1, 2]]},
                    {"top_k": [[1, 1], [2, 21]]}, {"population": 19}, {"subset": True}):
            with self.assertRaises(ValueError):
                draw.render({**d, "coverage": {**d["coverage"], **bad}})
        with self.assertRaises(ValueError):
            draw.render({**d, "trace": generic_case("trace")["trace"]})
        with self.assertRaises(ValueError):
            draw.render({**d, "letters": "false"})

    def test_case_percentages_have_a_fixed_scale(self):
        d = dict(demo("case"), view="audit")
        self.assertEqual(d["rates"]["top_k"], [[1, 44.9], [5, 66.8], [20, 78.1], [100, 85.0]])
        for d in (d, generic_case("rates")):
            rows = d["rates"]["top_k"]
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
        d = dict(demo("case"), view="audit")
        invalid = ([[True, 12], [2, 20]], [[1, False], [2, 20]], [[1, -1], [2, 20]],
                   [[1, 12], [1, 16]], [[2, 12], [1, 16]], [[0, 12], [1, 16]],
                   [[1, 12], [1.5, 17]], [[1, 12], [2, 11]], [[1, 12], [2, 100.1]],
                   [[1, 12], [2, float("nan")]], [[1, 12], [2, float("inf")]])
        for rows in invalid:
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                draw.render({**d, "rates": {**d["rates"], "top_k": rows}})
        for case in (d, generic_case("rates")):
            for name in ("coverage", "trace"):
                with self.assertRaises(ValueError):
                    draw.render({**case, name: generic_case(name)[name]})
        del d["rates"]
        with self.assertRaises(ValueError):
            draw.render(d)

    def test_trace_order_and_optional_decoration(self):
        d = generic_case("trace")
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
        d = dict(demo("I-compact"), view="audit")
        self.assertEqual(d["operator"], "attention")
        for i in range(3):
            svg = ET.fromstring(draw.render({**d, "focus": i}))
            q = d["Q"][i]
            scores = [(q[0]*k[0] + q[1]*k[1]) / math.sqrt(2) for k in d["K"]]
            denom = sum(map(math.exp, scores))
            weights = [math.exp(s) / denom for s in scores]
            self.assertEqual(group_text(svg, "query")[0], d["tokens"][i])
            self.assertEqual(group_text(svg, "scaled-scores")[1:],
                             [f"{s:.3f}".replace("-", "−") for s in scores])
            self.assertEqual(group_text(svg, f"row-{i+1}"), [f"{w:.3f}" for w in weights])
            frame = group(svg, "selected-row").find("{*}rect")
            top, height = float(frame.get("y")), float(frame.get("height"))
            for j in range(3):
                for tile in group(svg, f"row-{j+1}").findall("{*}rect"):
                    center = float(tile.get("y")) + float(tile.get("height"))/2
                    self.assertEqual(top < center < top+height, j == i)
            for j, w in enumerate(weights):
                key = group_text(svg, f"key-{j+1}")
                self.assertEqual(key[0], d["tokens"][j])
                self.assertEqual(key[-1], str(d["K"][j]).replace("-", "−"))
            # Lines preceding softmax indicate data flow, not the resulting weights.
            widths = {group(svg, f"key-{j}").find("{*}path").get("stroke-width") for j in (1, 2, 3)}
            self.assertEqual(len(widths), 1)
            out = [sum(w*r[j] for w, r in zip(weights, d["V"])) for j in (0, 1)]
            self.assertEqual(group_text(svg, "context-vectors")[-1],
                             f"[{out[0]:.3f}, {out[1]:.3f}]".replace("-", "−"))
        d["V"][1][1] = 2
        svg = ET.fromstring(draw.render(d))
        self.assertIn("[0.926, 0.454]", group_text(svg, "context-vectors"))
        d["Q"] = [[0, 0]]*3
        svg = ET.fromstring(draw.render(d))
        self.assertIn("[0.667, 1.000]", group_text(svg, "context-vectors"))

    def test_attention_focus_does_not_change_cell_scale(self):
        d = demo("I-compact")
        for constant in (False, True):
            if constant:
                d["Q"] = [[0, 0]]*3
            scales = []
            for i in range(3):
                svg = ET.fromstring(draw.render({**d, "focus": i}))
                colors = [tile.get("fill") for row in (1, 2, 3)
                          for tile in group(svg, f"row-{row}").findall("{*}rect")]
                self.assertEqual(len(colors), 9)
                if constant:
                    self.assertEqual(len(set(colors)), 1)
                    emphasis = [group(svg, f"value-{j}").find("{*}text").get("font-weight")
                                for j in (1, 2, 3)]
                    self.assertEqual(emphasis, ["normal"]*3)
                else:
                    self.assertGreater(len(set(colors)), 1)
                scales.append(colors)
            self.assertEqual(scales, [scales[0]]*3)

    def test_attention_handles_cancelling_values_and_negative_components(self):
        d = dict(demo("I-compact"), view="audit")
        d.update(Q=[[0, 0]]*3, V=[[-3, 1], [1, -3], [2, 2]])
        svg = ET.fromstring(draw.render(d))
        self.assertIn("[0.000, 0.000]", group_text(svg, "context-vectors"))
        points = [[p.get("cx"), p.get("cy")] for p in group(svg, "context-vectors").findall("{*}circle")]
        self.assertEqual(points[0], points[-1])
        dx, dy = [], []
        for j in (1, 2, 3):
            pt = group(svg, f"value-{j}").find("{*}polygon").get("points").split()[0]
            x, y = map(float, pt.split(","))
            self.assertTrue(0 <= x <= 972 and 0 <= y <= 230)
            dx.append(x)
            dy.append(y)
        self.assertAlmostEqual((dx[1]-dx[0])*3, dy[1]-dy[0], places=3)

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
