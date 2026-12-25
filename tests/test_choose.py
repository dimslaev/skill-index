import unittest

from helpers import ProjectCase, skill, write


class Choose(ProjectCase):
    def setUp(self):
        super().setUp()
        self.install()

    def test_list_shows_every_skill_by_repo(self):
        out = self.index("list").stdout
        self.assertIn("good/tools: 1 of 3 on\n  [ ] ask: ask questions.\n  [ ] plan: make a plan.\n  [x] tidy: tidy code.", out)
        self.assertIn("fine/words: 0 of 1 on", out)

    def test_on_and_off(self):
        self.index("on", "prose")
        self.assertTrue(self.is_on("prose"))
        self.assertEqual(self.git("log", "-1", "--format=%s"), "on: prose")
        self.index("off", "prose")
        self.assertFalse(self.is_on("prose"))
        self.assertIn("Already off", self.index("off", "prose").stdout)

    def test_on_brings_what_the_skill_needs(self):
        self.assertIn("On: plan, ask", self.index("on", "plan").stdout)
        self.assertTrue(self.is_on("ask"))
        self.assertIn("plan is on and needs ask", self.index("off", "ask").stdout)

    def test_unknown_and_ambiguous_names(self):
        self.assertIn("Did you mean: tidy", self.index("on", "tidyy", check=False).stderr)
        catalog = self.catalog().replace("- [ ] prose:", "- [ ] ask: other. [x] → repos/fine/words/skills/prose/SKILL.md\n- [ ] prose:")
        write(self.personal / "catalog.md", catalog)
        out = self.index("on", "ask", check=False)
        self.assertEqual(out.returncode, 1)
        self.assertIn("good/tools/ask\n  fine/words/ask", out.stderr)
        self.index("on", "good/tools/ask")

    def unscanned(self, body):
        """The repo on disk moves to a commit that nobody scanned."""
        skill(self.personal / "repos/fine/words/skills/prose", "prose", body)
        run = lambda *a: self.git("-C", str(self.personal / "repos/fine/words"), *a)
        run("commit", "-qam", "changed")
        return run("rev-parse", "HEAD")

    def test_a_commit_without_a_scan_is_scanned_first(self):
        sha = self.unscanned("Fine text.")
        self.assertIn("Scanning", self.index("on", "prose").stdout)
        self.assertIn(f"commit {sha}, scanned", self.catalog())
        self.assertTrue(self.is_on("prose"))

    def test_refuses_when_the_scan_cannot_run(self):
        self.unscanned("BREAKS-SCANNER")
        self.assertIn("could not scan", self.index("on", "prose", check=False).stderr)
        self.assertFalse(self.is_on("prose"))
        self.remove_scanner()
        self.assertIn("not installed", self.index("on", "prose", check=False).stderr)
        self.assertFalse(self.is_on("prose"))

    def test_refuses_files_changed_after_the_scan(self):
        skill(self.personal / "repos/fine/words/skills/prose", "prose", "Changed, not committed.")
        self.assertIn("were changed", self.index("on", "prose", check=False).stderr)

    def test_only_a_person_turns_on_a_flagged_skill(self):
        self.unscanned("EVIL")
        for out in (self.index("on", "prose", check=False), self.piped("on", "prose", text="prose\n")):
            self.assertEqual(out.returncode, 1)
            self.assertIn("Only a person", out.stderr)
            self.assertFalse(self.is_on("prose"))
        self.assertIn("Not approved", self.person("on", "prose", types="yes").stderr)
        self.assertFalse(self.is_on("prose"))
        out = self.person("on", "prose", types="prose")
        self.assertIn("test finding", out.stdout)
        self.assertTrue(self.is_on("prose"), out.stderr)
        self.assertIn("(flagged: CRITICAL) → repos/fine", self.catalog())

    def test_a_needed_skill_that_is_flagged_also_needs_a_person(self):
        skill(self.personal / "repos/good/tools/skills/ask", "ask", "EVIL")
        self.git("-C", str(self.personal / "repos/good/tools"), "commit", "-qam", "changed")
        self.assertEqual(self.index("on", "plan", check=False).returncode, 1)
        self.assertFalse(self.is_on("plan"))

    def test_hand_edits_get_their_own_commit(self):
        with open(self.personal / "authors.md", "a") as file:
            file.write("- github.com/new/repo\n")
        self.index("on", "prose")
        self.assertEqual(self.git("log", "-2", "--format=%s").splitlines(), ["on: prose", "authors: edited by hand"])


if __name__ == "__main__":
    unittest.main()
