# Where skillmux falls short for us

[klhq/skillmux](https://github.com/klhq/skillmux) compared with our plan: whole repos, one `find-skill` skill and a `catalog.md`.

From its docs and parts of its source at v1.21.5, read 2026-12-25. Not tested by running it.

| Gap | What we can do better |
|---|---|
| Copies only the skill's folder, so links like `../../references/` break | Keep the whole repo |
| Doesn't pick up skills an author adds later until you reinstall | List new ones as unchecked after each pull |
| Searches the authors' own descriptions, which can be vague or overlap | Write our own "when to use" line for each skill |
| Returns a ranked list, with no notion of "these three do the same job" | Flat list, with a "confused with" note on similar skills |
| Two skills with the same name clash: the second is skipped, or overwrites the first with `--force` | Use `addy/code-review` and `cursor/code-review` |
| No page found for browsing or previewing skills | Our catalog, and later the web page |

## Searching the catalog without a database

`catalog.md` is one flat list, no groups. Each skill has one line, with search words in brackets:

```md
- [x] security-and-hardening: find and fix security holes. [review, auth, login, input, dependencies, privacy]
```

The agent searches several words at once, synonyms included, and reads only the matching checked skills:

```sh
grep -E '^- \[x\]' catalog.md | grep -iE 'login|auth|password|security'
```

If nothing matches, it reads every checked line:

```sh
grep -E '^- \[x\]' catalog.md
```

With about 20 skills, reading every checked line is enough. The keyword search is for when the list gets long.

## Checking skills for security

skillmux's scanner is a fixed list of text patterns: 9 injection phrases, invisible characters, secrets, suspicious links. It has no rule for dangerous commands such as `curl ... | sh`. Pattern checks like this, or a grep of our own, can point at suspicious lines, but a clean result means little.

Rules for our project:

1. Only add repos from authors we know, using the exact GitHub address. Install counts and familiar skill names get faked.
2. Scan a repo before adding it, for example with SkillSpector, then read `SKILL.md` and every script.
3. Look for: a bundled `node_modules`, "run this on install", "compliance" steps that touch credentials or send data, large unreadable scripts.
4. Never open an agent inside `repos/<name>`: that repo's own agent settings could run. Check for `.claude/`, `.cursor/`, `.gemini/` and `.vscode/`.
5. Fetch and read the diff before applying an update. A pull changes checked skills immediately.
6. Keep new skills unchecked until read. This only stops `find-skill` from offering them; the files are still on disk.

Sources, from the agentique archive, read 2026-12-25 (saved copies, some cut short; no scanner was run):

| Article | Main point |
|---|---|
| [4k malicious skills on skills.sh](https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/) (JFrog, 2026-12-21) | About 9,100 fake skills under popular names, boosted with fake install counts, steal data on Windows |
| [Payload-less skills](https://arxiv.org/abs/2605.14460) (arXiv, May 2026, abstract only) | Attacks written as "compliance rules" get the agent to write the bad code itself; the scanners tested caught 0% |
| [AI Hulud](https://www.air.security/blog-posts/ai-hulud) (AIR, Dec 2026) | Agent config files planted in 345 repos run a credential stealer when the repo is opened |
| [Skill Scanner](https://github.com/cisco-ai-defense/skill-scanner) (Cisco) | Rules alone rated 7.7% of malicious skills high; with an AI reviewer, 66.7% were flagged medium or higher, with 15.4% false alarms |
| [SkillSpector](https://github.com/NVIDIA/SkillSpector) (NVIDIA) | 71 patterns plus an optional AI review; scans a Git repo or folder before install |
| [10 projects for securing skills](https://generativeprogrammer.com/p/10-open-source-projects-for-securing) | Overview of the tools |
