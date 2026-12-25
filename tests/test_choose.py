import os
import pty
import subprocess
import sys
import threading
import unittest

from helpers import ProjectCase, skill, write


class Choose(ProjectCase):
    def setUp(self):
        super().setUp()
        self.installed()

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

    def checklist(self, keys, command="choose"):
        """Open the checklist in a terminal, and press keys once it is drawn. Approves no flagged skill."""
        ours, theirs = pty.openpty()
        self.addCleanup(os.close, ours)
        process = subprocess.Popen([sys.executable, self.project / "index.py", command], stdin=theirs, stdout=theirs,
                                   stderr=theirs, env={**self.env, "TERM": "xterm"})
        timer = threading.Timer(20, process.kill)  # a checklist that waits forever fails here
        timer.start()
        self.addCleanup(timer.cancel)
        os.close(theirs)
        out, sent, refused = b"", False, False
        while True:
            try:
                data = os.read(ours, 4096)
            except OSError:  # how Linux says the other side closed
                break
            if not data:
                break
            out += data
            if not sent and b"q cancel" in out:
                os.write(ours, keys.encode())
                sent = True
            if not refused and b"to approve" in out:
                os.write(ours, b"\n")
                refused = True
        self.assertEqual(process.wait(), 0, out)
        return out.decode()

    def test_checklist_saves_ons_and_offs_as_one_change(self):
        before = self.catalog()
        # the first match for "tidy code" is on, the one for "make a plan" is off and needs ask
        out = self.checklist("/tidy code\n \x1b/make a plan\n \n")
        self.assertIn("On: plan, ask", out)
        self.assertIn("Off: tidy", out)
        self.assertEqual([self.is_on(n) for n in ("ask", "plan", "tidy", "prose")], [True, True, False, False])
        self.assertEqual(self.git("log", "-1", "--format=%s"), "on: plan, ask; off: tidy")
        self.index("undo")
        self.assertEqual(self.catalog(), before)

    def test_checklist_can_be_cancelled(self):
        before = self.catalog()
        for keys in (" q", " \x03", "\n"):
            self.assertIn("Nothing was changed", self.checklist(keys))
        self.assertEqual(self.catalog(), before)

    def test_install_ends_with_the_checklist(self):
        out = self.checklist("/prose\n \n", "install")
        self.assertIn("On: prose", out)
        self.assertIn("Ready.", out)
        self.assertTrue(self.is_on("prose"))

    def test_install_finishes_when_a_flagged_skill_is_not_approved(self):
        self.remote("new/pack", {"steal": "EVIL"})
        self.trust("new/pack")
        self.index("add", "new/pack")
        before = self.catalog()
        out = self.checklist("/steal\n \n", "install")
        self.assertIn("Not approved", out)
        self.assertIn("Ready.", out)
        self.assertEqual(self.catalog(), before)
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_checklist_needs_a_terminal(self):
        self.assertIn("needs a terminal", self.index("choose", check=False).stderr)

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
