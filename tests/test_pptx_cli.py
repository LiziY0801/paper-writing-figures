"""Check the export CLI and the optional local JavaScript builder."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

SKILL = Path(__file__).resolve().parents[1] / "skills/paper-writing-figures"
SCRIPT = SKILL / "scripts/method_pptx.py"
STEM = SKILL / "assets/method/clip-training"


class PowerPointCli(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.here = Path(tmp.name)
        self.dst = self.here / "图 1.pptx"

    def call(self, code, *args):
        run = subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=self.here,
            capture_output=True,
            encoding="utf8",
            errors="replace",
            timeout=100,
            env=dict(os.environ, PYTHONUTF8="1"),
        )
        self.assertEqual(run.returncode, code, run.stdout + run.stderr)
        return run.stdout if code == 0 else run.stderr

    def test_refuse_replacement_and_colliding_paths(self):
        self.dst.write_bytes(b"keep")
        self.assertIn("Output exists", self.call(2, STEM.with_suffix(".json"), self.dst))
        self.assertIn("replace an input", self.call(2, self.dst, self.dst, "--force"))
        alias = self.here / "source.svg"
        os.link(self.dst, alias)
        self.assertIn("replace an input", self.call(2, alias, self.dst, "--force"))
        self.assertEqual(self.dst.read_bytes(), b"keep")

    def test_graph_mismatch_and_duplicate_keys(self):
        self.dst.write_bytes(b"keep")
        graph = self.here / "wrong.json"
        data = json.loads(STEM.with_suffix(".json").read_text(encoding="utf8"))
        data["graph"]["training"][0][1] = "auxiliary"
        graph.write_text(json.dumps(data), encoding="utf8")
        self.assertIn(
            "Missing or duplicate module",
            self.call(2, STEM.with_suffix(".svg"), self.dst, "--spec", graph, "--force"),
        )
        graph.write_text('{"graph": {}, "graph": {}}', encoding="utf8")
        self.assertIn("Duplicate key", self.call(2, graph, self.dst, "--force"))
        self.assertEqual(self.dst.read_bytes(), b"keep")

    @unittest.skipUnless(os.environ.get("RUN_PPTX_EXPORT") == "1", "Enable when Artifact Tool is available")
    def test_real_exports_and_failed_replacement(self):
        expected = dict(groups=17, arrows=14, labels=28)
        self.assertEqual(json.loads(self.call(0, STEM.with_suffix(".json"), self.dst)), expected)
        keep = self.here / "keep.pptx"
        os.link(self.dst, keep)
        saved = self.dst.read_bytes()
        self.assertEqual(
            json.loads(
                self.call(
                    0, STEM.with_suffix(".svg"), self.dst, "--spec", STEM.with_suffix(".json"), "--force"
                )
            ),
            expected,
        )
        self.assertEqual(keep.read_bytes(), saved)
        self.assertFalse(keep.samefile(self.dst))
        with ZipFile(self.dst) as z:
            self.assertIsNone(z.testzip())
        self.assertEqual(set(self.here.iterdir()), {keep, self.dst})

    @unittest.skipUnless(os.environ.get("RUN_PPTX_EXPORT") == "1", "Enable when Artifact Tool is available")
    def test_vertical_chinese(self):
        source = self.here / "竖向箭头.svg"
        source.write_text(
            """<svg viewBox="0 0 190 200">
        <g id="top"><text x="70" y="35" font-size="16">输入</text></g>
        <g id="bottom"><text x="110" y="175" font-size="16">输出</text></g>
        <g id="wire"><polyline points="70,50 70,90 110,90 110,150" stroke="#123456"
        data-source="top" data-target="bottom" data-arrow="end"/></g></svg>""",
            encoding="utf8",
        )
        self.assertEqual(json.loads(self.call(0, source, self.dst)), dict(groups=2, arrows=1, labels=2))
        with ZipFile(self.dst) as z:
            slide = z.read("ppt/slides/slide1.xml").decode("utf8")
            self.assertIn("输入", slide)
            self.assertIn("输出", slide)
            self.assertIn('rot="5400000"', slide)
            self.assertIn('fmla="val 40000"', slide)
