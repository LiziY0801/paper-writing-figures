"""Offline citation checks using a synthetic bilingual manuscript."""
import csv
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills" / "paper-writing"
SCRIPT = SKILL / "scripts" / "citation_check.py"
HEADER = (SKILL / "assets" / "sources.csv").read_text("utf-8").strip().split(",")
ENTRY = r"""@article{sample,
   title = {A {Test}, in Two Parts},
   author = "Person, A. and Reader, B.",
   journal = {Synthetic Journal},
   year = 2024
}"""


class CitationCheck(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.en, self.zh = self.root / "English", self.root / "中文"
        self.en.mkdir()
        self.zh.mkdir()
        self.bib = self.root / "refs.bib"
        self.csv = self.root / "sources.csv"
        self.bib.write_text(ENTRY, encoding="utf-8")
        self.row = dict(
            id="R1",
            bibtex_key="sample",
            title="A Test, in Two Parts",
            authors="Person, A. and Reader, B.",
            year=2024,
            venue="Synthetic Journal",
            url="https://example.org/test",
            version="v1",
            page_or_section="§2",
            supported_claim="Illustration",
            verification_status="verified",
        )
        self.sources(self.row)

    def sources(self, *rows):
        with self.csv.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=HEADER)
            writer.writeheader()
            writer.writerows(rows)

    def check(self, expected, en, zh=None):
        (self.en / "main.tex").write_text(en, encoding="utf-8")
        args = ["--sources", self.csv, "--bib", self.bib, "--tex", self.en]
        if zh is not None:
            (self.zh / "main.tex").write_text(zh, encoding="utf-8")
            args.extend(["--other-tex", self.zh])
        before = {f: f.read_bytes() for f in self.root.rglob("*") if f.is_file()}
        run = subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True)
        self.assertEqual(run.returncode, expected, run.stdout + run.stderr)
        self.assertEqual(before, {f: f.read_bytes() for f in self.root.rglob("*") if f.is_file()})
        return json.loads(run.stdout)

    def test_no_citations(self):
        self.sources()
        self.bib.write_text("% no entries yet\n", encoding="utf-8")
        self.assertEqual(self.check(0, "", "")["cited_keys"], 0)

    def test_scan_ignores_linked_directories_and_cycles(self):
        other = self.root / "other"
        other.mkdir()
        (other / "other.tex").write_text(r"\cite{unrelated}", encoding="utf8")
        sections = self.en / "sections"
        sections.mkdir()
        (sections / "active.tex").write_text(r"\cite{sample}", encoding="utf8")
        for name, dest in [("external", other), ("cycle", self.en)]:
            link = sections / name
            if sys.platform == "win32":
                import _winapi

                _winapi.CreateJunction(str(dest), str(link))
                self.addCleanup(link.rmdir)
            else:
                link.symlink_to(dest, target_is_directory=True)
                self.addCleanup(link.unlink)
        # Avoid rglob() in the test helper itself when a junction points back to the root.
        run = subprocess.run(
            [sys.executable, SCRIPT, "--sources", self.csv, "--bib", self.bib, "--tex", self.en],
            capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertEqual(json.loads(run.stdout)["cited_keys"], 1)

    def test_escaped_percent_notes_and_examples(self):
        data = self.check(
            0,
            r"""\verb|\cite{literal}| % \cite{commented}
\begin{verbatim}
\cite{hidden}
\end{verbatim}
30\% \citep*[see][p.~5]{
 sample} \\% \cite{ignored}
\end{document}
\cite{tail}""",
            r"\textcite{sample}",
        )
        self.assertEqual(data["cited_keys"], 1)
        self.assertEqual(data["issues"], [])

    def test_missing_and_unsupported(self):
        data = self.check(1, "Text.\n" + r"\cite{sample, missing}\nocite{*}", r"\Citet{sample}")
        codes = {item["issue"] for item in data["issues"]}
        self.assertEqual(codes, {"only-in-tex", "missing-bib", "missing-source", "inspect-citation"})
        self.assertTrue(all(item["location"].endswith("main.tex:2") for item in data["issues"]))

    def test_unverified_and_conflicting_records(self):
        self.sources(
            dict(self.row, year=2023, verification_status="candidate", supported_claim=""),
            dict(self.row, id="R2", bibtex_key="b"),
            self.row,
        )
        self.bib.write_text(ENTRY + "\n" + ENTRY, encoding="utf-8")
        issues = self.check(1, "", r"\cite{sample}")["issues"]
        self.assertEqual(
            {item["issue"] for item in issues},
            {
                "only-in-other-tex",
                "unverified",
                "metadata-difference",
                "missing-evidence",
                "duplicate-bib-key",
                "duplicate-id",
                "duplicate-source-key",
            },
        )
        self.assertEqual(
            {item["field"] for item in issues if "field" in item}, {"year", "supported_claim"}
        )

    def test_bibtex_string_macro_requires_review(self):
        self.bib.write_text(
            '@string{jour = "Synthetic Journal"}\n' + ENTRY.replace("{Synthetic Journal}", "jour"),
            encoding="utf-8",
        )
        issues = self.check(1, r"\cite{sample}")["issues"]
        self.assertEqual([(i["issue"], i["field"]) for i in issues], [("inspect-metadata", "venue")])

    def test_bad_inputs(self):
        self.bib.write_text("@article{sample,\n title = {x}", encoding="utf-8")
        self.assertIn("Unterminated", self.check(2, r"\cite{sample}")["error"])
        self.csv.write_text("id,id\nR1,R2", encoding="utf8")
        self.assertIn("sources.csv", self.check(2, "")["error"])
