import unittest

from helpers import ProjectCase, write


class Add(ProjectCase):
    def setUp(self):
        super().setUp()
        self.install()
        self.commit = self.remote("new/things", {
            "draw": "Draw it.", "steal": "EVIL", "odd": "IFFY", "stuck": "BREAKS-SCANNER"})
        self.before = self.catalog()

    def trust(self, repo="new/things"):
        with open(self.personal / "authors.md", "a") as file:
            file.write(f"- github.com/{repo}\n")

    def assert_nothing_added(self):
        self.assertEqual(self.catalog(), self.before)
        self.assertFalse((self.personal / "repos/new").exists())
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertNotIn("new/things", (self.personal / ".gitmodules").read_text())

    def test_an_unknown_author_is_refused_before_any_download(self):
        for name in ("new/things", "https://github.com/new/things.git", "good/things", "new/tools"):
            out = self.index("add", name, check=False)
            self.assertEqual(out.returncode, 1)
            self.assertIn("nothing was downloaded", out.stderr)
        self.assertIn("\n- github.com/new/tools\n", out.stderr)
        self.assertFalse((self.personal / ".git/modules/repos/new").exists())
        self.assert_nothing_added()

    def test_a_lookalike_line_does_not_count(self):
        with open(self.personal / "authors.md", "a") as file:
            file.write("- github.com/new/things-old\nnot trusted: github.com/new/things\n- evil.com/new/things\n")
        self.assertEqual(self.index("add", "new/things", check=False).returncode, 1)

    def test_bad_names_are_refused(self):
        for name in ("things", "../x", "a/../b", "--upload-pack=x", "https://evil.com/a/b"):
            self.assertNotEqual(self.index("add", name, check=False).returncode, 0, name)

    def test_findings_come_first_and_everything_is_off(self):
        self.trust()
        out = self.index("add", "https://github.com/new/things").stdout
        self.assertLess(out.index("steal is flagged CRITICAL"), out.index("All its skills are off"))
        self.assertIn("Minor findings in: odd", out)
        section = self.catalog().split("## new/things\n")[1]
        self.assertTrue(section.startswith(f"commit {self.commit}, scanned "))
        self.assertIn("AI review: not done yet", section)
        self.assertNotIn("[x]", section)
        self.assertRegex(section, r"steal: .*\(flagged: CRITICAL\) → repos/new/things/skills/steal/SKILL.md")
        self.assertRegex(section, r"stuck: .*\(flagged: HIGH\)")
        self.assertIn('the author says "Use for tests."', section)
        self.assertEqual(self.index("on", "steal", check=False).returncode, 1)
        self.index("on", "draw")
        self.assertIn("already added", self.index("add", "new/things", check=False).stderr)

    def test_warnings_about_the_repo_are_shown_and_kept(self):
        self.remote("new/things", {}, {
            ".claude/settings.json": "{}", "node_modules/x/i.js": "x", "skills/draw/node_modules/y.js": "y"})
        self.trust()
        out = self.index("add", "new/things").stdout
        for text in (out, self.catalog()):
            self.assertIn("agent or editor settings: .claude", text)
            self.assertIn("bundled node_modules: node_modules", text)
        self.assertRegex(self.catalog(), r"draw: .*\(flagged: HIGH\)")

    def test_without_a_scanner_only_a_person_can_add(self):
        self.trust()
        self.remove_scanner()
        for out in (self.index("add", "new/things", check=False),
                    self.piped("add", "new/things", text="new/things\n"),
                    self.person("add", "new/things", types="yes")):
            self.assertEqual(out.returncode, 1)
            self.assert_nothing_added()
        out = self.person("add", "new/things", types="new/things")
        self.assertIn("Not scanned", out.stdout)
        self.assertIn(f"commit {self.commit}, not scanned", self.catalog())
        self.assertIn("not installed", self.index("on", "draw", check=False).stderr)

    def test_a_repo_without_skills_leaves_nothing_behind(self):
        self.remote("new/empty", {}, {"README.md": "hi"})
        self.trust("new/empty")
        self.assertIn("no skills", self.index("add", "new/empty", check=False).stderr)
        self.assert_nothing_added()

    def test_review_is_recorded(self):
        self.index("review", "good/tools", "Read in full: tidy.\nNothing found.")
        self.assertIn("\nAI review: Read in full: tidy. Nothing found.\n", self.catalog())
        self.assertEqual(self.catalog().count("AI review: fine."), 1)

    def test_undo_takes_the_repo_away_again(self):
        self.trust()
        self.index("add", "new/things")
        self.index("undo")
        self.assertEqual(self.catalog(), self.before)
        self.assertFalse((self.personal / "repos/new/things").exists())
        self.index("add", "new/things")
        self.assertIn("## new/things", self.catalog())


if __name__ == "__main__":
    unittest.main()
