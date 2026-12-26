import unittest

from helpers import ProjectCase, write


class Remove(ProjectCase):
    def test_repo_and_section_go_and_notes_stay(self):
        self.installed()
        before = self.catalog()
        self.index("note", "tidy", "never touch tests")
        self.assertIn("Removed good/tools", self.index("remove", "good/tools").stdout)
        self.assertFalse((self.personal / "repos/good").exists())
        self.assertNotIn("good/tools", self.catalog())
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
        self.installed()
        self.index("remove", "good/tools")
        new = self.remote("good/tools", {"tidy": "Newer."})
        self.index("add", "good/tools")
        self.assertIn(f"commit {new}", self.catalog())
        self.assertIn("Newer.", (self.personal / "repos/good/tools/skills/tidy/SKILL.md").read_text())

    def test_undo_brings_back_a_clone_with_edits(self):
        self.installed()
        edit = write(self.personal / "repos/good/tools/skills/tidy/mine.md", "my edit")
        self.index("remove", "good/tools")
        self.assertFalse(edit.exists())
        self.index("undo")
        self.assertEqual(edit.read_text(), "my edit")
        repair = self.break_git('*" commit -q "*')
        self.assertEqual(self.index("remove", "good/tools", check=False).returncode, 1)
        repair()
        self.assertEqual(edit.read_text(), "my edit")
        self.assertIn("were changed", self.index("on", "ask", check=False).stderr)

    def test_a_skill_that_still_needs_it_is_named(self):
        self.installed()
        self.add("new/pack", {"draw": "Fine."})
        self.index("describe", "draw", "draw. [draw]", "--needs", "ask")
        self.index("on", "draw", "--agent", "claude")
        self.assertIn("! draw is on and needs ask.", self.index("remove", "good/tools").stdout)

    def test_unknown_repo(self):
        self.installed()
        self.assertIn("You have: good/tools, fine/words", self.index("remove", "no/such", check=False).stderr)


if __name__ == "__main__":
    unittest.main()
