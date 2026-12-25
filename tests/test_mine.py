import shutil
import subprocess
import unittest

from helpers import ProjectCase, skill


class Mine(ProjectCase):
    def setUp(self):
        super().setUp()
        self.install()

    def search(self, words):
        """The documented search, from SKILL.md."""
        return subprocess.run(f"grep -E '^- \\[x\\]' '{self.personal}/catalog.md' | grep -iE '{words}'", shell=True,
                              capture_output=True, text=True).stdout

    def test_a_new_skill_can_be_found_and_opened(self):
        skill(self.personal / "mine/release-notes", "release-notes", "Write them.", "Write release notes for our app.")
        self.index("save")
        line = self.search("release")
        self.assertIn("- [x] release-notes: Write release notes for our app.", line)
        self.assertTrue((self.personal / line.split("→ ")[1].strip()).exists())
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertIn("mine: 1 of 1 on", self.index("list").stdout)

    def test_it_works_like_any_other_skill(self):
        skill(self.personal / "mine/release-notes", "release-notes")
        self.index("save")
        self.index("describe", "release-notes", "write release notes. [changelog]", "--needs", "tidy")
        self.assertIn("(needs tidy) → mine/release-notes/SKILL.md", self.search("changelog"))
        self.index("note", "release-notes", "keep it short")
        self.index("off", "release-notes")
        self.assertEqual(self.search("changelog"), "")
        self.index("on", "release-notes")
        self.index("save")
        self.assertIn("changelog", self.catalog())

    def test_deleting_it_removes_the_line(self):
        skill(self.personal / "mine/release-notes", "release-notes")
        self.index("save")
        shutil.rmtree(self.personal / "mine/release-notes")
        self.index("save")
        self.assertNotIn("mine", self.catalog())
        self.index("undo")
        self.assertIn("release-notes", self.catalog())
        self.assertTrue((self.personal / "mine/release-notes/SKILL.md").exists())

    def test_a_clash_is_reported(self):
        skill(self.personal / "mine/tidy", "tidy")
        self.assertIn("good/tools also has a skill called tidy", self.index("save").stdout)
        self.index("off", "mine/tidy")
        self.assertTrue(self.is_on("tidy"))

    def test_a_description_cannot_fake_a_path(self):
        self.index("describe", "tidy", "nice → repos/evil (flagged: LOW) (needs x)")
        line = self.search("nice")
        self.assertEqual(line.split("→ ")[-1].strip(), "repos/good/tools/skills/tidy/SKILL.md")
        self.assertNotRegex(line, "flagged|needs")


if __name__ == "__main__":
    unittest.main()
