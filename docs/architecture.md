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
| `index.py` | Makes every change in `personal/`, commits it, and pushes if there is a private copy. Needs no extra Python packages |
| `security-check.md` | What the checking agent is told to look for in a skill |
| `install.sh` | Checks for Git and Python 3, then runs `index.py install`, which ends with the checklist of `index.py choose` |
| `catalog.default.md` | The default repos, their commits and skills |
| `authors.default.md` | The trusted authors a new install starts with |
| `personal/` | Your choices, tracked in this same repo: `catalog.md`, `notes/` and `authors.md`. The public project has no such folder |
| `personal/repos/` | The skill repos, as plain clones that Git ignores. Removed ones are kept in `.removed/`, so undo works offline |
| `hooks/pre-push` | Installed as a Git hook. Stops a push of your choices to the public project |
| `check.sh` | Runs all tests side by side, doc links included |

## Rules

- Finding a skill only reads files. It never runs `index.py`.
- `index.py` is the only thing that writes to `personal/`, except for what you edit by hand, such as a note. `index.py save` commits those.
- Every change is one commit that touches only `personal/`. Other files in the project are never committed, staged or reset.
- Undo takes one such commit back. It skips merges and project updates, so these never get in its way.
- The catalog is the only record of which repos exist and at which commit. `match_repos()` makes the disk match it, after an install, an undo or a failed command.
- A repo is downloaded next to its place and moved there at the recorded commit, so a version nobody was shown is never in use.
- Turning a skill on checks it, unless its files were already checked. `index.py` sends every file in its folder to a fresh Claude Code or OpenCode run with all tools blocked. Adding a repo checks nothing. A skill that is on without a check is checked when you ask for it, and goes off if there is a concern. An update checks the skills that are on and changed. It also shows changes in files outside their folders that they use, because no check reads those.
- A check and its approval are kept on the skill's catalog line, with a fingerprint of its files, and count only for those files. Every command that changes something first turns off skills whose check has a concern nobody approved, or was for other files, such as after combining two computers.
- Changes are pushed to `origin` only after `index.py backup`, and only while `origin` is the same private repo.
- Skills that do the same job say so in their catalog lines, and the agent asks which to use.
- Nothing from an added repo is ever run.
- Only the catalog decides what is on. An author's own setting, such as `disable-model-invocation`, doesn't matter here.
- The project can be cloned anywhere. The skill follows its own link to find it, so never write a fixed path.
- OpenCode also reads `~/.claude/skills`, so it finds two links to the same skill. That is fine.
- Never put personal data in the public project.
- Words used here are in the [glossary](glossary.md). Reasons are in the decision records:
  [markdown only](adr/0001-markdown-only.md),
  [whole repos](adr/0002-whole-repos.md),
  [nested personal repo](adr/0003-nested-personal-repo.md), replaced by [one private copy](adr/0006-private-copy.md),
  [when we scan](adr/0004-when-we-scan.md), replaced by [an agent checks a skill](adr/0007-agent-check.md),
  [one section per repo](adr/0005-one-section-per-repo.md).
