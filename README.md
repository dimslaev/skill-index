# skill-index

One skill that finds and uses all your others, in every agent you have.

Install the skills you want once. Your agent picks the right one for each task and loads only that one.

✅ **One install, all your agents.** Claude Code, OpenCode, Pi and Freehand share the same skills.

✅ **Saves context.** Your agent searches the list with `grep` and never reads the whole catalog. Skills that are off cost nothing.

✅ **Picks by itself.** Work as usual. It says which skill it uses, and asks only when two do the same job.

✅ **Ready to go.** Eight good skills are on from the start, and about 100 more are one request away.

✅ **Add any skill.** Bring in a whole GitHub repo, or write your own.

✅ **Security check.** Turning on a skill first starts a headless agent session with no tools, which reads the skill and reports anything suspicious.

✅ **Yours to change.** Say "with humanizer, never change quotes" and it sticks, even after updates.

✅ **Private backup.** Keep your choices in a private GitHub repo and restore them on a new computer.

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

![Six things to say. "Turn on tdd": it is checked first, then your agent can use it. "With humanizer, never change quotes": your rule sticks, even after updates. "Add the repo owner/name": its skills join your list, all off, and you pick. "Update my skills": see what changed, then take it or keep the old one. "Undo that": takes back your last change. "Back up my skills": safe in your own private GitHub repo.](https://cdn.jsdelivr.net/gh/dimslaev/skill-index@6e4a48e69887c7764af7de9bce6af73bb33e7502/docs/diagrams/what-you-can-say.png)

Say "show my skills" to see them all, or run `python3 index.py choose` in the `skill-index` folder for the checklist.

## Stay safe

A skill is a set of instructions your agent follows on your computer. A bad one could tell it to leak your files or run something harmful.

So before a skill is turned on, a separate agent reads it and looks for trouble. That agent has no tools, so even a skill that tricks it can't make it run anything or touch your files.

![You turn on a skill. A fresh agent reads it, with no commands, no files and no internet. If it finds nothing, the skill is turned on. If it has a concern, the skill stays off and you decide.](https://cdn.jsdelivr.net/gh/dimslaev/skill-index@6e4a48e69887c7764af7de9bce6af73bb33e7502/docs/diagrams/security-check.png)

Only you can approve a skill with a concern, by typing its name in a terminal. Your agent is told never to do it for you.

Good to know:

- The check can miss things.
- It sends the skill's text to your agent's model provider.
- The eight skills that start on have not been checked yet. Say "check humanizer" to check one.
- Your agent asks before it adds a repo from an author who is not on [your list](authors.default.md).

## Move to a new computer

Say "back up my skills" once, and every change after that is saved to your own private GitHub repo. This needs GitHub's `gh` tool, signed in.

On the new computer, clone your private repo instead of this one and run its `./install.sh`.

## How it works

Your agent sees one skill: skill-index. When a task comes up, it:

1. Searches your list with `grep`. Each skill is one line, and only the ones that are on are read.
2. Opens the one skill that fits.
3. Adds your own rules for it, which win over the skill.

It's all plain files in the folder you cloned. Your list, your rules and the downloaded skills are in `personal/`. Changes to your list and rules are Git commits, so you can undo them.

[Architecture](docs/architecture.md) has the details.

## Credits

The skills belong to their authors: [addyosmani](https://github.com/addyosmani/agent-skills), [mattpocock](https://github.com/mattpocock/skills), [blader](https://github.com/blader/humanizer) and [danicat](https://github.com/danicat/skills). They are downloaded from their own repos, with their licenses.

## Contribute

Start with [AGENTS.md](AGENTS.md).
