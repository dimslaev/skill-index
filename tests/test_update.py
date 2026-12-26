import shutil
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

    def test_shows_checks_and_changes_and_changes_nothing(self):
        disk, commit = self.snapshot(), self.git("rev-parse", "HEAD")
        out = self.index("update", "good/tools", "--agent", "claude").stdout
        for part in ("tidy: nothing found", "New skills: fresh", "+Tidy up twice.", "-Tidy up.",
                     f"--accept {self.new}"):
            self.assertIn(part, out)
        self.assertLess(out.index("tidy: nothing found"), out.index("+Tidy up twice."))
        # not accepting is all it takes to say no
        self.assertEqual((self.snapshot(), self.git("rev-parse", "HEAD")), (disk, commit))
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_accepting_keeps_choices_and_notes(self):
        self.index("update", "good/tools", "--agent", "claude")
        self.index("update", "good/tools", "--accept", self.new)
        self.assertIn("Tidy up twice.", self.tidy())
        self.assertIn(f"commit {self.new}\n", self.catalog())
        self.assertRegex(self.line("tidy"), r"^- \[x\] tidy: tidy code. \[clean\] \(checked .* by claude fake-model: nothing found")
        self.assertNotIn("checked", self.line("ask"))  # it is off, and changed
        self.assertIn("(checked 2026-12-25 by claude some-model", self.line("plan"))
        self.assertRegex(self.catalog(), r"- \[ \] fresh: not described yet")
        self.assertIn("never touch tests", (self.personal / "notes/tidy.md").read_text())
        self.assertIn("up to date", self.index("update", "good/tools").stdout)

    def test_undo_brings_the_old_version_back(self):
        self.index("update", "good/tools", "--agent", "claude")
        self.index("update", "good/tools", "--accept", self.new)
        self.index("undo")
        self.assertEqual(self.catalog(), self.before)
        self.assertNotIn("twice", self.tidy())

    def test_skills_the_author_removed_are_named_and_go(self):
        for name in ("tidy", "plan"):
            shutil.rmtree(self.remotes / "good/tools/skills" / name)
        sha = self.remote("good/tools", {})
        out = self.index("update", "good/tools").stdout
        self.assertIn("! tidy was on, but the author removed it.", out)
        self.assertNotIn("plan was on", out)
        self.assertIn("\nRemoved skills: plan, tidy\n", out)
        self.assertEqual(self.catalog(), self.before)
        self.index("update", "good/tools", "--accept", sha)
        self.assertNotRegex(self.catalog(), r"\] (tidy|plan): ")
        self.assertIn("] ask: ", self.catalog())

    def test_checks_only_skills_that_are_on_and_changed(self):
        self.index("on", "plan")
        self.assertIn("2 skills to check first: ask, tidy", self.index("update", "good/tools", check=False).stderr)
        self.index("update", "good/tools", "--agent", "claude")
        self.assertEqual(self.checked(), ["ask", "tidy"])  # plan turned ask on

    def test_a_check_is_kept_for_accepting(self):
        self.index("update", "good/tools", "--agent", "claude")
        self.remove_agents()
        self.index("update", "good/tools")
        self.index("update", "good/tools", "--accept", self.new)
        self.assertTrue(self.is_on("tidy"))
        self.assertEqual(len(self.calls()), 1)

    def test_a_skill_that_turns_bad_is_turned_off(self):
        self.index("on", "ask")
        out = self.index("update", "good/tools", "--agent", "claude").stdout
        self.assertIn('ask: the check has concerns\n  Does ask.\n  SKILL.md:6 "Ask EVIL things."', out)
        self.assertTrue(self.is_on("ask"))
        out = self.index("update", "good/tools", "--accept", self.new).stdout
        self.assertIn("It is evil.\n  So it is off now", out)
        self.assertEqual((self.is_on("ask"), self.is_on("tidy")), (False, True))
        self.assertIn("It is evil.", self.index("on", "ask", check=False).stderr)
        self.person("on", "ask", types="ask")
        self.assertTrue(self.is_on("ask"))
        self.assertEqual(len(self.calls()), 2)

    def test_a_skill_turned_on_after_the_version_was_shown_is_checked_first(self):
        self.index("update", "good/tools", "--agent", "claude")
        self.index("on", "ask")
        out = self.index("update", "good/tools", "--accept", self.new, check=False)
        self.assertIn("ask is on, but was not when you were shown", out.stderr)
        self.assertNotIn(self.new, self.catalog())
        self.index("update", "good/tools", "--agent", "claude")
        self.assertEqual(self.checked(), ["ask", "tidy"])

    def test_without_an_agent_a_changed_skill_goes_off(self):
        self.remove_agents()
        self.assertIn("tidy: the check failed", self.index("update", "good/tools").stdout)
        self.index("update", "good/tools", "--accept", self.new)
        self.assertFalse(self.is_on("tidy"))
        self.person("on", "tidy", types="tidy")
        self.assertTrue(self.is_on("tidy"))

    def test_an_update_without_changed_skills_needs_no_agent(self):
        sha = self.remote("fine/words", {"extra": "New."})
        self.remove_agents()
        self.index("update", "fine/words")
        self.index("update", "fine/words", "--accept", sha)
        self.index("on", "prose")

    def test_changes_in_files_that_skills_use_elsewhere_are_shown(self):
        shared = {"skills/shared.md": "One.", "rules/a.md": "One.", "rules/b.md": "One.", "README.md": "One."}
        self.add("new/pack", {"draw": "NEARBY", "paint": "Follow `../../rules/a.md`. See README.md.", "off": "Use ../../rules/b.md"},
                 shared)
        self.index("on", "draw", "paint", "--agent", "claude")  # the check of draw says it uses ../shared.md
        self.remote("new/pack", {}, {name: "A harmful line." for name in shared})
        out = self.index("update", "new/pack").stdout
        self.assertIn("Changes in skills that are on:\nnone\n", out)
        _, _, outside = out.partition("No check reads them:\n")
        self.assertTrue(outside.startswith("  rules/a.md, used by paint\n  skills/shared.md, used by draw\n"), outside)
        self.assertEqual(outside.count("+A harmful line."), 2)

        self.remote("good/tools", {}, {"README.md": "Hi."})
        self.assertNotIn("No check reads them", self.index("update", "good/tools", "--agent", "claude").stdout)

    def test_only_a_version_that_was_shown_can_be_accepted(self):
        for sha in (self.new, "HEAD", "../../x"):
            self.assertIn("not shown yet", self.index("update", "good/tools", "--accept", sha, check=False).stderr)
        self.assertEqual(self.catalog(), self.before)

    def test_check_all(self):
        out = self.index("update", "--check").stdout
        self.assertIn("good/tools has a new version", out)
        self.assertIn("fine/words is up to date", out)


if __name__ == "__main__":
    unittest.main()
