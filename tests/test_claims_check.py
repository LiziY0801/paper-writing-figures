"""Synthetic results and TeX for the read-only change audit."""

import csv
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills" / "paper-writing"
SCRIPT = SKILL / "scripts" / "claims_check.py"
HEADER = (SKILL / "assets/claims.csv").read_text(encoding="utf-8-sig").strip().split(",")
ROW = dict(zip(HEADER, [
    "C01", "RQ1", "Top hit", "%", "held out", "base", "expanded", "50",
    "68.0%", "[67.2,70.4]", "fixed budget", "run.csv", "row 2", "verified",
]))


def snapshot(path, *rows):
    with path.open("w", encoding="utf-8-sig", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=HEADER)
        writer.writeheader()
        writer.writerows(rows)


class ClaimsCheck(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        base = Path(folder.name)
        self.project = base / "工程"
        (self.project / "project").mkdir(parents=True)
        self.old = self.project / "project/old.csv"
        self.new = self.project / "project/claims.csv"
        self.en = self.project / "English/sections/abstract.tex"
        self.zh = self.project / "Chinese/sections/results.tex"
        for file in (self.en, self.zh):
            file.parent.mkdir(parents=True)
            file.write_text("", encoding="utf-8")
        (base / "other.tex").write_text("68", encoding="utf-8")
        snapshot(self.old, ROW)
        snapshot(self.new, ROW)

    def audit(self, code):
        run = subprocess.run([sys.executable, str(SCRIPT), str(self.old), str(self.new), str(self.project)],
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, code, run.stderr + run.stdout)
        data = json.loads(run.stdout)
        self.assertEqual(data["status"], ("clean", "review", "error")[code])
        return data

    def test_old_abstract_and_corrected_table(self):
        snapshot(self.new, dict(ROW, estimate="72.0%", uncertainty="[69,74]"))
        self.en.write_text("Old rate 68\\%. % claim:C01\nNo change here. % 68\n", encoding="utf-8")
        self.zh.write_text(
            "方法 & 72\\% \\\\% claim:C01\n\\caption{区间上界为70.4。}\n% claim:C01\n",
            encoding="utf-8",
        )
        before = {p: p.read_bytes() for p in self.project.rglob("*") if p.is_file()}
        result = self.audit(1)
        self.assertEqual(result["tex_files"], 2)
        item, = result["changes"]
        self.assertEqual(set(item["fields"]), {"estimate", "uncertainty"})
        self.assertEqual(item["protocol_changed"], [])
        self.assertCountEqual(item["tagged"], ["English/sections/abstract.tex:1",
                                                "Chinese/sections/results.tex:1", "Chinese/sections/results.tex:3"])
        self.assertCountEqual([(p["value"], p["at"]) for p in item["candidates"]],
                              [("68", "English/sections/abstract.tex:1"), ("70.4", "Chinese/sections/results.tex:2")])
        self.assertEqual(before, {p: p.read_bytes() for p in self.project.rglob("*") if p.is_file()})

    def test_number_boundaries_and_shared_values(self):
        other = dict(ROW, id="C010", estimate="68")
        snapshot(self.old, ROW, other)
        snapshot(self.new, other, dict(ROW, estimate="72"))
        self.en.write_text(
            "168 68.02 3.68 −68 -68 68e-1 v68 68B 68,000 68{,}000  % claim:C010\n"
            "68.00\\% % claim:C01\n", encoding="utf-8")
        change, = self.audit(1)["changes"]
        self.assertEqual(change["tagged"], ["English/sections/abstract.tex:2"])
        hit, = change["candidates"]
        self.assertEqual((hit["value"], hit["shared_with"]), ("68.00", ["C010"]))

    def test_protocol_change_and_missing_evidence(self):
        snapshot(self.new, dict(ROW, denominator="", baseline="tuned", split="test", status="pending"))
        self.en.write_text("68.0", encoding="utf-8")
        report = self.audit(1)
        self.assertCountEqual(report["changes"][0]["protocol_changed"], ["denominator", "baseline", "split"])
        self.assertEqual(report["changes"][0]["candidates"][0]["value"], "68.0")
        issue, = report["issues"]
        self.assertEqual((issue["version"], issue["missing"], issue["status"]), ("new", ["denominator"], "pending"))

    def test_renamed_id_and_dangling_tag(self):
        snapshot(self.new, dict(ROW, id="C02"))
        self.zh.write_text("% claim:C01 claim:C02 claim:C03", encoding="utf-8")
        result = self.audit(1)
        self.assertEqual([r["change"] for r in result["changes"]], ["removed", "added"])
        self.assertTrue(all(r["tagged"] for r in result["changes"]))
        self.assertEqual(result["issues"][0]["id"], "C03")

    def test_clean_and_empty(self):
        self.assertEqual(self.audit(0)["changes"], [])
        snapshot(self.new)
        snapshot(self.old)
        self.en.unlink()
        self.zh.unlink()
        self.assertEqual({r["issue"] for r in self.audit(1)["issues"]}, {"no_tex_files", "no_claims"})

    def test_invalid_ids_and_schema(self):
        for key in ("", "C01", "a b"):
            snapshot(self.new, ROW, dict(ROW, id=key))
            self.audit(2)
        self.old.write_text("id,estimate\nC02,10\n", encoding="utf-8")
        self.audit(2)


if __name__ == "__main__":
    unittest.main()
