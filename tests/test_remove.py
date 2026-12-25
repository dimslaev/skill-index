import unittest

from helpers import ProjectCase


class Remove(ProjectCase):
    def test_repo_and_section_go_and_notes_stay(self):
        self.install()
        before = self.catalog()
        self.index("note", "tidy", "never touch tests")
        self.assertIn("Removed good/tools", self.index("remove", "good/tools").stdout)
        self.assertFalse((self.personal / "repos/good").exists())
        self.assertNotIn("good/tools", self.catalog() + (self.personal / ".gitmodules").read_text())
        self.assertTrue((self.personal / "notes/tidy.md").exists())
        self.assertTrue((self.personal / "repos/fine/words/skills/prose/SKILL.md").exists())
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.install()  # installing again does not bring it back
        self.assertNotIn("good/tools", self.catalog())

        (self.remotes / "good").rename(self.tmp / "gone")  # undo works even if GitHub lost it
        self.index("undo")
        self.assertEqual(self.catalog(), before)
        self.assertTrue((self.personal / "repos/good/tools/skills/tidy/SKILL.md").exists())

    def test_adding_it_again_gets_the_newest_version(self):
        self.install()
        self.index("remove", "good/tools")
        new = self.remote("good/tools", {"tidy": "Newer."})
        self.index("add", "good/tools")
        self.assertIn(f"commit {new}", self.catalog())
        self.assertIn("Newer.", (self.personal / "repos/good/tools/skills/tidy/SKILL.md").read_text())

    def test_unknown_repo(self):
        self.install()
        self.assertIn("You have: good/tools, fine/words", self.index("remove", "no/such", check=False).stderr)


if __name__ == "__main__":
    unittest.main()
