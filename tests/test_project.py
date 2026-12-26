import os
import shutil
import signal
import subprocess
import sys
import time
import unittest

from helpers import PUBLIC, ProjectCase, run, skill, write

import index


class OneRepo(ProjectCase):
    """Choices and project files share one Git repo. Commands only ever touch personal/."""

    def test_other_files_are_never_committed_or_lost(self):
        self.installed()
        write(self.project / "README.md", "# Staged\n")
        write(self.project / "new.txt", "staged\n")
        self.git("add", "README.md", "new.txt")
        write(self.project / "README.md", "# Staged\n\nNot staged\n")
        write(self.project / "draft.txt", "untracked\n")
        (self.project / "skill/SKILL.md").unlink()

        def others():
            return (self.git("diff", "--cached"), self.git("diff"), self.git("status", "--porcelain"),
                    (self.project / "README.md").read_text(), (self.project / "draft.txt").read_text())
        before, start = others(), self.git("rev-parse", "HEAD")
        self.assertIn("MM README.md\nA  new.txt\n D skill/SKILL.md\n?? draft.txt", before[2])

        new = self.remote("good/tools", {"tidy": "Second version."})
        self.remote("new/pack", {"draw": "Fine."})
        self.trust("new/pack")
        write(self.gh / "signed-in", "")
        commands = (("save",), ("on", "plan"), ("note", "tidy", "x"), ("undo",), ("off", "tidy"), ("add", "new/pack"),
                    ("remove", "new/pack"), ("update", "good/tools", "--agent", "claude"), ("update", "good/tools", "--accept", new),
                    ("describe", "tidy", "tidy. [x]"), ("undo",), ("install", "--yes"),
                    ("backup", "--yes"), ("list",), ("undo",))
        for command in commands:
            self.index(*command)
            self.assertEqual(others(), before, command)
        repair = self.break_git('*" commit -q "*')
        for command in (("on", "prose"), ("note", "tidy", "y"), ("remove", "good/tools"), ("undo",), ("off", "nope")):
            self.assertEqual(self.index(*command, check=False).returncode, 1, command)
            self.assertEqual(others(), before, command)
        repair()
        changed = set(self.git("log", "--format=", "--name-only", f"{start}..HEAD").splitlines())
        self.assertEqual({name.split("/")[0] for name in changed}, {"personal"})

    def test_what_the_user_edits_during_a_failed_command_is_kept(self):
        self.installed()
        self.add("new/pack", {"draw": "Fine."})
        before = self.catalog()
        agent = self.bin / "claude"
        agent.unlink()
        write(agent, f'#!/bin/sh\necho "- github.com/late/edit" >> "{self.personal}/authors.md"\nexit 1\n').chmod(0o755)
        self.break_git('*" -m check: "*')
        self.assertEqual(self.index("on", "draw", "--agent", "claude", check=False).returncode, 1)
        self.assertIn("late/edit", (self.personal / "authors.md").read_text())
        self.assertEqual(self.catalog(), before)

    def test_only_the_projects_own_git_repo_counts(self):
        other = self.tmp / "other"
        run("git", "init", "-q", other, env=self.env)
        self.env.update(GIT_DIR=str(other / ".git"), GIT_WORK_TREE=str(other), GIT_INDEX_FILE=str(other / "index"))
        self.install()
        self.index("on", "prose")
        for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
            del self.env[name]
        self.assertEqual(self.git("log", "-2", "--format=%s"), "on: prose\ninstall")
        self.assertEqual(run("git", "for-each-ref", cwd=other, env=self.env).stdout, "")

    def test_a_user_who_signs_commits_is_never_asked_to(self):
        for key, value in (("commit.gpgsign", "true"), ("gpg.program", "false")):  # a signing program that always fails
            run("git", "config", "--global", key, value, env=self.env)
        self.install()
        self.index("on", "prose")
        self.assertEqual(self.git("log", "-1", "--format=%s"), "on: prose")

    def test_a_download_without_git_is_refused(self):
        shutil.rmtree(self.project / ".git")
        run("git", "init", "-q", self.tmp, env=self.env)  # an unrelated repo around it
        for broken in (False, True):
            if broken:
                (self.project / ".git").mkdir()
            out = self.install(check=False)
            self.assertIn("a Git repo of its own", out.stderr)
            self.assertFalse(self.personal.exists())
        self.assertEqual(run("git", "-C", self.tmp, "for-each-ref", env=self.env).stdout, "")

    def test_a_broken_clone_never_leads_to_the_project(self):
        self.installed()
        head = self.git("rev-parse", "HEAD")
        shutil.rmtree(self.personal / "repos/good/tools/.git")
        self.install()
        self.assertEqual(self.git("rev-parse", "HEAD"), head)
        self.assertTrue((self.personal / "repos/good/tools/.git").exists())
        self.index("on", "ask")

    def test_the_old_layout_is_explained(self):
        run("git", "init", "-q", self.personal, env=self.env)
        for command in (("install",), ("list",), ("on", "tidy")):
            out = self.index(*command, check=False)
            self.assertEqual(out.returncode, 1)
            self.assertIn("older version", out.stderr)

    def test_deleted_choices_come_back(self):
        self.installed()
        self.index("on", "prose")
        self.index("note", "tidy", "x")
        shutil.rmtree(self.personal)
        self.assertIn("Run ", self.index("on", "ask", check=False).stderr)
        self.assertIn("they are back", self.install().stdout)
        self.assertTrue(self.is_on("prose"))
        self.assertTrue((self.personal / "notes/tidy.md").exists())
        self.assertIn("Undone: note: tidy", self.index("undo").stdout)

    # project updates

    def update_project(self, remote):
        self.publish({"README.md": f"# Newer, from {remote}\n", "catalog.default.md": f"# Skills {remote}\n"})
        self.git("pull", "-q", "--no-rebase", "--no-edit", remote, "main")
        self.assertEqual((self.project / "README.md").read_text(), f"# Newer, from {remote}\n")

    def test_a_project_update_keeps_choices_and_undo_works(self):
        self.installed()
        for remote in ("origin", "upstream"):
            with self.subTest(remote):
                if remote == "upstream":
                    self.private_copy()
                self.index("on", "prose")
                self.index("note", "tidy", "x")
                before = self.catalog()
                self.update_project(remote)
                self.install()
                self.assertEqual(self.catalog(), before)
                self.assertIn("Undone: note: tidy", self.index("undo").stdout)
                self.assertIn("Undone: on: prose", self.index("undo").stdout)
                self.assertFalse(self.is_on("prose") or (self.personal / "notes/tidy.md").exists())
                self.assertIn(remote, (self.project / "README.md").read_text())
        self.assertIn("nothing to undo", self.index("undo").stdout)
        self.assertEqual(self.pushed(), self.git("rev-parse", "HEAD"))

    def test_undo_when_two_computers_were_combined(self):
        self.installed()
        self.private_copy()
        first = self.new_computer()
        self.install()
        self.index("off", "tidy")
        self.index("note", "ask", "from two")
        run(sys.executable, first / "index.py", "on", "prose", env=self.env)
        run("git", "pull", "-q", "--no-rebase", "--no-edit", "origin", "main", cwd=first, env=self.env)
        self.project, self.personal = first, first / "personal"

        def state():
            return {"off: tidy": not self.is_on("tidy"), "on: prose": self.is_on("prose"),
                    "note: ask": (self.personal / "notes/ask.md").exists()}
        expected = {"off: tidy": True, "on: prose": True, "note: ask": True}
        self.assertEqual(state(), expected)
        for _ in range(3):  # each takes back one change and leaves the other computer's alone
            undone = self.index("undo").stdout.strip()[len("Undone: "):]
            self.assertTrue(expected[undone])
            expected[undone] = False
            self.assertEqual(state(), expected)
        self.assertIn("nothing to undo", self.index("undo").stdout)

    def test_undo_on_a_shallow_clone(self):
        self.installed()
        self.index("on", "prose")
        self.private_copy()
        self.project.rename(self.tmp / "old")
        run("git", "clone", "-q", "--depth", "1", f"file://{self.remotes}/me/my-skill-index", self.project, env=self.env)
        self.install()
        self.assertIn("nothing to undo", self.index("undo").stdout)
        self.assertTrue(self.is_on("prose"))

    # stopped halfway

    def stop(self, pattern, *command):
        """Stop a command, like an agent's time limit does, while Git runs something that matches."""
        real = shutil.which("git")
        fake = write(self.bin / "git", f'#!/bin/sh\ncase "$*" in {pattern})\n  {real} "$@"; touch "{self.tmp}/there"; sleep 60;;\n'
                                       f'esac\nexec {real} "$@"\n')
        fake.chmod(0o755)
        process = subprocess.Popen([sys.executable, self.project / "index.py", *command], env=self.env,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        for _ in range(400):
            if (self.tmp / "there").exists():
                break
            time.sleep(0.05)
        fake.unlink()
        process.send_signal(signal.SIGTERM)
        self.assertNotEqual(process.wait(30), 0)
        try:
            os.killpg(process.pid, signal.SIGKILL)  # the sleep above
        except ProcessLookupError:
            pass
        (self.tmp / "there").unlink()

    def test_a_stopped_download_leaves_nothing_in_place(self):
        self.remote("good/tools", {"tidy": "Newer, not checked."})
        self.stop('*" fetch "*tools*', "install")
        self.assertEqual([p.name for p in (self.personal / "repos").iterdir()], [])
        self.install()
        self.assertIn("Tidy up.", (self.personal / "repos/good/tools/skills/tidy/SKILL.md").read_text())

    def test_a_stopped_update_goes_back(self):
        self.installed()
        before = self.snapshot()
        new = self.remote("good/tools", {"tidy": "Second version."})
        self.index("update", "good/tools", "--agent", "claude")
        self.stop('*" checkout "*', "update", "good/tools", "--accept", new)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.git("status", "--porcelain"), "")

    # repos on disk

    def test_edits_in_a_clone_are_never_lost(self):
        self.installed()
        path = self.personal / "repos/good/tools"
        write(path / "skills/tidy/mine.md", "my edit")
        new = self.remote("good/tools", {"tidy": "Second version."})
        self.index("update", "good/tools", "--agent", "claude")
        self.assertIn("changes of yours", self.index("update", "good/tools", "--accept", new, check=False).stderr)
        self.assertEqual((path / "skills/tidy/mine.md").read_text(), "my edit")
        self.assertNotIn(new, self.catalog())
        out = self.index("remove", "good/tools").stdout
        self.assertIn("You changed files", out)
        kept = self.personal / "repos/.removed/good/tools/skills/tidy/mine.md"
        self.assertEqual(kept.read_text(), "my edit")
        self.assertFalse(path.exists())

    def test_a_commit_in_a_clone_is_kept_as_a_branch(self):
        self.installed()
        path = self.personal / "repos/good/tools"
        skill(path / "skills/tidy", "tidy", "My own version.")
        run("git", "commit", "-qam", "mine", cwd=path, env=self.env)
        self.assertIn("a version of yours", self.install().stdout)
        self.assertIn("Tidy up.", (path / "skills/tidy/SKILL.md").read_text())
        self.assertIn("My own version.", run("git", "log", "--branches", "-p", cwd=path, env=self.env).stdout)


class Hook(ProjectCase):
    """Accidents by hand: nobody can `git push` choices to the public project."""

    def setUp(self):
        super().setUp()
        self.project.rename(self.tmp / "my project")
        self.project = self.tmp / "my project"
        self.personal = self.project / "personal"
        self.hook = self.project / ".git/hooks/pre-push"

    def push(self, *args):
        return run("git", "push", "-q", *args, cwd=self.project, env=self.env, check=False)

    def test_choices_are_not_pushed_to_the_public_project(self):
        self.install()
        for args in (("origin", "HEAD:main"), ("origin", "HEAD:refs/heads/mine"), ("--all", "origin"),
                     (f"{index.PUBLIC}", "HEAD:main"), ("https://github.com/dimslaev/skill-index/", "HEAD:x")):
            out = self.push(*args)
            self.assertIn("would make your choices in personal/ public", out.stderr, args)
        # also when they were deleted later
        self.git("rm", "-rq", "--cached", "personal")
        self.git("commit", "-qm", "gone")
        self.assertIn("would make your choices", self.push("origin", "HEAD:main").stderr)

    def test_other_pushes_work(self):
        self.install()
        self.git("checkout", "-q", "-b", "fix", "origin/main")
        write(self.project / "README.md", "# Better\n")
        self.git("commit", "-qam", "docs: better")
        self.assertEqual(self.push("origin", "fix").returncode, 0)
        self.assertEqual(self.push("origin", ":fix").returncode, 0)
        self.git("checkout", "-q", "main")
        bare = self.tmp / "elsewhere"
        run("git", "init", "-q", "--bare", bare, env=self.env)
        self.assertEqual(self.push(bare, "HEAD:main").returncode, 0)

    def test_it_knows_every_way_to_write_the_address(self):
        self.install()
        line = f"refs/heads/main {self.git('rev-parse', 'HEAD')} refs/heads/main {'0' * 40}\n"

        def refuses(address):
            return subprocess.run([self.hook, "x", address], cwd=self.project, env=self.env, input=line, text=True,
                                  capture_output=True).returncode == 1
        for address in ("git@github.com:dimslaev/skill-index.git", "ssh://git@github.com/dimslaev/skill-index",
                        "https://GitHub.com/Dimslaev/Skill-Index.git/", "https://github.com/dimslaev/skills-index"):  # its old name
            self.assertTrue(refuses(address), address)
        for address in ("git@github.com:me/skill-index.git", "https://github.com/dimslaev/skill-index-2"):
            self.assertFalse(refuses(address), address)

    def test_after_the_private_copy_upstream_cannot_be_pushed_to(self):
        self.install()
        self.private_copy()
        self.hook.unlink()
        self.assertIn("never-push", self.push("upstream", "HEAD:main").stderr)
        self.assertEqual(self.push("origin", "HEAD:main").returncode, 0)

    def test_an_existing_hook_is_kept(self):
        write(self.hook, "#!/bin/sh\nexit 0\n")
        self.assertIn("hook of your own, so nothing stops", self.install().stdout)
        self.index("save")
        self.assertEqual(self.hook.read_text(), "#!/bin/sh\nexit 0\n")

    def test_our_hook_is_updated_with_the_project(self):
        self.install()
        first = self.hook.read_text()
        for number, command in enumerate(("save", "install")):
            newer = f"{first}# version {number}\n"
            self.publish({"hooks/pre-push": newer})
            self.git("pull", "-q", "--no-rebase", "--no-edit", "origin", "main")
            self.assertNotIn("so nothing stops", self.index(command).stdout)
            self.assertEqual(self.hook.read_text(), newer)
        self.assertIn("would make your choices", self.push("origin", "HEAD:main").stderr)
        # ours, but with a line of the user's
        write(self.hook, f"{first}./my-checks\n")
        self.assertIn("so nothing stops", self.install().stdout)
        self.assertEqual(self.hook.read_text(), f"{first}./my-checks\n")

    def test_a_shared_hooks_folder_is_left_alone(self):
        shared = self.tmp / "hooks"
        shared.mkdir()
        self.git("config", "core.hooksPath", str(shared))
        self.assertIn("core.hooksPath", self.install().stdout)
        self.assertEqual(list(shared.iterdir()), [])
        self.assertFalse(self.hook.exists())

    def test_the_test_would_notice_a_leak(self):
        self.install()
        self.hook.unlink()
        self.push("origin", "HEAD:main")
        with self.assertRaises(AssertionError):
            self.assert_nothing_public()
        shutil.rmtree(self.remotes / PUBLIC)
        run("git", "init", "-q", "--bare", self.remotes / PUBLIC, env=self.env)


if __name__ == "__main__":
    unittest.main()
