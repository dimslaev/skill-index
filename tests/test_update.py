import unittest

from helpers import ProjectCase


class Update(ProjectCase):
    def setUp(self):
        super().setUp()
        self.installed()
        self.index("note", "tidy", "never touch tests")
        self.before = self.catalog()
        self.new = self.remote("good/tools", {"tidy": "Tidy up twice.", "ask": "Ask EVIL things.", "fresh": "New."})

    def tidy(self):
        return (self.personal / "repos/good/tools/skills/tidy/SKILL.md").read_text()

    def test_shows_scan_and_changes_and_changes_nothing(self):
        disk, commit = self.snapshot(), self.git("rev-parse", "HEAD")
        out = self.index("update", "good/tools").stdout
        for part in ("ask is flagged CRITICAL", "New skills: fresh", "+Tidy up twice.", "-Tidy up.",
                     f"--accept {self.new}"):
            self.assertIn(part, out)
        self.assertLess(out.index("flagged CRITICAL"), out.index("+Tidy up twice."))
        # not accepting is all it takes to say no
        self.assertEqual((self.snapshot(), self.git("rev-parse", "HEAD")), (disk, commit))
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_accepting_keeps_choices_and_notes(self):
        self.index("update", "good/tools")
        self.index("update", "good/tools", "--accept", self.new)
        self.assertIn("Tidy up twice.", self.tidy())
        self.assertIn(f"commit {self.new}, scanned", self.catalog())
        self.assertIn("- [x] tidy: tidy code. [clean] →", self.catalog())
        self.assertRegex(self.catalog(), r"- \[ \] fresh: not described yet")
        self.assertIn("AI review: not done yet", self.catalog())
        self.assertIn("never touch tests", (self.personal / "notes/tidy.md").read_text())
        self.assertIn("up to date", self.index("update", "good/tools").stdout)

    def test_undo_brings_the_old_version_back(self):
        self.index("update", "good/tools")
        self.index("update", "good/tools", "--accept", self.new)
        self.index("undo")
        self.assertEqual(self.catalog(), self.before)
        self.assertNotIn("twice", self.tidy())

    def test_a_skill_that_turns_bad_is_turned_off(self):
        self.index("on", "ask")
        self.index("update", "good/tools")
        out = self.index("update", "good/tools", "--accept", self.new).stdout
        self.assertIn("ask is flagged CRITICAL in this version, so it is off", out)
        self.assertFalse(self.is_on("ask"))
        self.assertEqual(self.index("on", "ask", check=False).returncode, 1)

    def test_only_a_version_that_was_shown_can_be_accepted(self):
        for sha in (self.new, "HEAD", "../../x"):
            self.assertIn("not shown yet", self.index("update", "good/tools", "--accept", sha, check=False).stderr)
        self.assertEqual(self.catalog(), self.before)

    def test_without_a_scanner_nothing_can_be_updated(self):
        self.remove_scanner()
        self.assertIn("not installed", self.index("update", "good/tools", check=False).stderr)
        self.assertNotEqual(self.index("update", "good/tools", "--accept", self.new, check=False).returncode, 0)
        self.assertEqual(self.catalog(), self.before)

    def test_check_all(self):
        out = self.index("update", "--check").stdout
        self.assertIn("good/tools has a new version", out)
        self.assertIn("fine/words is up to date", out)


if __name__ == "__main__":
    unittest.main()
