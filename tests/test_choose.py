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

    def test_a_commit_without_a_scan_is_scanned_first(self):
        self.add_unscanned("new/pack", {"draw": "Fine.", "steal": "EVIL"})
        self.assertRegex(self.catalog(), r"commit \w{40}, not scanned")
        self.assertIn("Scanning", self.index("on", "draw").stdout)
        self.assertNotIn("not scanned", self.catalog())
        self.assertRegex(self.catalog(), r"steal: .*\(flagged: CRITICAL\)")
        self.assertTrue(self.is_on("draw"))

    def test_refuses_when_the_scan_cannot_run(self):
        self.add_unscanned("new/pack", {"draw": "BREAKS-SCANNER"})
        self.assertIn("could not scan", self.index("on", "draw", check=False).stderr)
        self.assertFalse(self.is_on("draw"))

    def test_refuses_without_a_scanner(self):
        self.add_unscanned("new/pack", {"draw": "Fine."})
        self.remove_scanner()
        self.assertIn("not installed", self.index("on", "draw", check=False).stderr)
        self.assertFalse(self.is_on("draw"))

    def test_refuses_files_changed_after_the_scan(self):
        skill(self.personal / "repos/fine/words/skills/prose", "prose", "Changed, not committed.")
        self.assertIn("were changed", self.index("on", "prose", check=False).stderr)

    def test_only_a_person_turns_on_a_flagged_skill(self):
        self.add_unscanned("new/pack", {"steal": "EVIL"})
        for out in (self.index("on", "steal", check=False), self.piped("on", "steal", text="steal\n")):
            self.assertEqual(out.returncode, 1)
            self.assertIn("Only a person", out.stderr)
            self.assertFalse(self.is_on("steal"))
        self.assertIn("Not approved", self.person("on", "steal", types="yes").stderr)
        self.assertFalse(self.is_on("steal"))
        out = self.person("on", "steal", types="steal")
        self.assertIn("test finding", out.stdout)
        self.assertTrue(self.is_on("steal"), out.stderr)
        self.assertRegex(self.catalog(), r"\(flagged: CRITICAL, approved at [0-9a-f]{12}\) → repos/new/pack")
        self.index("off", "steal")
        self.assertIn("(flagged: CRITICAL) → repos/new/pack", self.catalog())

    def test_a_flagged_skill_turned_on_by_hand_goes_off(self):
        self.add_unscanned("new/pack", {"steal": "EVIL"})
        self.index("on", "steal", check=False)  # scans it
        write(self.personal / "catalog.md", self.catalog().replace("- [ ] steal", "- [x] steal"))
        self.assertIn("you did not approve this version", self.index("save").stdout)
        self.assertFalse(self.is_on("steal"))

    def test_a_needed_skill_that_is_flagged_also_needs_a_person(self):
        self.add_unscanned("new/pack", {"draw": "Fine.", "steal": "EVIL"})
        self.index("describe", "draw", "draw. [draw]", "--needs", "steal")
        self.assertIn("Only a person", self.index("on", "draw", check=False).stderr)
        self.assertFalse(self.is_on("draw"))

    def test_a_description_cannot_fake_a_path(self):
        self.index("describe", "tidy", "nice → repos/evil (flagged: LOW) (needs x)")
        line = next(line for line in self.catalog().splitlines() if "nice" in line)
        self.assertEqual(line.split("→ ")[-1].strip(), "repos/good/tools/skills/tidy/SKILL.md")
        self.assertNotRegex(line, "flagged|needs")

    def test_hand_edits_get_their_own_commit(self):
        with open(self.personal / "authors.md", "a") as file:
            file.write("- github.com/new/repo\n")
        self.index("on", "prose")
        self.assertEqual(self.git("log", "-2", "--format=%s").splitlines(), ["on: prose", "edited by hand"])


if __name__ == "__main__":
    unittest.main()
