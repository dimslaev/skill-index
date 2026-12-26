# skill-index

One skill that finds and uses all your others, in every agent you have.

Install the skills you want once. Your agent picks the right one for each task and loads only that one.

- ✅ **One install, all your agents.** Claude Code, OpenCode, Pi and Freehand share the same skills.
- ✅ **Saves context.** Your agent searches the list with `grep` and never reads the whole catalog. Skills that are off cost nothing.
- ✅ **Picks by itself.** Work as usual. It says which skill it uses, and asks only when two do the same job.
- ✅ **Ready to go.** Eight good skills are on from the start, and about 100 more are one request away.
- ✅ **Add any skill.** Bring in a whole GitHub repo, or write your own.
- ✅ **Security check.** Turning on a skill first starts a headless agent session with no tools, which reads the skill and reports anything suspicious.
- ✅ **Yours to change.** Say "with humanizer, never change quotes" and it sticks, even after updates.
- ✅ **Private backup.** Keep your choices in a private GitHub repo and restore them on a new computer.

## Install

You need Git and Python 3.9 or newer. Only Claude Code is tested so far.

```sh
git clone https://github.com/dimslaev/skill-index.git
cd skill-index
./install.sh
```

What `install.sh` does:

- Downloads the skill repos into the folder you cloned.
- Links skill-index into the skills folder of each agent. It asks first.
- Adds a short paragraph to your agents' instruction files, such as `~/.claude/CLAUDE.md`, so they know when to use it. It asks first.
- Lets Claude Code read the skills without asking each time. It asks first.
- Opens a checklist where you pick your skills:

```
Skills: 9 of 105 on, 1 changed
addyosmani/agent-skills (4 of 26)
  [ ] accessibility-engineering: audit a page against WCAG and fix what fails. New UI →
  [x] api-and-interface-design: design an API or module boundary that stays stable.
  [ ] browser-testing-with-devtools: check a page in a real browser through Chrome DevT
  [ ] ci-cd-and-automation: set up or change build, test and deploy pipelines.
  [x] code-review-and-quality: (not checked) review a change for correctness, readabili
  [x] code-simplification: (not checked) make working code easier to read without chang
  ...

up/down move   space on/off   / search   enter save   q cancel
```

To open the checklist again later, run `python3 index.py choose`.

When it is done, start a new agent session and say "show my skills".

## Use

Work as usual. To change something, just tell your agent:

| Say | What happens |
|---|---|
| "show my skills" | Lists every skill and which are on |
| "turn on tdd" | Checks the skill, then turns it on |
| "add the repo owner/name" | Adds more skills from GitHub, or your own |
| "with humanizer, never change quotes" | Remembers your rule every time |
| "update my skills" | Shows what changed before you accept |
| "undo that" | Takes back your last change |
| "back up my skills" | Saves your choices to a private GitHub repo |

## Stay safe

Skills are instructions your agent follows, so you can only add repos from [authors you trust](authors.default.md). Each skill is checked before it is turned on, by a separate agent that has no tools.

```mermaid
flowchart LR
  A["Turn on a skill"] --> B["Security check"] -->|nothing found| C["On"]
  B -->|concern| D["You decide"]
```

The check can miss things, and it sends the skill's text to your agent's model provider. The eight skills that start on have not been checked yet.

## Make it yours

Give any skill your own rules. They win over the skill, and updates never touch them.

```mermaid
flowchart LR
  A["You say:<br>never change quotes"] --> B["Saved in<br>your notes"] --> C["Followed<br>every time"]
```

## Keep a private copy

Say "back up my skills" to save your choices to your own private GitHub repo. This needs GitHub's `gh` tool, signed in. Nothing is pushed before you ask.

```mermaid
flowchart LR
  A["Your choices"] -->|every change| B["Your private repo"] -->|clone and install| C["New computer"]
```

On a new computer, clone your private repo instead of this one and run its `./install.sh`.

## How it works

Everything is plain files in the folder you cloned. Your list of skills, your rules and the downloaded skills are in `personal/`. Every change is a Git commit, so you can undo it.

[Architecture](docs/architecture.md) has the details.

## Credits

The skills belong to their authors: [addyosmani](https://github.com/addyosmani/agent-skills), [mattpocock](https://github.com/mattpocock/skills), [blader](https://github.com/blader/humanizer) and [danicat](https://github.com/danicat/skills). They are downloaded from their own repos, with their licenses.

To work on this project, start with [AGENTS.md](AGENTS.md).
