import unittest

from helpers import ProjectCase


class Add(ProjectCase):
    def setUp(self):
        super().setUp()
        self.installed()
        self.commit = self.remote("new/things", {
            "draw": "Draw it.", "steal": "EVIL", "odd": "Odd."})
        self.before = self.catalog()

    def authors(self):
        return (self.personal / "authors.md").read_text()

    def assert_nothing_added(self):
        self.assertEqual(self.catalog(), self.before)
        self.assertFalse((self.personal / "repos/new").exists())
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_an_unknown_author_is_asked_about_before_any_download(self):
        for out in (self.index("add", "new/things", check=False),
                    self.index("add", "https://github.com/new/things.git", check=False),
                    self.piped("add", "new/things", text="y\n"),
                    self.person("add", "new/things", types="n"),
                    self.person("add", "new/things", types="")):
            self.assertEqual(out.returncode, 1)
            self.assertIn("Are you sure you want to add new/things?", out.stdout + out.stderr)
            self.assertIn("Nothing was downloaded", out.stderr)
            self.assertFalse((self.personal / "repos/.removed").exists())
            self.assertNotIn("github.com/new", self.authors())
            self.assert_nothing_added()

    def test_a_yes_adds_the_repo_and_remembers_the_author(self):
        self.remote("new/more", {"paint": "Paint it."})
        self.remote("other/things", {"sing": "Sing."})
        self.index("add", "new/things", "--trust")
        self.assertEqual(self.authors().count("- github.com/new\n"), 1)
        self.assertEqual(self.git("log", "-1", "--format=%s"), "add: new/things")
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.index("add", "new/more")
        self.assertEqual(self.person("add", "other/things", types="y").returncode, 0)
        self.assertTrue(self.authors().endswith("- github.com/new\n- github.com/other\n"))

    def test_a_trusted_author_is_not_asked_about(self):
        self.remote("good/things", {"draw": "Draw it."})
        self.trust("NEW/things")
        before = self.authors()
        for repo in ("good/things", "new/things"):
            self.assertNotIn("Are you sure", self.index("add", repo).stdout)
        self.assertEqual(self.authors(), before)

    def test_a_yes_is_not_kept_when_adding_fails_or_is_undone(self):
        before = self.authors()
        self.remote("empty/things", {}, {"README.md": "hi"})
        self.assertIn("no skills", self.index("add", "empty/things", "--trust", check=False).stderr)
        self.assertEqual(self.authors(), before)
        self.index("add", "new/things", "--trust")
        with open(self.personal / "authors.md", "a") as file:
            file.write("- github.com/late\n")
        self.index("undo")
        self.assertEqual(self.authors(), before + "- github.com/late\n")
        self.assertIn("Are you sure", self.index("add", "new/things", check=False).stderr)

    def test_a_lookalike_line_does_not_count(self):
        with open(self.personal / "authors.md", "a") as file:
            file.write("- github.com/new-things\n- github.com/new/things-old\nnot trusted: github.com/new\n"
                       "- evil.com/new\n- github.com.evil.com/new\n")
        self.assertEqual(self.index("add", "new/things", check=False).returncode, 1)

    def test_bad_names_are_refused(self):
        for name in ("things", "../x", "a/../b", "--upload-pack=x", "https://evil.com/a/b"):
            self.assertNotEqual(self.index("add", name, check=False).returncode, 0, name)

    def test_everything_is_off_and_nothing_is_checked(self):
        self.trust("new/things")
        self.remove_agents()
        out = self.index("add", "https://github.com/new/things").stdout
        self.assertIn("All its skills are off", out)
        section = self.catalog().split("## new/things\n")[1]
        self.assertTrue(section.startswith(f"commit {self.commit}\n\n- [ ] draw: "))
        self.assertNotRegex(section, r"\[x\]|checked")
        self.assertIn('the author says "Use for tests."', section)
        self.assertIn("already added", self.index("add", "new/things", check=False).stderr)

    def test_a_repo_without_skills_leaves_nothing_behind(self):
        self.remote("new/empty", {}, {"README.md": "hi"})
        self.trust("new/empty")
        self.assertIn("no skills", self.index("add", "new/empty", check=False).stderr)
        self.assert_nothing_added()

    def test_review_is_recorded(self):
        self.index("review", "good/tools", "Read in full: tidy.\nNothing found.")
        self.assertIn("\nAI review: Read in full: tidy. Nothing found.\n", self.catalog())
        self.assertEqual(self.catalog().count("AI review: "), 1)

    def test_undo_takes_the_repo_away_again(self):
        self.trust("new/things")
        self.index("add", "new/things")
        self.index("undo")
        self.assertEqual(self.catalog(), self.before)
        self.assertFalse((self.personal / "repos/new/things").exists())
        self.index("add", "new/things")
        self.assertIn("## new/things", self.catalog())


if __name__ == "__main__":
    unittest.main()
