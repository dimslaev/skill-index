import re
import subprocess
import unittest

from helpers import ROOT, ProjectCase

import index
import run_prompts

SKILL = (ROOT / "skill/SKILL.md").read_text()


class SearchSkill(ProjectCase):
    def test_its_link_leads_to_the_catalog(self):
        self.installed()
        for folder in (".claude/skills", ".agents/skills", ".freehand/skills"):
            real = subprocess.run(["readlink", "-f", self.home / folder / "skill-index"],
                                  capture_output=True, text=True).stdout.strip()
            self.assertEqual(real, str(self.project / "skill"))
        self.assertTrue((self.project / "personal/catalog.md").exists())

    def test_its_commands_find_the_right_lines(self):
        self.installed()
        commands = re.findall(r"grep -E [^\n`]*catalog\.md", SKILL)
        self.assertGreaterEqual(len(commands), 2)
        listing, named = commands[0], next(c for c in commands if "NAME" in c)

        def lines(command):
            command = command.replace("<project>", str(self.project)).replace("NAME", "plan")
            return subprocess.run(command, shell=True, capture_output=True, text=True).stdout.splitlines()

        self.assertEqual([line.split(":")[0] for line in lines(listing)], ["- [x] tidy"])
        self.assertEqual([line.split(":")[0] for line in lines(named)], ["- [ ] plan"])

    def test_no_fixed_paths(self):
        self.assertNotRegex(SKILL, r"(~|/home|/Users)/")


class Prompts(unittest.TestCase):
    def test_there_are_15_and_the_skills_exist(self):
        prompts = run_prompts.read_prompts()
        self.assertEqual(len(prompts), 15)
        _, sections = index.parse((ROOT / "catalog.default.md").read_text())
        names = {s.name: s.on for section in sections for s in section.skills}
        for _, _, kind, skills in prompts:
            for name in skills:
                self.assertIn(name, names)
                self.assertFalse(kind == "use" and not names[name] and name not in run_prompts.EXTRA_ON, name)
                self.assertFalse(kind == "off" and (names[name] or name in run_prompts.EXTRA_ON), name)
        used = {name for _, _, kind, skills in prompts if kind in ("use", "ask") for name in skills}
        self.assertLessEqual({name for name in names if names[name]} - {"grilling", "plain-english", "less-is-more"} | set(run_prompts.EXTRA_ON), used)

    def test_the_judge(self):
        paths = {"a": "repos/x/y/a/SKILL.md", "b": "repos/x/y/b/SKILL.md"}

        def judge(kind, skills, found, opened, text):
            return run_prompts.judge(kind, skills, found, [paths[o] for o in opened], text, paths, {"a": {"b"}})[0]

        self.assertTrue(judge("use", ["a"], True, "a", "Using a."))
        self.assertTrue(judge("use", ["a"], True, "ab", "Using **a**"))
        self.assertTrue(run_prompts.judge("use", ["a"], True, ["cd /r/y && cat a/SKILL.md"], "Using a", paths, {})[0])
        self.assertFalse(run_prompts.judge("use", ["a"], True, ["cat not-a/SKILL.md"], "Using a", paths, {})[0])
        self.assertFalse(judge("use", ["a"], False, "a", "Using a."))
        self.assertFalse(judge("use", ["a"], True, "a", "Done."))
        self.assertFalse(judge("use", ["a"], True, "", "Using a."))
        self.assertFalse(judge("use", ["b"], True, "ab", "Using b."))
        self.assertTrue(judge("none", [], False, "", "Canberra"))
        self.assertFalse(judge("none", [], True, "a", "Using a."))
        self.assertTrue(judge("off", ["a"], True, "", "a is off. Turn it on?"))
        self.assertFalse(judge("off", ["a"], True, "a", "a is off. Turn it on?"))
        self.assertTrue(judge("ask", ["a", "b"], True, "", "a or b?"))
        self.assertFalse(judge("ask", ["a", "b"], True, "", "Only a?"[:-1]))


if __name__ == "__main__":
    unittest.main()
