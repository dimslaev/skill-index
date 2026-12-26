# skill-index

One skill that finds the right skill for the task, in every coding agent you use.

Your agent loads only `skill-index`. It reads a list with one line per skill, picks the one that fits and loads it. The list starts with 105 skills from four repos, and 8 of them are on.

## Install

- I can install it with one command, and all my agents get it: Claude Code, OpenCode, Pi and Freehand.
- I can start with a few good skills already turned on.

You need Git and Python 3.9 or newer.

```sh
git clone https://github.com/dimslaev/skills-index.git && cd skills-index && ./install.sh
```

It shows each change outside its own folder and asks first. Then it opens a list where you tick the skills you want. Start a new agent session afterwards.

![Set up: you run install.sh, it downloads four skill repos, you say yes to each change, tick the skills you want, and your agent is ready from its next session](docs/diagrams/2-set-up.webp)

## Use skills

- I can work as usual, and my agent picks the right skill by itself.
- I can see which skill it is using.
- I can name a skill to use it. If it is off, my agent offers to turn it on.
- I get asked only when two skills conflict.

**Say:** "review this branch", "use humanizer on this text"

![How your agent picks a skill: if one fits it uses it, if several fit it asks you which one, and if none fits it works without a skill](docs/diagrams/1-pick-a-skill.webp)

## Choose skills

- I can say "show my skills" to see them all by repo, and which are on.
- I can turn a skill on or off by asking.

**Say:** "show my skills", "turn on tdd", "turn off tdd"

To tick them in a list instead, run `python3 index.py choose` in the project folder.

## Add skills

- I can add a whole repo by naming it, then pick the skills I want from a list.
- I can write my own skill and use it in every agent.
- I can remove a repo I no longer want.

**Say:** "add the repo owner/name", "remove the repo owner/name"

For your own skills, put them in a GitHub repo and add it the same way.

![Add a repo: your agent asks first if the author is not on your list, downloads the repo with all skills off, you pick skills, and a fresh agent checks each one before it is turned on](docs/diagrams/4-add-a-repo.webp)

## Stay safe

- I can only add repos from authors I trust, and I control that list.
- I can see what the security check found before a skill is turned on.
- I make the final call on any security issue, never my agent.

Your list starts with [these authors](authors.default.md). When you turn a skill on, a fresh Claude Code or OpenCode run with no tools reads every file in it. If it has a concern, or the check fails, the skill stays off until you type its name in a terminal. Your yes lasts until the skill's files change.

What this does not do:

- **The check can miss things.** A skill could talk the checker into "nothing found". Turn on only what you use, from authors you trust.
- **It is a guard, not a wall.** An agent that can run commands as you could fake your answer. [skill/SKILL.md](skill/SKILL.md) tells agents never to do that.
- **The 8 skills that start on have no saved check yet.** They show as "not checked".
- **It is not free or private.** Each check uses your agent's quota and sends the skill's text to its model provider. With neither agent installed, you approve each skill yourself.

## Update skills

- I can see what changed before I accept an update.
- I can keep the old version if I don't like the new one.

**Say:** "update my skills"

![Update: a fresh agent checks the new version, your agent shows what changed, and you accept it or keep the old version](docs/diagrams/5-update.webp)

## Make them mine

- I can say "with humanizer, never change quotes", and it is remembered every time.
- I can keep my notes when the original skill updates.
- I can undo my last change.

**Say:** "with humanizer, never change quotes", "undo that"

![Make it yours: your rule is saved in your notes, and your agent follows it every time it uses that skill](docs/diagrams/6-make-it-yours.webp)

## Keep a private copy

- I can back up my choices to a private GitHub repo by saying yes once.
- I can get everything back on a new computer.

**Say:** "back up my skills"

This needs GitHub's `gh` tool, signed in. Without it, you get the steps to do it yourself. Nothing is pushed before you ask.

![Private copy: you say yes, a private repo is made and every change is pushed to it. On a new computer, clone it and run its install.sh](docs/diagrams/3-private-copy.webp)

On a new computer, clone your private copy instead of this project:

```sh
git clone https://github.com/YOU/my-skill-index.git skills-index && cd skills-index && ./install.sh
```

To update skill-index itself, say "update skill-index". Your choices stay as they are.

![Where things live: the public project and the skill repos come to your computer, and your choices go only to your private copy, never to the public project](docs/diagrams/7-where-things-live.webp)

The Git hook is not installed if you already have a `pre-push` hook or your own hooks folder.

## Which agents are tested

Claude Code picked the right skill in all [15 test prompts](tests/prompts.md), before the two newest skills were on from the start. OpenCode, Pi and Freehand are not tested yet. To test one that is signed in on your computer, turn on `code-review` and `documentation-and-adrs`, then run `python3 tests/run_prompts.py opencode --installed`.

## Work on this project

- [AGENTS.md](AGENTS.md): the rules for changing it
- [Architecture](docs/architecture.md) and [glossary](docs/glossary.md): how it works, and what the words mean
- [Decision records](docs/adr): why it is built this way
- `./check.sh`: runs all tests except the prompts

Not planned now: a web page to browse and turn on skills, and different skills for each project.

## Credits

The skills belong to their authors: [addyosmani](https://github.com/addyosmani/agent-skills), [mattpocock](https://github.com/mattpocock/skills), [blader](https://github.com/blader/humanizer) and [danicat](https://github.com/danicat/skills). They are fetched from their own repos, with their licenses, and not copied here.
