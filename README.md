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

🚀 **Run it**

```sh
git clone https://github.com/dimslaev/skill-index.git && ./skill-index/install.sh
```

🎯 **Pick your skills**

```
Skills: 9 of 105 on, 1 changed
addyosmani/agent-skills (4 of 26)
  [ ] accessibility-engineering: audit a page against WCAG and fix what fails…
  [x] api-and-interface-design: design an API or module boundary that stays stable.
  [ ] browser-testing-with-devtools: check a page in a real browser…
  [ ] ci-cd-and-automation: set up or change build, test and deploy pipelines.
  …
```

💬 **Try it**

Open a new agent session and say "review this branch".

⚙️ **What it changes on your computer**

It asks before each one:

- Links skill-index into your agents' skills folders.
- Adds a short paragraph to their instruction files, such as `~/.claude/CLAUDE.md`.
- Lets Claude Code read the skills without asking each time.

Needs Git and Python 3.9 or newer. Only Claude Code is tested so far.

## Use

Every skill in your list is either on or off:

🟢 **On**: your agent uses it by itself whenever a task fits.

⚪ **Off**: your agent ignores it until you ask for it. It takes up no context.

So you just work as usual:

```
You:    review this branch
Agent:  Using code-review-and-quality
```

Want something changed? Just say so:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/diagrams/use-dark.svg">
  <img src="docs/diagrams/use.svg" alt="Six things to say. &quot;Turn on tdd&quot;: it is checked first, then your agent can use it. &quot;With humanizer, never change quotes&quot;: your rule sticks, even after updates. &quot;Add the repo owner/name&quot;: its skills join your list, all off, and you pick. &quot;Update my skills&quot;: see what changed, then take it or keep the old one. &quot;Undo that&quot;: takes back your last change. &quot;Back up my skills&quot;: safe in your own private GitHub repo.">
</picture>

Say "show my skills" to see them all, or run `python3 index.py choose` in the `skill-index` folder for the checklist.

## Stay safe

A skill is a set of instructions your agent follows on your computer. A bad one could tell it to leak your files or run something harmful.

So before a skill is turned on, a separate agent reads it and looks for trouble. That agent has no tools, so even a skill that tricks it can't make it run anything or touch your files.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/diagrams/check-dark.svg">
  <img src="docs/diagrams/check.svg" alt="You turn on a skill. A fresh agent reads it, with no commands, no files and no internet. If it finds nothing, the skill is turned on. If it has a concern, the skill stays off and you decide.">
</picture>

Only you can approve a skill with a concern, by typing its name in a terminal. Your agent is told never to do it for you.

Good to know:

- The check can miss things.
- It sends the skill's text to your agent's model provider.
- The eight skills that start on have not been checked yet.
- Your agent asks before it adds a repo from an author who is not on [your list](authors.default.md).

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
