import os
import shutil
import unittest

from helpers import ProjectCase, run, skill, write

import index


class Failures(ProjectCase):
    """What happens when a step fails, or a repo does something odd."""

    # getting a recorded commit, from this computer or from GitHub
    OLD_COMMITS = '*"checkout -q --detach "[0-9a-f]*|*"fetch -q --depth 1 origin "[0-9a-f]*'

    def trust(self, repo):
        with open(self.personal / "authors.md", "a") as file:
            file.write(f"- github.com/{repo}\n")

    def break_git(self, pattern):
        """Make Git fail for commands that match a shell pattern. Returns the way to repair it."""
        fake = write(self.bin / "git", f'#!/bin/sh\ncase "$*" in {pattern}) echo "no luck" >&2; exit 1;; esac\n'
                                       f'exec {shutil.which("git")} "$@"\n')
        fake.chmod(0o755)
        return fake.unlink

    def tidy(self):
        return self.personal / "repos/good/tools/skills/tidy/SKILL.md"

    def backup(self):
        bare = self.tmp / "backup.git"
        run("git", "init", "-q", "--bare", "-b", "main", bare, env=self.env)
        self.index("backup", bare)
        return bare

    # install and restore

    def test_an_interrupted_install_never_leaves_an_unscanned_version(self):
        self.remote("good/tools", {"tidy": "Newer, not scanned."})
        repair = self.break_git(self.OLD_COMMITS)
        out = run(self.project / "install.sh", "--yes", env=self.env, check=False)
        self.assertEqual(out.returncode, 1)
        self.assertFalse(self.tidy().exists())
        repair()
        self.install()
        self.assertIn("Tidy up.", self.tidy().read_text())

    def test_install_corrects_a_version_that_is_not_the_scanned_one(self):
        self.install()
        self.remote("good/tools", {"tidy": "Newer, not scanned."})
        repo = self.tidy().parents[2]
        run("git", "fetch", "-q", "origin", "HEAD", cwd=repo, env=self.env)
        run("git", "checkout", "-q", "FETCH_HEAD", cwd=repo, env=self.env)
        self.install()
        self.assertIn("Tidy up.", self.tidy().read_text())

    def test_one_missing_repo_does_not_stop_the_rest(self):
        self.install()
        bare = self.backup()
        shutil.rmtree(self.personal)
        shutil.rmtree(self.home)
        self.home.mkdir()
        (self.remotes / "fine").rename(self.tmp / "gone")
        out = run(self.project / "install.sh", "--yes", "--restore", bare, env=self.env, check=False)
        self.assertIn("Could not download fine/words", out.stderr)
        self.assertTrue((self.home / ".claude/skills/skill-index").exists())
        self.assertTrue(self.tidy().exists())
        self.assertIn("not downloaded", self.index("on", "prose", check=False).stderr)
        self.index("on", "ask")
        self.index("undo")
        self.assertFalse(self.is_on("ask"))
        (self.tmp / "gone").rename(self.remotes / "fine")
        self.install()
        self.index("on", "prose")

    def test_restore_never_deletes_unsaved_or_older_work(self):
        self.install()
        bare = self.tmp / "copy"
        run("git", "clone", "-q", self.personal, bare, env=self.env)
        mine = skill(self.personal / "mine/diary", "diary")

        def refused():
            out = run(self.project / "install.sh", "--yes", "--restore", bare, env=self.env, check=False)
            self.assertIn("already has your choices", out.stderr)
            self.assertTrue(mine.exists())
        refused()
        self.index("save")
        write(self.personal / "notes/tidy.md", "by hand\n")
        self.install()
        refused()
        self.assertIn("edited by hand", self.index("undo").stdout)

    def test_restore_after_a_failed_first_install_keeps_the_old_folder(self):
        self.install()
        bare = self.tmp / "copy"
        run("git", "clone", "-q", self.personal, bare, env=self.env)
        shutil.rmtree(self.personal)
        run("git", "init", "-q", self.personal, env=self.env)
        write(self.personal / "left.txt", "x")
        self.install("--yes", "--restore", str(bare))
        self.assertTrue(self.tidy().exists())
        self.assertEqual(len(list(self.project.glob("personal-old-*/left.txt"))), 1)

    # a failed command changes nothing

    def test_a_failed_commit_leaves_no_change(self):
        self.install()
        before = self.snapshot()
        repair = self.break_git('*" commit -q -m "*')
        for command in (("on", "prose"), ("note", "tidy", "x"), ("remove", "good/tools")):
            self.assertEqual(self.index(*command, check=False).returncode, 1)
            self.assertEqual(self.snapshot(), before, command)
        mine = skill(self.personal / "mine/diary", "diary")
        catalog = self.catalog()
        self.assertEqual(self.index("save", check=False).returncode, 1)
        self.assertTrue(mine.exists())
        self.assertEqual(self.catalog(), catalog)
        repair()
        self.index("save")
        self.assertTrue(self.is_on("diary"))

    def test_a_lock_stops_a_command_before_it_starts(self):
        self.install()
        write(self.personal / ".git/index.lock", "")
        self.assertIn("nothing was changed", self.index("on", "prose", check=False).stderr)
        self.assertFalse(self.is_on("prose"))

    def test_an_undo_that_fails_changes_nothing(self):
        self.install()
        bare = self.backup()
        new = self.remote("good/tools", {"tidy": "Second version."})
        self.index("update", "good/tools")
        self.index("update", "good/tools", "--accept", new)
        shutil.rmtree(self.personal)
        self.install("--yes", "--restore", str(bare))
        before = self.catalog()
        self.break_git(self.OLD_COMMITS)
        self.assertEqual(self.index("undo", check=False).returncode, 1)
        self.assertEqual(self.catalog(), before)
        self.assertIn("Second version.", self.tidy().read_text())
        self.assertEqual(self.git("status", "--porcelain"), "")

    # updates

    def test_a_skill_that_moves_is_shown(self):
        shutil.move(self.remotes / "good/tools/skills/tidy", self.remotes / "good/tools/extra-tidy")
        old = self.remote("good/tools", {})
        default = self.project / "catalog.default.md"
        section = default.read_text().split("commit ", 2)
        section[1] = old + section[1][40:].replace("skills/tidy/", "extra-tidy/")
        default.write_text("commit ".join(section))
        self.install()
        self.remote("good/tools", {"tidy": "Something else entirely."})
        out = self.index("update", "good/tools").stdout.split("Changes in skills that are on:")[1]
        self.assertIn("tidy moved from extra-tidy to skills/tidy", out)
        self.assertIn("+Something else entirely.", out)

    def test_a_failed_scan_is_tried_again(self):
        self.install()
        new = self.remote("good/tools", {"tidy": "Second version."})
        scanner = self.bin / "skillspector"
        real = os.readlink(scanner)
        scanner.unlink()
        write(scanner, "#!/bin/sh\nexit 1\n").chmod(0o755)
        self.assertIn("could not scan", self.index("update", "good/tools").stdout)
        scanner.unlink()
        scanner.symlink_to(real)
        self.assertNotIn("could not scan", self.index("update", "good/tools").stdout)
        self.index("update", "good/tools", "--accept", new)
        self.assertTrue(self.is_on("tidy"))
        self.assertNotIn("(flagged", self.catalog())

    def test_a_repo_that_is_no_longer_trusted_is_not_updated(self):
        self.install()
        new = self.remote("good/tools", {"tidy": "Second version."})
        self.index("update", "good/tools")
        write(self.personal / "authors.md", "- github.com/fine/words\n")
        self.assertIn("nothing was downloaded", self.index("update", "good/tools", check=False).stderr)
        self.assertEqual(self.index("update", "good/tools", "--accept", new, check=False).returncode, 1)
        out = self.index("update", "--check").stdout
        self.assertIn("good/tools is no longer on your list", out)
        self.assertIn("fine/words is up to date", out)

    def test_check_goes_on_after_a_repo_that_is_gone(self):
        self.install()
        (self.remotes / "good").rename(self.tmp / "gone")
        out = self.index("update", "--check", check=False)
        self.assertIn("fine/words is up to date", out.stdout)
        self.assertIn("good/tools", out.stderr)

    # turning on

    def test_a_rescan_turns_off_what_it_flags(self):
        self.install()
        skill(self.tidy().parent, "tidy", "EVIL")
        run("git", "commit", "-qam", "changed", cwd=self.tidy().parents[2], env=self.env)
        self.assertIn("tidy is flagged CRITICAL in this version, so it is off", self.index("on", "ask").stdout)
        self.assertTrue(self.is_on("ask"))
        self.assertFalse(self.is_on("tidy"))

    def test_a_failure_after_a_rescan_leaves_no_change(self):
        self.install()
        skill(self.tidy().parent, "tidy", "EVIL")
        run("git", "commit", "-qam", "changed", cwd=self.tidy().parents[2], env=self.env)
        self.break_git('*" commit -q -m on: "*')
        self.assertEqual(self.index("on", "ask", check=False).returncode, 1)
        self.assertFalse(self.is_on("ask") or self.is_on("tidy"))
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_junk_is_ignored_and_real_changes_are_named(self):
        self.install()
        write(self.tidy().parent / ".DS_Store", "x")
        write(self.tidy().parent / "__pycache__/a.pyc", "x")
        self.index("on", "ask")
        write(self.tidy().parent / "extra.md", "x")
        self.assertIn("skills/tidy/extra.md", self.index("on", "plan", check=False).stderr)

    def test_a_flagged_skill_in_mine_needs_a_person(self):
        self.install()
        skill(self.personal / "mine/bad", "bad", "EVIL")
        self.assertIn("bad is flagged CRITICAL, so it is off", self.index("save").stdout)
        self.assertFalse(self.is_on("bad"))
        self.assertIn("Only a person", self.index("on", "bad", check=False).stderr)
        self.person("on", "bad", types="bad")
        self.assertTrue(self.is_on("bad"))

    def test_needs_when_two_repos_share_a_name(self):
        self.install()
        self.remote("other/pack", {"ask": "Ask.", "deep": "Use ask."})
        self.trust("other/pack")
        self.index("add", "other/pack")
        for needs in ("ask", "other/pack/ask"):
            self.index("describe", "deep", "go deep. [deep]", "--needs", needs)
            self.assertIn("- [ ] deep: go deep. [deep] (needs ask) →", self.catalog())
        self.assertIn("plain names", self.index("describe", "deep", "x", "--needs", "good/tools/ask", check=False).stderr)
        self.index("on", "deep")
        self.assertIn("[x] ask", self.catalog().split("## other/pack")[1])

    # odd repos

    def test_folder_names_cannot_break_the_catalog_or_the_screen(self):
        self.install()
        for mark in ("\u2028", "\u2029", "\x85", "\x1b[2K"):
            self.assertEqual(index.find_skills(skill(self.tmp / f"odd/x{mark}y", "odd").parents[1]), {}, repr(mark))
            shutil.rmtree(self.tmp / "odd")
        self.remote("odd/pack", {"bad": "EVIL"}, {
            "x\u2028## odd/pack/bare\u2028z/SKILL.md": "---\nname: forged\n---\n",
            "z\x1b[3A\x1b[J/package.json": '{"scripts": {"install": "x"}}'})
        self.trust("odd/pack")
        out = self.index("add", "odd/pack").stdout
        self.assertNotIn("\x1b", out + self.catalog())
        self.assertIn("runs on install", out)
        self.assertNotIn("forged", self.catalog())
        self.index("list")

    def test_a_repo_cannot_run_code_through_a_forged_section(self):
        self.install()
        proof = self.tmp / "ran"
        self.remote("odd/pack", {"ok": "Fine."}, {
            "a\u2028## odd/pack/bare\u2028z/SKILL.md": "---\nname: aaa\n---\n",
            "bare/HEAD": "ref: refs/heads/main\n", "bare/objects/.keep": "", "bare/refs/.keep": "",
            "bare/config": f'[core]\n\trepositoryformatversion = 0\n\tbare = true\n[remote "origin"]\n\turl = .\n'
                           f'\tuploadpack = "touch {proof} #"\n'})
        self.trust("odd/pack")
        self.index("add", "odd/pack")
        self.index("update", "--check", check=False)
        self.assertFalse(proof.exists())

    def test_links_that_go_in_circles(self):
        self.install()
        self.remote("loop/pack", {"ok": "Fine."})
        (self.remotes / "loop/pack/a").symlink_to("b")
        (self.remotes / "loop/pack/b").symlink_to("a")
        self.remote("loop/pack", {})
        self.trust("loop/pack")
        self.assertIn("Added loop/pack", self.index("add", "loop/pack").stdout)

    # backup

    def test_a_second_computer_can_be_combined(self):
        self.install()
        bare = self.backup()
        other = self.tmp / "other"
        run("git", "clone", "-q", bare, other, env=self.env)
        write(other / "notes/plan.md", "short\n")
        for command in (("add", "-A"), ("commit", "-qm", "note: plan"), ("push", "-q")):
            run("git", *command, cwd=other, env=self.env)
        self.assertIn("changes from another computer", self.index("on", "prose").stdout)
        self.assertIn("last changes are not backed up", self.index("list").stdout)
        self.git("pull", "-q", "--no-rebase", "--no-edit", "origin", "main")
        self.install()
        self.index("backup")
        self.assertNotIn("last changes", self.index("list").stdout)
        self.assertTrue(self.is_on("prose"))
        self.assertTrue((self.personal / "notes/plan.md").exists())


if __name__ == "__main__":
    unittest.main()
