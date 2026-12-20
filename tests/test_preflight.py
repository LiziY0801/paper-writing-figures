"""Smoke tests for the public preflight CLI, including stale and partial artifacts."""
from contextlib import redirect_stdout, redirect_stderr
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "paper-writing" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import preflight


class Preflight(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for lang in ("English", "Chinese"):
            self.write(lang + "/main.tex", r"\input{sections/one}")
            self.write(lang + "/sections/one.tex", r"""
                \label{fig:one}\Cref{fig:one} \citep[see][p. 3]{ref1, ref2}
                % \label{ignore}
                \verb|\cite{void}| \begin{verbatim}\label{void}\end{verbatim}
            """)

    def write(self, path, data):
        p = self.root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(data, encoding="utf8")
        return p

    def run_cli(self, *args, code=1):
        stream = io.StringIO()
        with redirect_stdout(stream):
            self.assertEqual(preflight.main([str(self.root), "--json", *args]), code)
        return json.loads(stream.getvalue())

    def test_literal_keys_and_language_drift(self):
        report = self.run_cli("--source-only", code=0)
        self.assertEqual(report["checks"]["zh"]["citations"], 2)
        self.assertEqual(report["checks"]["zh"]["labels"], 1)
        self.assertIn("skipped", report["checks"]["zh"]["pdf"])
        self.write("Chinese/sections/one.tex", r"""
          20\% \label{fig:one}\label{fig:one}\eqref{eq:missing}
          \cite{ref1} \input{sections/absent}
        """)
        problems = "\n".join(self.run_cli("--source-only")["issues"])
        for key in ("duplicate label", "no literal reference", "unresolved reference", "missing source",
                    "citations only in en: ref2", "refs only in en: fig:one", "refs only in zh: eq:missing"):
            self.assertIn(key, problems)

    def test_ignore_dormant_text_only_after_real_document_end(self):
        self.write("English/main.tex", r"""
            % \end{document}
            \verb|\end{document}|
            \input{sections/one}
            \end{document}
            \author{Example}\input{discarded}\ref{removed}\cite{old}
        """)
        result = self.run_cli("--source-only", "--anonymous", code=0)
        self.assertEqual(result["checks"]["en"]["citations"], 2)

    def test_custom_entries_and_identity_hints(self):
        self.write("project/entries.json", '{"English":"英/a.tex","Chinese":"中/b.tex"}')
        self.write("英/a.tex", r"\author{Example}\url{https://github.com/author/project}")
        self.write("中/b.tex", r"\author{匿名作者}")
        self.run_cli("--source-only", code=0)
        found = self.run_cli("--anonymous", "--source-only")["issues"]
        self.assertEqual(len(found), 2)
        self.assertNotIn("Example", str(found))
        self.run_cli("--source-only", "--en", "English/main.tex", "--zh", "Chinese/main.tex", code=0)

    def test_log_findings_and_skips(self):
        log = self.write("output/paper.log", r"""LaTeX Warning: Citation 'x' undefined.
LaTeX Warning: Reference 'whatever' undefined on input line 111.
Missing character: There is no 文
Overfull \hbox (1pt too wide)
! Undefined control sequence.
""")
        os.utime(log, (100, 100))
        report = self.run_cli("--en-log", "output/paper.log")
        messages = "\n".join(report["issues"])
        for n in range(1, 6):
            self.assertIn(f"output/paper.log:{n} ", messages)
        for message in ("older than TeX", "cannot confirm compilation", "pdf unchecked", "log unchecked"):
            self.assertIn(message, messages)

    def test_no_pdf_dependency_and_project_limits(self):
        self.write("English/main.pdf", "placeholder")
        with patch.dict(sys.modules, {"pymupdf": None}):
            self.assertEqual(self.run_cli()["checks"]["en"]["pdf"], "skipped")
        for args in (("--en", "../x.tex"), ("--zh", "English/main.tex"), ("--source-only", "--max-pages", "1")):
            with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
                preflight.main([str(self.root), *args])
            self.assertEqual(error.exception.code, 2)
        self.write("English/main.tex", r"\input{../../outside}")
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
            preflight.main([str(self.root)])
        self.assertEqual(error.exception.code, 2)

    @unittest.skipUnless(importlib.util.find_spec("pymupdf"), "PDF checks need PyMuPDF")
    def test_pdf_metadata_contact_and_total_page_count(self):
        import pymupdf

        for lang in ("English", "Chinese"):
            self.write(lang + "/main.log", "Output written on main.xdv (2 pages).")
            with pymupdf.open() as doc:
                doc.new_page().insert_text((20, 20), "Contact author@example.org")
                doc.new_page().insert_text((20, 20), "References")
                doc.set_metadata({"author": "Example"})
                doc.save(self.root / lang / "main.pdf")
        self.run_cli("--max-pages", "2", code=0)
        issues = self.run_cli("--max-pages", "1", "--anonymous")["issues"]
        self.assertEqual(sum("pages exceed" in msg for msg in issues), 1)
        self.assertEqual(sum("review PDF author" in msg for msg in issues), 2)
        self.assertEqual(sum("review contact" in msg for msg in issues), 2)
        self.assertNotIn("author@example.org", str(issues))


if __name__ == "__main__":
    unittest.main()
