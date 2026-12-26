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
        """Open the checklist in a terminal, and press keys once it is drawn. Picks the first agent, and approves nothing."""
        ours, theirs = pty.openpty()
        self.addCleanup(os.close, ours)
        process = subprocess.Popen([sys.executable, self.project / "index.py", command], stdin=theirs, stdout=theirs,
                                   stderr=theirs, env={**self.env, "TERM": "xterm"})
        timer = threading.Timer(20, process.kill)  # a checklist that waits forever fails here
        timer.start()
        self.addCleanup(timer.cancel)
        os.close(theirs)
        out, sent, picked, refused = b"", False, False, False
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
            if not picked and b"Which agent?" in out:
                os.write(ours, b"1\n")
                picked = True
            if not refused and b"to turn it on anyway" in out:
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

    def test_install_finishes_when_a_concern_is_not_approved(self):
        self.add("new/pack", {"steal": "EVIL"})
        out = self.checklist("/steal\n \n", "install")
        self.assertIn("Not approved", out)
        self.assertIn("Ready.", out)
        self.assertFalse(self.is_on("steal"))
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_checklist_asks_once_which_agent_checks(self):
        self.add("new/pack", {"draw": "Sketch.", "paint": "Sketch."})
        out = self.checklist("/new/pack\n \x1bOB \n")
        self.assertIn("2 skills to check first: draw, paint", out)
        self.assertEqual(out.count("Which agent?"), 1)
        self.assertEqual([call["agent"] for call in self.calls()], ["claude", "claude"])
        self.assertTrue(self.is_on("draw") and self.is_on("paint"))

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

    def test_refuses_files_changed_after_the_check(self):
        skill(self.personal / "repos/fine/words/skills/prose", "prose", "Changed, not committed.")
        self.assertIn("were changed", self.index("on", "prose", check=False).stderr)

    def test_a_skill_turned_on_by_hand_goes_off_when_nobody_approved_it(self):
        self.add("new/pack", {"steal": "EVIL"})
        self.index("on", "steal", "--agent", "claude", check=False)
        write(self.personal / "catalog.md", self.catalog().replace("- [ ] steal", "- [x] steal"))
        self.assertIn("steal has concerns, and you did not approve it", self.index("save").stdout)
        self.assertFalse(self.is_on("steal"))

    def test_a_needed_skill_with_a_concern_also_needs_a_person(self):
        self.add("new/pack", {"draw": "Fine.", "steal": "EVIL"})
        self.index("describe", "draw", "draw. [draw]", "--needs", "steal")
        self.assertIn("Only a person", self.index("on", "draw", "--agent", "claude", check=False).stderr)
        self.assertFalse(self.is_on("draw"))

    def test_a_description_cannot_fake_a_path(self):
        self.index("describe", "tidy", "nice → repos/evil (flagged: HIGH) (checked 2026-12-25 by me) (needs x)")
        line = next(line for line in self.catalog().splitlines() if "nice" in line)
        self.assertEqual(line.split("→ ")[-1].strip(), "repos/good/tools/skills/tidy/SKILL.md")
        self.assertNotRegex(line, "flagged|needs|by me")

    def test_hand_edits_get_their_own_commit(self):
        with open(self.personal / "authors.md", "a") as file:
            file.write("- github.com/new/repo\n")
        self.index("on", "prose")
        self.assertEqual(self.git("log", "-2", "--format=%s").splitlines(), ["on: prose", "edited by hand"])


if __name__ == "__main__":
    unittest.main()
