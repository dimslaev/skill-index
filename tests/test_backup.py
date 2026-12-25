import shutil
import unittest

from helpers import ProjectCase, run, skill, write

FAKE_GH = """#!/bin/sh
echo "$@" >> "$GH_LOG"
case "$1 $2" in
  "auth status") exit "${GH_SIGNED_OUT:-0}";;
  "repo create") git init -q --bare "$GH_REPO" && git -C "$6" remote add origin "$GH_REPO" && git -C "$6" push -q origin HEAD:main;;
  "repo clone") git clone -q "$GH_REPO" "$4";;
esac
"""


class Backup(ProjectCase):
    def setUp(self):
        super().setUp()
        self.backup = self.tmp / "backup.git"
        write(self.bin / "gh", FAKE_GH).chmod(0o755)
        self.log = self.tmp / "gh.log"
        self.env.update(GH_LOG=str(self.log), GH_REPO=str(self.backup))
        self.install()

    def use_plain_repo(self):
        run("git", "init", "-q", "--bare", self.backup, env=self.env)
        self.index("backup", self.backup)

    def pushed(self):
        return run("git", "rev-parse", "main", cwd=self.backup, env=self.env).stdout.strip()

    def new_computer(self):
        """The project cloned somewhere else, with an empty home folder."""
        self.project.rename(self.tmp / "old-project")
        old = self.tmp / "old-project/personal"
        shutil.copytree(self.tmp / "old-project", self.project, ignore=shutil.ignore_patterns("personal"))
        self.home = self.tmp / "new-home"
        shutil.rmtree(self.home, ignore_errors=True)
        self.home.mkdir()
        self.env["HOME"] = str(self.home)
        return old

    def test_one_yes_creates_a_private_repo(self):
        self.assertIn("not backed up", self.index("list").stdout)
        self.assertIn("run backup --yes", self.index("backup").stdout)
        self.assertNotIn("repo create", self.log.read_text())
        self.index("backup", "--yes")
        self.assertIn("repo create my-skill-index --private", self.log.read_text())
        self.assertEqual(self.pushed(), self.git("rev-parse", "HEAD"))
        self.assertIn(f"Backup: {self.backup}", self.index("list").stdout)

    def test_every_change_is_pushed(self):
        self.use_plain_repo()
        for change in (("on", "prose"), ("note", "tidy", "never touch tests"), ("undo",)):
            self.index(*change)
            self.assertEqual(self.pushed(), self.git("rev-parse", "HEAD"), change)

    def test_without_gh_it_prints_the_steps(self):
        self.env["GH_SIGNED_OUT"] = "1"
        out = self.index("backup", "--yes").stdout
        self.assertIn("https://github.com/new", out)
        self.assertNotIn("repo create", self.log.read_text())

    def test_a_failed_push_keeps_the_change(self):
        self.use_plain_repo()
        self.backup.rename(self.tmp / "gone")
        self.assertIn("not backed up", self.index("on", "prose").stdout)
        self.assertTrue(self.is_on("prose"))
        (self.tmp / "gone").rename(self.backup)
        self.index("backup")
        self.assertEqual(self.pushed(), self.git("rev-parse", "HEAD"))

    def test_a_wrong_address_is_not_kept(self):
        self.assertEqual(self.index("backup", self.tmp / "nowhere", check=False).returncode, 1)
        self.assertIn("not backed up", self.index("list").stdout)

    def test_restore_gives_the_same_skills_and_notes(self):
        self.use_plain_repo()
        self.index("on", "plan")
        self.index("off", "tidy")
        self.index("note", "plan", "at most five tasks")
        skill(self.personal / "mine/release-notes", "release-notes")
        self.index("save")
        self.remote("good/tools", {"tidy": "A newer version."})

        for args in (("--restore", str(self.backup)), ("--restore",)):  # by address, then through gh
            with self.subTest(args):
                old = self.new_computer()
                self.install("--yes", *args)
                files = [p.relative_to(old) for p in old.rglob("*") if p.is_file() and ".git" not in p.parts]
                self.assertGreater(len(files), 8)
                for file in files:
                    self.assertEqual((self.personal / file).read_bytes(), (old / file).read_bytes(), file)
                self.assertTrue((self.home / ".claude/skills/skill-index").exists())
                self.index("on", "tidy")
                self.assertEqual(self.pushed(), self.git("rev-parse", "HEAD"))
                self.index("off", "tidy")
                shutil.rmtree(self.tmp / "old-project")

    def test_restore_never_replaces_choices(self):
        self.use_plain_repo()
        self.index("on", "prose")
        out = run(self.project / "install.sh", "--yes", "--restore", self.backup, env=self.env, check=False)
        self.assertIn("already has your choices", out.stderr)
        self.assertTrue(self.is_on("prose"))

    def test_restore_checks_it_is_a_backup(self):
        out = run(self.project / "install.sh", "--yes", "--restore", self.remotes / "good/tools", env=self.env, check=False)
        self.assertIn("not a skill-index backup", out.stderr)
        self.assertTrue((self.personal / "catalog.md").exists())

    def test_passwords_in_the_address_are_not_shown(self):
        self.git("remote", "add", "origin", "https://user:secret@example.invalid/x.git")
        self.assertNotIn("secret", self.index("list").stdout)
        out = self.index("on", "prose").stdout
        self.assertIn("not backed up", out)
        self.assertNotIn("secret", out)


if __name__ == "__main__":
    unittest.main()
