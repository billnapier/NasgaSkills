"""Structural and safety checks for the NASGA skill collection."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = [
    "athlete-id-lookup",
    "games-nearby",
    "games-by-state",
    "athlete-period-bests",
    "athlete-scouting",
    "mock-games",
]


class SkillCollectionTests(unittest.TestCase):
    def test_expected_skill_files_and_frontmatter(self):
        for slug in SKILLS:
            with self.subTest(skill=slug):
                path = ROOT / slug / "SKILL.md"
                self.assertTrue(path.is_file())
                content = path.read_text(encoding="utf-8")
                self.assertTrue(content.startswith("---\n"))
                match = re.search(r"\n---\n", content[4:])
                self.assertIsNotNone(match)
                frontmatter = content[4 : match.start() + 4]
                self.assertIn(f"name: {slug}\n", frontmatter)
                description = re.search(r"^description: (.+)$", frontmatter, re.M)
                self.assertIsNotNone(description)
                self.assertLessEqual(len(description.group(1)), 60)
                self.assertTrue(description.group(1).endswith("."))
                for field in ("version:", "author:", "license:", "platforms:", "related_skills:"):
                    self.assertIn(field, frontmatter)
                self.assertIn("## Pitfalls", content)
                self.assertIn("## Verification", content)

    def test_read_only_scope(self):
        for slug in SKILLS:
            with self.subTest(skill=slug):
                content = (ROOT / slug / "SKILL.md").read_text(encoding="utf-8")
                self.assertRegex(content, r"(?i)read.only|only use GET|public GET")
                self.assertNotRegex(content, r"(?m)^\s*`(?:POST|PUT|DELETE)\s+/api/")

    def test_class_comparability_rules_exist_where_marks_are_compared(self):
        for slug in ("athlete-period-bests", "athlete-scouting", "mock-games"):
            with self.subTest(skill=slug):
                content = (ROOT / slug / "SKILL.md").read_text(encoding="utf-8").lower()
                self.assertIn("class", content)
                self.assertRegex(content, r"different classes|across classes|matching event and class|exact class")

    def test_name_lookup_requires_disambiguation(self):
        content = (ROOT / "athlete-id-lookup" / "SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("do not choose the first", content)
        self.assertIn("mergedinto", content)
        self.assertIn("scoreid", content)


if __name__ == "__main__":
    unittest.main()
