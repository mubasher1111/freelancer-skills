"""Checks every skill has valid frontmatter and that files it mentions exist."""
import os
import re
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plugins", "freelancer-skills", "skills")
EXPECTED = {"write-proposal", "price-quote", "project-scope", "client-update", "client-messages"}


class Skills(unittest.TestCase):
    def test_all_skills_present(self):
        self.assertEqual(set(os.listdir(ROOT)), EXPECTED)

    def test_frontmatter_and_references(self):
        for name in EXPECTED:
            with open(os.path.join(ROOT, name, "SKILL.md"), encoding="utf-8") as f:
                text = f.read()
            m = re.match(r"^---\nname: (.+)\ndescription: (.+)\n---\n", text)
            self.assertIsNotNone(m, name)
            self.assertEqual(m.group(1), name)
            self.assertLessEqual(len(m.group(2)), 1024, name)
            for ref in re.findall(r"`((?:scripts/)?[\w-]+\.(?:md|py))`", text):
                if ref in ("FREELANCER.md", "SKILL.md"):
                    continue
                self.assertTrue(os.path.exists(os.path.join(ROOT, name, ref)), f"{name}: {ref}")


if __name__ == "__main__":
    unittest.main()
