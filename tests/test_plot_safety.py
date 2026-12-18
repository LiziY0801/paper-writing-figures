"""Statistical graphics regression tests using only synthetic input."""
from importlib.util import find_spec
import json
from pathlib import Path
import sys
import unittest
from xml.etree import ElementTree as ET

SKILL = Path(__file__).resolve().parents[1] / "skills" / "paper-writing-figures"
sys.path.insert(0, str(SKILL / "scripts"))
import plots


def example(operator="rate-pair"):
    path = SKILL / "assets" / "plots" / (operator + ".json")
    return dict(json.loads(path.read_text("utf8")), width_pt=218.27)


def rendered(spec, view):
    root = ET.fromstring(plots.plot(dict(spec, view=view)))
    return root, [n.text for n in root.findall(".//{*}text")]


class Endpoints(unittest.TestCase):
    def test_integer_ratios_preserve_the_boundaries(self):
        for k, n, expected in [(0, 0, "N/A"), (0, 1, "0.00%"), (1, 1, "100%"),
                               (1, 10000, "0.01%"), (9999, 10000, "99.99%"),
                               (1, 10001, "<0.01%"), (10000, 10001, ">99.99%"),
                               (2, 50010, "<0.01%"), (40000, 40001, ">99.99%"),
                               (2**60-1, 2**60, ">99.99%"), (1, 32, "3.13%")]:
            with self.subTest(k=k, n=n):
                self.assertEqual(plots._percent(k, n), expected)


@unittest.skipUnless(find_spec("matplotlib"), "optional Matplotlib plots")
class PlotSafety(unittest.TestCase):
    def test_single_empty_zero_rare_and_almost_full(self):
        d = example("rate")
        d.update(partition=False, rows=[dict(label="Empty", n=0, count=0),
                                        dict(label="None", n=30000, count=0),
                                        dict(label="Rare", n=30000, count=1),
                                        dict(label="Most", n=30000, count=29999)])
        for view, zero in [("paper", "0%"), ("audit", "0.00%")]:
            root, labels = rendered(d, view)
            self.assertEqual(root.get("width"), "218.27pt")
            for mark in ("N/A", zero, "<0.01%", ">99.99%"):
                self.assertIn(mark, labels)

    def test_subtotal_cannot_round_to_an_endpoint(self):
        for counts, expected in [((50008, 1, 1), "<0.01%"), ((1, 20000, 20000), ">99.99%")]:
            d = example()
            n = sum(counts)
            for row, k in zip(d["breakdown"], counts):
                row.update(n=n, count=k)
            d["rows"] = [dict(label="A", count=n, n=2*n)]
            for view in ("paper", "audit"):
                root, labels = rendered(d, view)
                self.assertGreaterEqual(labels.count(expected), 3 if expected.startswith("<") else 1)
                self.assertEqual(root.get("width"), "218.27pt")

    def test_trials_can_split_without_changing_outcome_categories(self):
        d = example()
        d["rows"][:1] = [dict(label="1", n=80, count=11), dict(label="2–3", n=80, count=13)]
        for view in ("paper", "audit"):
            root, labels = rendered(d, view)
            self.assertIn("2–3", labels)
            self.assertIn("70%" if view == "paper" else "70.00%", labels)
        d["rows"][0]["count"] += 1
        with self.assertRaisesRegex(ValueError, "denominator"):
            plots.pair_rows(d)

    def test_right_labels_get_their_own_space(self):
        d = example()
        name = "Parsing failure"
        d["breakdown"][1]["label"] = d["subtotal"]["members"][0] = name
        for view in ("paper", "audit"):
            root, labels = rendered(d, view)
            self.assertIn(name, labels)
            self.assertIn("70%" if view == "paper" else "70.00%", labels)
        panels, _ = plots._paper_layout(d, plots.pair_rows(d), d["width_pt"])
        left, right = panels
        self.assertTrue(left.width < right.x or left.height < right.y)
        d["breakdown"][1]["label"] = d["subtotal"]["members"][0] = "Parsing failure " * 12 + "end"
        for view in ("paper", "audit"):
            with self.assertRaisesRegex(ValueError, "width_pt"):
                rendered(d, view)
