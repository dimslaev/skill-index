import shutil
import unittest

from helpers import PUBLIC, ProjectCase, run, write

import index

COPY = "me/my-skill-index"
ADDRESS = f"https://github.com/{COPY}"


class Backup(ProjectCase):
    """The private copy on GitHub: made once, then every change is pushed there and nowhere else."""

    def setUp(self):
        super().setUp()
        self.installed()
        self.start = run("git", "rev-parse", "main", cwd=self.remotes / PUBLIC, env=self.env).stdout

    def remotes_now(self):
        return self.git("remote", "-v") + self.git("config", "--get-regexp", r"^branch\.")

    def empty_repo(self, repo, private="true"):
        run("git", "init", "-q", "--bare", "-b", "main", self.remotes / repo, env=self.env)
        write(self.gh / "repos" / repo, private)

    def fork(self, private="false"):
        """A clone of a fork, instead of the public project."""
        shutil.copytree(self.remotes / PUBLIC, self.remotes / "me/skill-index")
        write(self.gh / "repos/me/skill-index", private)
        self.new_computer("me/skill-index")
        self.install()
        return self.pushed("me/skill-index")

    # making it

    def test_one_yes_makes_a_private_copy(self):
        write(self.gh / "signed-in", "")
        self.assertIn("not backed up", self.index("list").stdout)
        before = self.remotes_now()
        self.assertIn("run backup --yes", self.index("backup").stdout)
        self.assertEqual(self.remotes_now(), before)
        self.assertNotIn("repo create", (self.gh / "log").read_text())

        self.index("backup", "--yes")
        self.assertIn("repo create my-skill-index --private", (self.gh / "log").read_text())
        self.assertEqual(self.git("config", "remote.origin.url"), ADDRESS)
        self.assertEqual(self.git("config", "remote.upstream.url"), f"https://github.com/{PUBLIC}")
        self.assertEqual(self.git("rev-parse", "--abbrev-ref", "@{upstream}"), "origin/main")
        self.assertEqual(self.pushed(), self.git("rev-parse", "HEAD"))
        self.assertRegex(self.index("list").stdout, r"Backup: .*me/my-skill-index\n$")

    def test_the_first_backup_works_without_a_branch(self):
        self.git("checkout", "-q", "--detach")  # such as after checking out a tag
        self.index("on", "prose")
        self.private_copy()
        self.assertEqual(self.pushed(), self.git("rev-parse", "HEAD"))
        self.index("on", "ask")
        self.assertEqual(self.pushed(), self.git("rev-parse", "HEAD"))

    def test_every_change_is_pushed(self):
        self.private_copy()
        for change in (("on", "prose"), ("note", "tidy", "never touch tests"), ("undo",)):
            self.index(*change)
            self.assertEqual(self.pushed(), self.git("rev-parse", "HEAD"), change)
        write(self.personal / "notes/tidy.md", "- by hand\n")
        self.index("save")
        self.assertEqual(self.git("log", "-1", "--format=%s", "origin/main"), "edited by hand")
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_nothing_is_pushed_before_backup(self):
        self.index("on", "prose")
        self.index("save")
        self.assertEqual(run("git", "rev-parse", "main", cwd=self.remotes / PUBLIC, env=self.env).stdout, self.start)
        self.assertNotEqual(self.git("rev-parse", "HEAD"), self.start.strip())

    def test_without_gh_it_prints_the_steps(self):
        before = self.remotes_now()
        self.assertIn("https://github.com/new", self.index("backup", "--yes").stdout)
        self.assertEqual(self.remotes_now(), before)

    def test_an_empty_repo_made_by_hand(self):
        self.empty_repo(COPY)
        before = self.remotes_now()
        self.assertIn("can't tell", self.index("backup", ADDRESS, check=False).stderr)  # gh is signed out
        self.assertEqual(self.remotes_now(), before)
        write(self.gh / "signed-in", "")
        self.index("backup", ADDRESS)
        self.assertEqual(self.pushed(), self.git("rev-parse", "HEAD"))

    def test_the_remotes_come_back_when_it_fails(self):
        write(self.gh / "signed-in", "")
        before = self.remotes_now()

        write(self.gh / "create-fails", "")
        self.assertIn("already exists", self.index("backup", "--yes", check=False).stderr)
        self.assertEqual(self.remotes_now(), before)
        (self.gh / "create-fails").unlink()

        repair = self.break_git('*" push "*')  # the repo is made, but the push fails
        self.assertIn("no luck", self.index("backup", "--yes", check=False).stderr)
        repair()
        self.assertEqual(self.remotes_now(), before)
        self.assertIn("not backed up", self.index("list").stdout)

        self.assertEqual(self.index("backup", self.tmp / "nowhere", "--yes", check=False).returncode, 1)
        self.assertEqual(self.remotes_now(), before)
        self.index("backup", ADDRESS)
        self.assertEqual(self.pushed(), self.git("rev-parse", "HEAD"))

    def test_a_repo_that_is_not_empty_is_refused(self):
        self.private_copy()
        self.index("on", "prose")
        kept = self.pushed()
        self.new_computer(PUBLIC)
        self.install()
        before = self.remotes_now()
        self.assertIn("is not empty", self.index("backup", ADDRESS, check=False).stderr)
        self.assertEqual((self.remotes_now(), self.pushed()), (before, kept))

    # never anywhere public

    def test_every_way_to_write_the_public_address(self):
        for address in (index.PUBLIC, f"{index.PUBLIC}.git", f"{index.PUBLIC}/", "https://GitHub.com/DimSlaev/Skill-Index",
                        "git@github.com:dimslaev/skill-index.git", "ssh://git@github.com/dimslaev/skill-index",
                        "https://user:x@github.com/dimslaev/skill-index.git", "git@work:dimslaev/skill-index",
                        "https://github.com/dimslaev/skills-index", "git@github.com:dimslaev/skills-index.git",  # its old name
                        f"https://github.com/me/copy\n{index.PUBLIC}"):
            self.assertTrue(index.is_public_project(address), address)
            self.assertEqual(self.index("backup", address, "--yes", check=False).returncode, 1, address)
        for address in (ADDRESS, "https://github.com/me/skill-index", "https://github.com/dimslaev/skill-index-2",
                        "https://github.com/notdimslaev/skill-index", ""):
            self.assertFalse(index.is_public_project(address), address)
        self.assertIn("not backed up", self.index("list").stdout)

    def test_a_public_fork_is_refused(self):
        start = self.fork()
        self.assertIn("If it is private", self.install().stdout)  # gh is signed out
        self.assertIn("can't tell", self.index("backup", check=False).stderr)
        write(self.gh / "signed-in", "")
        self.install()
        for args in ((), ("--yes",)):
            self.assertIn("is public", self.index("backup", *args, check=False).stderr)
        self.index("on", "prose")
        self.assertEqual(self.pushed("me/skill-index"), start)
        # the way out that the message gives
        self.git("remote", "rename", "origin", "fork")
        self.index("backup", "--yes")
        self.assertEqual(self.pushed(), self.git("rev-parse", "HEAD"))
        self.assertEqual(self.pushed("me/skill-index"), start)

    def test_a_public_repo_made_by_hand_is_refused(self):
        self.empty_repo("me/open", "false")
        write(self.gh / "signed-in", "")
        before = self.remotes_now()
        self.assertIn("is public", self.index("backup", "https://github.com/me/open", "--yes", check=False).stderr)
        self.assertEqual(self.remotes_now(), before)

    def test_a_second_address_to_push_to_is_checked_too(self):
        start = self.fork("true")
        write(self.gh / "signed-in", "")
        self.empty_repo("me/open", "false")
        self.git("remote", "set-url", "--add", "--push", "origin", "https://github.com/me/skill-index")
        for other in ("https://github.com/me/open", index.PUBLIC):
            self.git("remote", "set-url", "--add", "--push", "origin", other)
            self.assertIn("is public", self.index("backup", "--yes", check=False).stderr)
            self.git("remote", "set-url", "--delete", "--push", "origin", f"^{other}$")
        self.assertEqual(self.pushed("me/skill-index"), start)
        self.index("backup")
        self.assertNotEqual(self.pushed("me/skill-index"), start)

    def test_a_changed_origin_stops_the_pushes(self):
        self.private_copy()
        for url in (index.PUBLIC, "https://github.com/me/other"):
            if url != index.PUBLIC:
                self.empty_repo("me/other", "false")
            self.git("remote", "set-url", "origin", url)
            self.assertNotIn("not backed up:", self.index("note", "tidy", "x").stdout)
            self.assertIn("Backup: not backed up", self.index("list").stdout)
        self.assertEqual(run("git", "for-each-ref", cwd=self.remotes / "me/other", env=self.env).stdout, "")

    def test_passwords_in_the_address_are_not_shown(self):
        address = "https://user:secret@example.invalid/x.git"
        out = self.index("backup", address, "--yes", check=False)
        self.assertNotIn("secret", out.stdout + out.stderr)
        self.git("remote", "set-url", "origin", address)
        for command in (("list",), ("backup",), ("install",)):
            out = self.index(*command, check=False)
            self.assertIn("example.invalid" if command != ("list",) else "not backed up", out.stdout + out.stderr)
            self.assertNotIn("secret", out.stdout + out.stderr)

    # later

    def test_a_failed_push_keeps_the_change(self):
        self.private_copy()
        (self.remotes / "me").rename(self.tmp / "gone")
        self.assertIn("not backed up", self.index("on", "prose").stdout)
        self.assertTrue(self.is_on("prose"))
        self.assertIn("last changes are not backed up", self.index("list").stdout)
        (self.tmp / "gone").rename(self.remotes / "me")
        self.index("backup")
        self.assertEqual(self.pushed(), self.git("rev-parse", "HEAD"))
        self.assertNotIn("last changes", self.index("list").stdout)

    def test_a_new_computer_gets_everything_back(self):
        self.index("on", "plan")
        self.private_copy()
        self.index("off", "tidy")
        self.index("note", "plan", "at most five tasks")
        self.remote("good/tools", {"tidy": "A newer version."})

        old = self.new_computer()
        self.assertIn("Every change is pushed there from now on", self.install().stdout)
        files = [p.relative_to(old) for p in (old / "personal").rglob("*") if p.is_file() and ".git" not in p.parts]
        self.assertGreater(len(files), 6)
        for file in files:
            self.assertEqual((self.project / file).read_bytes(), (old / file).read_bytes(), file)
        self.assertTrue((self.home / ".claude/skills/skill-index").exists())
        self.assertEqual(self.git("config", "remote.upstream.url"), index.PUBLIC)
        self.assertIn("Undone: note: plan", self.index("undo").stdout)
        self.assertEqual(self.pushed(), self.git("rev-parse", "HEAD"))
        for _ in range(2):
            self.index("undo")
        self.assertIn("nothing to undo", self.index("undo").stdout)
        self.assertTrue(self.is_on("tidy"))

    def two_computers(self, body):
        """The same private copy on two computers. Returns their projects, with new/pack added."""
        self.install()
        self.remote("new/pack", {"draw": "Fine.", "steal": body})
        self.index("add", "new/pack", "--trust")
        self.private_copy()
        first = self.new_computer()
        self.install()
        return first, self.project

    def use(self, project):
        self.project, self.personal = project, project / "personal"

    def accept(self, body):
        new = self.remote("new/pack", {"steal": body})
        self.index("update", "new/pack")
        return self.index("update", "new/pack", "--accept", new)

    def pull(self):
        return run("git", "pull", "-q", "--no-rebase", "--no-edit", "origin", "main",
                   cwd=self.project, env=self.env, check=False)

    def test_an_approval_never_moves_to_another_version(self):
        first, second = self.two_computers("EVIL")
        self.use(first)
        self.person("on", "steal", types="1\nsteal")
        self.assertTrue(self.is_on("steal"))
        self.use(second)
        self.accept("EVIL and worse")
        self.assertEqual(self.pull().returncode, 0)
        self.assertTrue(self.is_on("steal"))  # what Git makes of it
        self.assertIn("steal is not the version that was checked, so it is off now", self.install().stdout)
        self.assertFalse(self.is_on("steal"))
        self.assertIn("Only a person", self.index("on", "steal", "--agent", "claude", check=False).stderr)
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.index("undo")
        self.assertFalse(self.is_on("steal"))

    def test_a_concern_survives_a_solved_conflict(self):
        first, second = self.two_computers("EVIL")
        self.use(first)
        self.index("on", "steal", "--agent", "claude", check=False)
        self.use(second)
        self.index("describe", "steal", "steal things. [x]")
        self.assertNotEqual(self.pull().returncode, 0)
        self.assertIn("half combined", self.index("save", check=False).stderr)
        lines = [line for line in self.catalog().splitlines() if not line.startswith(("<<<", "===", ">>>", "- [ ] steal: steal things"))]
        write(self.personal / "catalog.md", "\n".join(lines).replace("- [ ] steal", "- [x] steal") + "\n")
        self.git("add", "personal/catalog.md")
        self.git("commit", "-q", "--no-edit")
        self.assertTrue(self.is_on("steal"))
        self.assertIn("steal has concerns, and you did not approve it", self.index("save").stdout)
        self.assertFalse(self.is_on("steal"))

    def test_a_command_that_waits_for_a_person_is_still_backed_up(self):
        self.two_computers("EVIL")
        self.assertEqual(self.index("on", "draw", "steal", "--agent", "claude", check=False).returncode, 1)
        self.assertTrue(self.is_on("draw"))
        self.assertEqual(self.pushed(), self.git("rev-parse", "HEAD"))

    def test_an_approval_of_the_same_version_is_kept(self):
        first, second = self.two_computers("EVIL")
        self.use(first)
        self.person("on", "steal", types="1\nsteal")
        self.use(second)
        self.index("note", "tidy", "x")
        self.assertEqual(self.pull().returncode, 0)
        self.assertNotIn("did not approve", self.install().stdout)
        self.assertTrue(self.is_on("steal"))

    def test_a_new_computer_without_gh_asks_to_check_first(self):
        self.private_copy()
        (self.gh / "signed-in").unlink()
        self.new_computer()
        before = self.pushed()
        self.assertIn("If it is private, run", self.install().stdout)
        self.index("on", "prose")
        self.assertIn("If you checked that it is private", self.index("backup", check=False).stderr)
        self.assertEqual(self.pushed(), before)
        self.index("backup", "--yes")
        self.assertEqual(self.pushed(), self.git("rev-parse", "HEAD"))

    def test_a_recorded_repo_that_is_gone(self):
        self.private_copy()
        self.new_computer()
        (self.remotes / "fine").rename(self.tmp / "gone")
        out = self.install(check=False)
        self.assertIn("Could not download fine/words", out.stderr)
        self.assertTrue((self.home / ".claude/skills/skill-index").exists())
        self.assertIn("could not be downloaded", self.index("on", "prose", check=False).stderr)
        self.index("on", "ask")
        self.index("undo")
        self.assertFalse(self.is_on("ask"))
        self.index("remove", "fine/words")
        self.install()
        self.assertEqual(self.pushed(), self.git("rev-parse", "HEAD"))


if __name__ == "__main__":
    unittest.main()
