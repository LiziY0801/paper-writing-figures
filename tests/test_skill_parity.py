"""Keep the standalone and combined writing skills self-contained and in sync."""

import re
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1] / "skills"
SKILLS = (ROOT / "paper-writing", ROOT / "paper-writing-figures")
SHARED = (
    "scripts/project.py",
    "scripts/claims_check.py",
    "scripts/citation_check.py",
    "scripts/preflight.py",
    "references/project.md",
    "references/results-update.md",
    "references/citation-check.md",
    "references/preflight.md",
    "references/review.md",
    "assets/claims.csv",
    "assets/sources.csv",
    "assets/terms.csv",
)


class SkillParity(unittest.TestCase):
    def test_shared_resources_match(self):
        for relative in SHARED:
            with self.subTest(resource=relative):
                # read_text normalizes LF and CRLF across platforms.
                standalone, combined = (
                    (skill / relative).read_text(encoding="utf-8-sig") for skill in SKILLS
                )
                self.assertEqual(standalone, combined)

    def test_skill_local_links_resolve(self):
        for skill in SKILLS:
            document = (skill / "SKILL.md").read_text(encoding="utf-8-sig")
            targets = set()
            for link in re.findall(r"\]\(([^)]+)\)", document):
                url = urlsplit(link.strip())
                if url.scheme or url.netloc or not url.path:
                    continue
                targets.add(unquote(url.path))
            self.assertTrue(targets, f"No local links in {skill.name}/SKILL.md")
            for relative in sorted(targets):
                with self.subTest(skill=skill.name, link=relative):
                    target = (skill / relative).resolve()
                    self.assertTrue(target.is_relative_to(skill.resolve()), f"Outside skill: {target}")
                    self.assertTrue(target.exists(), f"Missing link target: {target}")


if __name__ == "__main__":
    unittest.main()
