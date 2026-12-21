import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agent_skill_validator.cli import main, parse_frontmatter, validate

GOOD = """---
name: good-skill
description: A well-formed example skill used by the test suite.
---

# Good Skill

See [the reference](reference.md).
"""


class ValidatorTests(unittest.TestCase):
    def make_skill(self, root: Path, folder: str, content: str) -> Path:
        skill_dir = root / folder
        skill_dir.mkdir(parents=True)
        (skill_dir / "reference.md").write_text("# Reference\n", encoding="utf-8")
        skill_file = skill_dir / "SKILL.md"
        skill_file.write_text(content, encoding="utf-8")
        return skill_file

    def test_parse_frontmatter(self):
        self.assertEqual(
            parse_frontmatter(GOOD)["name"], "good-skill"
        )
        self.assertIsNone(parse_frontmatter("# No frontmatter\n"))
        self.assertIsNone(parse_frontmatter("---\nname: x\n"))

    def test_good_skill_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.make_skill(Path(tmp), "good", GOOD)
            self.assertEqual(validate(Path(tmp)), [])
            self.assertEqual(main([tmp]), 0)

    def test_missing_fields_and_bad_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.make_skill(Path(tmp), "bad", "---\nname: Bad Name\n---\n\n# Bad\n")
            messages = [i.message for i in validate(Path(tmp))]
            self.assertTrue(any("kebab-case" in m for m in messages))
            self.assertTrue(any("description" in m for m in messages))
            self.assertEqual(main([tmp]), 1)

    def test_broken_link_and_duplicate_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_skill(root, "one", GOOD)
            self.make_skill(
                root, "two", GOOD.replace("reference.md", "missing.md")
            )
            messages = [i.message for i in validate(root)]
            self.assertTrue(any("broken relative link" in m for m in messages))
            self.assertTrue(any("duplicate skill name" in m for m in messages))


if __name__ == "__main__":
    unittest.main()
