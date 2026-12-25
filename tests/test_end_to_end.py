import unittest

from helpers import ProjectCase, skill


class EndToEnd(ProjectCase):
    def test_choose_skills_and_make_them_mine(self):
        self.install()
        start = self.snapshot()
        self.assertIn("tidy", self.index("list").stdout)
        self.index("on", "plan")
        self.index("off", "tidy")
        self.index("note", "plan", "at most five tasks")
        skill(self.personal / "mine/release-notes", "release-notes", "Write them.", "Write release notes.")
        self.index("save")

        self.install()  # a second install keeps every choice
        self.assertEqual([self.is_on(n) for n in ("plan", "ask", "tidy", "release-notes")], [True, True, False, True])
        self.assertIn("five tasks", (self.personal / "notes/plan.md").read_text())
        for line in self.catalog().splitlines():
            if line.startswith("- [x]"):
                self.assertTrue((self.personal / line.split("→ ")[-1]).exists(), line)

        for _ in range(4):
            self.assertIn("Undone", self.index("undo").stdout)
        self.assertIn("nothing to undo", self.index("undo").stdout)
        after = {k: v for k, v in self.snapshot().items() if v is not False}
        self.assertEqual(after, {k: v for k, v in start.items() if v is not False})


if __name__ == "__main__":
    unittest.main()
