# Architecture

Agents see one skill. It reads a catalog, picks a skill from it and loads that file.

```
agent → ~/.claude/skills/skill-index (link) → skill/SKILL.md
      → personal/catalog.md               one line per skill, [x] is on
      → personal/repos/<owner>/<repo>/…   the skill itself
      → personal/notes/<skill>.md         your notes, which win
```

## Parts

| Part | Job |
|---|---|
| `skill/SKILL.md` | Tells the agent how to find, load and manage skills |
| `index.py` | Makes every change in `personal/`, commits it, and pushes if there is a backup |
| `install.sh` | Checks for Git and Python 3, then runs `index.py install` |
| `catalog.default.md` | The default repos, their commits, scan results and skills |
| `personal/` | Your choices. Ignored by this repo, and a Git repo of its own |
| `check.sh` | Runs all tests, doc links included |

## Rules

- Finding a skill only reads files. It never runs `index.py`.
- `index.py` is the only thing that writes to `personal/`, except your own skills in `mine/`, notes edited by hand, and `authors.md`, which only you edit.
- Every change is one commit in `personal/`, so undo goes back one commit.
- Nothing from an added repo is ever run.
- Words used here are in the [glossary](glossary.md). Reasons are in the decision records:
  [markdown only](adr/0001-markdown-only.md),
  [whole repos](adr/0002-whole-repos.md),
  [nested personal repo](adr/0003-nested-personal-repo.md),
  [when we scan](adr/0004-when-we-scan.md),
  [one section per repo](adr/0005-one-section-per-repo.md).
