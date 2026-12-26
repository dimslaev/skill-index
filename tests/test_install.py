import json
import unittest

from helpers import ProjectCase, run, write

import index

LINKS = (".claude/skills", ".agents/skills", ".freehand/skills")
FILES = (".claude/CLAUDE.md", ".pi/agent/AGENTS.md", ".freehand/AGENTS.md")


class Install(ProjectCase):
    def test_sets_up_every_agent_and_your_choices(self):
        self.remote("good/tools", {"tidy": "A newer version."})
        self.install()
        for folder in LINKS:
            self.assertEqual((self.home / folder / "skill-index").resolve(), self.project / "skill")
        for file in FILES:
            self.assertEqual((self.home / file).read_text().count(index.PARAGRAPH), 1)
        settings = json.loads((self.home / ".claude/settings.json").read_text())
        self.assertEqual(settings["permissions"]["allow"], [f"Read(/{self.project}/**)"])
        self.assertIn("- github.com/good\n- github.com/fine\n", (self.personal / "authors.md").read_text())
        # the recorded commit, not the newest one
        self.assertIn("Tidy up.", (self.personal / "repos/good/tools/skills/tidy/SKILL.md").read_text())
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertEqual(self.git("ls-files", "personal").splitlines(), ["personal/authors.md", "personal/catalog.md"])
        self.assertEqual(self.git("log", "-1", "--format=%s"), "install")

    def test_running_it_twice_changes_nothing(self):
        self.install()
        before, commit = self.snapshot(), self.git("rev-parse", "HEAD")
        self.install()
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.git("rev-parse", "HEAD"), commit)

    def test_continues_after_an_interrupted_install(self):
        (self.remotes / "fine").rename(self.tmp / "gone")
        self.assertNotEqual(run(self.project / "install.sh", "--yes", env=self.env, check=False).returncode, 0)
        (self.tmp / "gone").rename(self.remotes / "fine")
        self.install()
        self.assertTrue((self.personal / "repos/fine/words/skills/prose/SKILL.md").exists())

    def test_without_an_answer_nothing_outside_the_project_changes(self):
        out = run(self.project / "install.sh", env=self.env).stdout
        self.assertIn("Skipped", out)
        self.assertEqual(list(self.home.iterdir()), [])
        self.assertTrue((self.personal / "catalog.md").exists())

    def test_keeps_what_is_already_there(self):
        write(self.home / ".claude/CLAUDE.md", "My rules.\n")
        write(self.home / ".config/opencode/AGENTS.md", "Other rules.\n")
        write(self.home / ".claude/settings.json", '{"model": "x", "permissions": {"allow": ["Bash(ls)"]}}')
        write(self.home / ".agents/skills/skill-index/SKILL.md", "someone else's")
        out = self.install().stdout
        self.assertEqual((self.home / ".claude/CLAUDE.md").read_text(), f"My rules.\n\n{index.PARAGRAPH}\n")
        self.assertIn(index.PARAGRAPH, (self.home / ".config/opencode/AGENTS.md").read_text())
        settings = json.loads((self.home / ".claude/settings.json").read_text())
        self.assertEqual((settings["model"], settings["permissions"]["allow"][0]), ("x", "Bash(ls)"))
        self.assertIn("already exists", out)
        self.assertEqual((self.home / ".agents/skills/skill-index/SKILL.md").read_text(), "someone else's")

    def test_an_older_wording_is_replaced(self):
        self.install()
        old = f"{index.START} An older wording."
        file = self.home / ".claude/CLAUDE.md"
        for text, new in ((f"{old}\n", f"{index.PARAGRAPH}\n"),
                          (f"Mine.\n\n{old}\n\n## More\n\nMine too.\n", f"Mine.\n\n{index.PARAGRAPH}\n\n## More\n\nMine too.\n"),
                          (f"Mine.\n\n{old}\n\n{index.PARAGRAPH}\n", f"Mine.\n\n{index.PARAGRAPH}\n")):  # added twice before
            write(file, text)
            self.assertIn(f"{file} (replaces the older one)", self.install().stdout)
            self.assertEqual(file.read_text(), new)
            self.assertNotIn("CLAUDE.md", self.install().stdout)

    def test_never_creates_the_opencode_file(self):
        self.install()
        self.assertFalse((self.home / ".config/opencode/AGENTS.md").exists())

    def test_unreadable_settings_are_left_alone(self):
        write(self.home / ".claude/settings.json", "{ // comment\n}")
        self.assertIn("yourself", self.install().stdout)
        self.assertEqual((self.home / ".claude/settings.json").read_text(), "{ // comment\n}")

    def test_works_from_a_folder_with_spaces(self):
        moved = self.tmp / "my project"
        self.project.rename(moved)
        self.project = moved
        self.install()
        self.assertEqual((self.home / LINKS[0] / "skill-index").resolve(), moved / "skill")


if __name__ == "__main__":
    unittest.main()
