"""Regression tests for non-destructive project creation and project-scoped handoff."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/paper-writing/scripts/project.py"


class ProjectTest(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.parent = Path(work.name)

    def cli(self, *argv, fail=False):
        tool = subprocess.run([sys.executable, "-X", "utf8", str(SCRIPT), *argv],
                              capture_output=True, encoding="utf-8")
        self.assertEqual(tool.returncode, 2 if fail else 0, tool.stderr)
        return tool.stdout

    def test_sources_and_repeated_init(self):
        p = self.parent / "任务 1"
        self.cli("init", p, "--title", "A&B_#50%")
        self.assertIn(r"A\&B\_\#50\%", (p / "English/main.tex").read_text("utf8"))
        self.assertTrue((p / "References/references.bib").is_file())
        self.assertEqual(len(list((p / "English/sections").glob("*.tex"))), 8)
        for section in (p / "Chinese/sections").glob("*.tex"):
            self.assertTrue((p / "English/sections" / section.name).is_file())
            self.assertIn("sections/" + section.stem, (p / "Chinese/main.tex").read_text("utf8"))
        self.cli("init", p, fail=True)

    def test_track_custom_entries_without_replacing_sources(self):
        p = self.parent
        for lang in ("en", "zh"):
            (p / (lang + ".tex")).write_bytes(b"keep author edits")
        self.cli("track", p, "--en", "en.tex", "--zh", "zh.tex")
        self.assertEqual((p / "en.tex").read_bytes(), b"keep author edits")
        self.assertIn("zh.tex", self.cli("resume", p))
        self.cli("track", p, "--en", "en.tex", "--zh", "zh.tex", fail=True)

    def test_portable_manifest_and_duplicate_entry_on_resume(self):
        p = self.parent
        for lang in ("en", "zh"):
            (p / lang).mkdir()
            (p / lang / "main.tex").write_bytes(b"sample")
        self.cli("track", p, "--en", "./" + str(Path("en/main.tex")), "--zh", str(Path("zh/main.tex")))
        manifest = p / "project/entries.json"
        self.assertEqual(json.loads(manifest.read_text("utf8")),
                         {"English": "en/main.tex", "Chinese": "zh/main.tex"})
        manifest.write_text('{"English":"en/main.tex","Chinese":"zh/../en/main.tex"}', encoding="utf8")
        self.cli("resume", p, fail=True)

    def test_handoff_is_scoped_and_append_only(self):
        a, b = self.parent / "A", self.parent / "B"
        for d in (a, b):
            self.cli("init", d)
        for state in ("preview", "compiled"):
            self.cli("record", a, "--done", "only here", "--next", "续写", "--sync", state)
        self.assertEqual(self.cli("resume", a).count("only here"), 2)
        self.assertNotIn("only here", self.cli("resume", b))
        self.cli("track", b, "--en", "../A/English/main.tex", fail=True)
        (b / "project/entries.json").write_text(
            '{"English":"../A/English/main.tex","Chinese":"Chinese/main.tex"}', encoding="utf-8")
        self.cli("resume", b, fail=True)
