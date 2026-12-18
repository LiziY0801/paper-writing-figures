"""Regression tests for the paired binary summary and the public CLI."""

import importlib.util
import io
import json
import subprocess
import sys
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "paper-writing-figures"
SCRIPT = SKILL / "scripts" / "paired_outcomes.py"
SPEC = importlib.util.spec_from_file_location("paired_outcomes", SCRIPT)
paired = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(paired)
HEADER = "unit,seed,baseline,method\n"


class PairedSummaryTests(unittest.TestCase):
    def test_cli_example(self):
        run = subprocess.run(
            [sys.executable, str(SCRIPT), "assets/paired-demo.csv"],
            cwd=SKILL, capture_output=True, text=True, check=True
        )
        data = json.loads(run.stdout)
        self.assertEqual((data["units"], data["seeds_per_unit"], data["strata"]), (12, 2, 2))
        self.assertNotIn("q01", run.stdout)
        self.assertNotIn("books", run.stdout)
        self.assertEqual(data["outcome_counts"], {
            "both_succeed": 12, "both_fail": 4, "recovered": 6, "lost": 2,
        })
        self.assertEqual(data["mean_counts_per_seed"]["recovered"], 3.0)
        self.assertAlmostEqual(data["first_attempt_success_pct"]["baseline"], 1400 / 24)
        self.assertEqual(data["first_attempt_success_pct"]["method"], 75)
        self.assertAlmostEqual(data["method_minus_baseline_pp"], 400 / 24)
        lo, hi = data["bootstrap"]["ci_pp"]
        self.assertLess(lo, 0)
        self.assertGreater(hi, data["method_minus_baseline_pp"])

    def test_unit_is_sampled_with_all_seeds(self):
        rows = ["a,1,0,1", "a,2,1,0", "b,1,1,0", "b,2,0,1"]
        result = paired.summarize(io.StringIO(HEADER + "\n".join(rows)), 250)
        self.assertEqual(result["bootstrap"]["ci_pp"], [0.0, 0.0])
        self.assertTrue(result["bootstrap"]["constant_draws"])

    def test_stratum_size_is_fixed_and_weight_is_per_unit(self):
        csv_text = "unit,seed,baseline,method,stratum\na,s,1,0,L\nb,s,1,0,L\nc,s,0,1,R\n"
        result = paired.summarize(io.StringIO(csv_text), 250)
        self.assertEqual(result["bootstrap"]["singleton_strata"], 1)
        self.assertAlmostEqual(result["method_minus_baseline_pp"], -100 / 3)
        self.assertEqual(result["bootstrap"]["ci_pp"], [-100 / 3, -100 / 3])

    def test_reproducible_across_row_orders(self):
        rows = ["y,p,0,0", "x,p,1,0", "z,p,0,1"]
        a = paired.summarize(io.StringIO(HEADER + "\n".join(rows)), 41, 15)
        b = paired.summarize(io.StringIO(HEADER + "\n".join(reversed(rows))), 41, 15)
        self.assertEqual(a, b)
        self.assertAlmostEqual(paired.percentile([0, 5, 10], 0.025), 0.25)

    def test_input_errors(self):
        for invalid in [
            "", HEADER, "seed,baseline,method\nx,0,1",
            "unit,unit,baseline,method\nu,1,0,1",
            HEADER+"u,1,0,1\nu,1,0,1", HEADER+"u,1,0,1\nv,2,0,1",
            HEADER+"u,1,0,1\nu,2,0,1\nv,1,0,1",
            HEADER+"u,1,0, ", HEADER+" ,1,0,0", HEADER+"u,1,0", HEADER+"u,1,0,2",
            HEADER+"u,1,0,1,x", "unit,seed,baseline,method,stratum\nu,1,0,1,x\nu,2,1,1,y",
        ]:
            with self.subTest(text=invalid), self.assertRaises(ValueError):
                paired.summarize(io.StringIO(invalid), 5)
        with self.assertRaises(ValueError):
            paired.summarize(io.StringIO(HEADER+"u,1,0,0"), 1)

    def test_cli_error_json_does_not_echo_path(self):
        run = subprocess.run(
            [sys.executable, str(SCRIPT), "unavailable-private-file.csv"],
            cwd=SKILL, capture_output=True, text=True
        )
        self.assertEqual(run.returncode, 2)
        self.assertIn("error", json.loads(run.stdout))
        self.assertNotIn("private", run.stdout + run.stderr)


if __name__ == "__main__":
    unittest.main()
