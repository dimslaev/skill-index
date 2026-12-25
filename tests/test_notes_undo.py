import unittest

from helpers import ROOT, ProjectCase, write


class NotesAndUndo(ProjectCase):
    def setUp(self):
        super().setUp()
        self.installed()

    def test_a_note_is_saved_and_added_to(self):
        self.index("note", "tidy", "never touch tests")
        self.index("note", "tidy", "ask", "before   deleting")
        self.assertEqual((self.personal / "notes/tidy.md").read_text(),
                         "# My notes for tidy\n\n- never touch tests\n- ask before deleting\n")
        self.assertIn("tidy: tidy code. (has notes)", self.index("list").stdout)
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_a_note_needs_a_real_skill(self):
        self.assertIn("no skill called nope", self.index("note", "nope", "x", check=False).stderr)
        self.assertEqual(self.index("note", "../../escape", "x", check=False).returncode, 1)

    def test_the_skill_says_notes_are_read_after_and_win(self):
        text = (ROOT / "skill/SKILL.md").read_text()
        self.assertLess(text.index("Read the file after the last"), text.index("personal/notes/<name>.md"))
        self.assertIn("A note wins", text)

    def test_undo_goes_back_one_change_at_a_time(self):
        start = self.catalog()
        self.index("on", "prose")
        self.index("note", "tidy", "never touch tests")
        self.assertIn("Undone: note: tidy", self.index("undo").stdout)
        self.assertFalse((self.personal / "notes/tidy.md").exists())
        self.assertTrue(self.is_on("prose"))
        self.assertIn("Undone: on: prose", self.index("undo").stdout)
        self.assertEqual(self.catalog(), start)
        self.assertIn("nothing to undo", self.index("undo").stdout)
        self.assertEqual(self.catalog(), start)

    def test_undo_after_new_changes(self):
        self.index("on", "prose")
        self.index("undo")
        self.index("on", "ask")
        self.index("undo")
        self.assertFalse(self.is_on("ask"))
        self.assertIn("nothing to undo", self.index("undo").stdout)

    def test_undo_keeps_the_authors_list(self):
        self.index("on", "prose")
        with open(self.personal / "authors.md", "a") as file:
            file.write("- github.com/new/repo\n")
        self.assertIn("Undone: on: prose", self.index("undo").stdout)
        self.assertIn("new/repo", (self.personal / "authors.md").read_text())
        self.assertFalse(self.is_on("prose"))

    def test_undo_takes_back_a_hand_edit(self):
        write(self.personal / "notes/tidy.md", "by hand\n")
        self.index("undo")
        self.assertFalse((self.personal / "notes/tidy.md").exists())


if __name__ == "__main__":
    unittest.main()
