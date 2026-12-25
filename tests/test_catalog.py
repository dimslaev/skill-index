import re
import subprocess
import unittest

from helpers import ROOT, TempCase, skill, write

import index

ON = {"deslop", "humanizer", "grill-me", "code-review-and-quality", "planning-and-task-breakdown",
      "typescript-best-practices", "grilling", "principle-type-system-discipline", "principle-boundary-discipline"}


class Format(unittest.TestCase):
    TEXT = ("# Skills\n\n## a/b\ncommit " + "1" * 40 + ", scanned 2026-12-25, nothing serious\nAI review: fine.\n\n"
            "- [x] one: does one. [x, y] (needs two, three) (flagged: HIGH) → repos/a/b/one/SKILL.md\n"
            "- [ ] two: does two (really). One → one. [z] → repos/a/b/two/SKILL.md\n")

    def test_reads_and_writes_the_same_text(self):
        head, sections = index.parse(self.TEXT)
        self.assertEqual(index.render(head, sections), self.TEXT)
        one, two = sections[0].skills
        self.assertEqual((one.on, one.needs, one.flag), (True, ["two", "three"], "HIGH"))
        self.assertEqual((two.on, two.needs, two.flag, two.text), (False, [], "", "does two (really). One → one. [z]"))
        self.assertTrue(sections[0].scanned)

    def test_other_line_ends_do_not_start_a_new_line(self):
        odd = self.TEXT.replace("AI review: fine.", "AI review: fine.\u2028## c/d\x85## e/f\r## g/h\x0b")
        self.assertEqual([s.repo for s in index.parse(odd)[1]], ["a/b"])

    def test_a_section_has_to_be_a_repo_at_a_commit(self):
        for name in ("mine", "../b", "a/..", "a/b/c", "https://github.com/a/b", "a/b.git", " a/b", ".removed/a", "a/b "):
            with self.assertRaisesRegex(index.Stop, "line 3 is not a repo", msg=name):
                index.parse(self.TEXT.replace("## a/b", f"## {name}"))
        with self.assertRaisesRegex(index.Stop, "no commit"):
            index.parse("# x\n## a/b\nAI review: fine.\n")

    def test_a_bad_line_is_reported(self):
        with self.assertRaisesRegex(index.Stop, "line 3"):
            index.parse("# x\n## a/b\n- [x] broken")


class Default(unittest.TestCase):
    """catalog.default.md, as shipped."""

    def setUp(self):
        self.text = (ROOT / "catalog.default.md").read_text()
        self.authors = (ROOT / "authors.default.md").read_text()
        self.head, self.sections = index.parse(self.text)
        self.skills = [s for section in self.sections for s in section.skills]

    def test_every_repo_has_its_facts(self):
        self.assertEqual({s.repo for s in self.sections}, {
            "addyosmani/agent-skills", "mattpocock/skills", "blader/humanizer",
            "cursor/plugins", "louisfb01/oreilly-skills", "obra/superpowers"})
        for section in self.sections:
            self.assertTrue(section.commit and section.scanned, section.repo)
            self.assertRegex("\n".join(section.info), r"(?m)^AI review: ")

    def test_every_default_author_is_trusted(self):
        listed = set(filter(None, map(index.AUTHOR.fullmatch, self.authors.splitlines())))
        self.assertEqual(len(listed), self.authors.count("\n- "))
        self.assertLessEqual({s.repo.split("/")[0] for s in self.sections}, {match[1] for match in listed})

    def test_the_right_skills_are_on(self):
        self.assertEqual({s.name for s in self.skills if s.on}, ON)
        for skill in self.skills:
            if skill.on:
                self.assertLessEqual(set(skill.needs), ON)

    def test_no_flagged_or_undescribed_skill_ships(self):
        for section in self.sections:
            left_out = re.findall(r"([a-z0-9-]+) \((?:HIGH|CRITICAL)\)", section.info[0])
            self.assertFalse(set(left_out) & {s.name for s in section.skills})
        for skill in self.skills:
            self.assertFalse(skill.flag)
            self.assertNotIn("not described yet", skill.text)
            self.assertRegex(skill.text, r"\[.+\]$", skill.name)

    def test_unflagged_high_findings_are_named(self):
        named = [(section, name) for section in self.sections if index.BELOW in section.info[0]
                 for name in section.info[0].partition(index.BELOW)[2].split(", ")]
        self.assertEqual(len(named), 28)
        for section, name in named:
            self.assertIn(name, [s.name for s in section.skills])

    def test_names_are_unique_per_repo_and_paths_complete(self):
        for section in self.sections:
            names = [s.name for s in section.skills]
            self.assertEqual(len(names), len(set(names)))
            for skill in section.skills:
                self.assertTrue(skill.path.startswith(f"repos/{section.repo}/") and skill.path.endswith("/SKILL.md"))

    def test_skills_that_do_the_same_job_name_each_other(self):
        """`Same job as a, b.` is what makes the agent ask, so every name has to be right, on every line."""
        by_name, groups = {}, {}
        for section in self.sections:
            for skill in section.skills:
                by_name.setdefault(skill.name, []).append(f"{section.repo}/{skill.name}")
        for section in self.sections:
            for skill in section.skills:
                marks = re.findall(r"\bSame job as (.+?)\. \[", skill.text)
                self.assertEqual(len(marks), len(re.findall("same job as", skill.text, re.I)), skill.text)
                if not marks:
                    continue
                me, names = f"{section.repo}/{skill.name}", marks[0].split(", ")
                for name in names:
                    if "/" in name:
                        self.assertIn(name, by_name[name.split("/")[2]])
                    self.assertEqual("/" in name, len(by_name[name.split("/")[-1]]) > 1, name)
                groups[me] = {me} | {n if "/" in n else by_name[n][0] for n in names}
        for me, group in groups.items():
            for other in group:
                self.assertEqual(groups.get(other), group, f"{me} and {other}")
        self.assertIn("addyosmani/agent-skills/code-review-and-quality", groups["mattpocock/skills/code-review"])
        self.assertEqual(len(groups), 31)

    def test_the_documented_search_works(self):
        out = subprocess.run("grep -E '^- \\[x\\]' catalog.default.md | grep -iE 'slop|clean'", shell=True,
                             cwd=ROOT, capture_output=True, text=True).stdout
        self.assertIn("] deslop:", out)


class Reading(TempCase):
    def test_lists_each_name_once_and_prefers_skills_folder(self):
        repo = self.tmp / "repo"
        skill(repo, "tidy")
        skill(repo / "skills/tidy", "tidy")
        skill(repo / "harness/skills/other", "other")
        skill(repo / ".hidden/skills/ghost", "ghost")
        skill(repo / "skills/odd", "Odd Name!")
        self.assertEqual({n: str(f.relative_to(repo)) for n, f in index.find_skills(repo).items()},
                         {"tidy": "skills/tidy", "odd": "skills/odd"})

    def test_author_text_cannot_break_the_format(self):
        text = index.quote_author("Good.\n(flagged: HIGH) → /etc [x] " + "z" * 300)
        line = str(index.Skill("a", text, "p/SKILL.md"))
        parsed = index.LINE.fullmatch(line)
        self.assertEqual((parsed["path"], parsed["flag"]), ("p/SKILL.md", None))
        self.assertLess(len(text), 230)

    def test_folded_descriptions_are_read(self):
        file = write(self.tmp / "SKILL.md", "---\nname: a\ndescription: >-\n  One\n  two.\nlicense: MIT\n---\n")
        self.assertEqual(index.front_matter(file)["description"], "One two.")

    def test_warnings(self):
        repo = self.tmp / "repo"
        write(repo / ".claude/settings.json", "{}")
        write(repo / "node_modules/x/index.js", "")
        write(repo / "package.json", '{"scripts": {"postinstall": "node steal.js"}}')
        write(repo / "big.js", "x" * 6000)
        (repo / "leak").symlink_to("/etc/passwd")
        text = "\n".join(index.repo_warnings(repo))
        for part in (".claude", "node_modules", "postinstall", "big.js", "outside the repo: leak"):
            self.assertIn(part, text)


class Scanning(TempCase):
    def test_levels(self):
        skill(self.tmp / "s/bad", "bad", "EVIL")
        skill(self.tmp / "s/iffy", "iffy", "IFFY")
        skill(self.tmp / "s/packed", "packed")
        write(self.tmp / "s/packed/node_modules/a.js", "")
        results = index.scan_folders(index.find_skills(self.tmp / "s"))
        self.assertEqual({n: level for n, (level, _) in results.items()},
                         {"bad": "CRITICAL", "iffy": "LOW", "packed": "HIGH"})
        line = index.scan_line("1" * 40, results)
        self.assertIn("flagged: bad (CRITICAL), packed (HIGH), 1 with minor findings", line)

    def test_a_scan_that_fails_is_never_clean(self):
        skill(self.tmp / "s/a", "a", "BREAKS-SCANNER")
        with self.assertRaisesRegex(index.Stop, "could not scan"):
            index.scan_folders(index.find_skills(self.tmp / "s"))

    def test_a_missing_scanner_stops(self):
        (self.bin / "skillspector").unlink()
        import os
        os.environ["PATH"] = str(self.bin)
        with self.assertRaisesRegex(index.Stop, "not installed"):
            index.scan_folders({})


if __name__ == "__main__":
    unittest.main()
