# skill-index

One skill that finds the right skill for the task, in Claude Code, OpenCode, Pi and Freehand.

Agents load only `skill-index`. It reads a catalog with one line per skill, picks the one that fits and loads that file. Six skills are on to start with, out of 92 from four repos.

## Install

You need Git and Python 3.9 or newer.

```sh
git clone https://github.com/dimslaev/skills-index.git && cd skills-index && ./install.sh
```

It shows each change outside this folder and asks first, then opens a list where you tick the skills you want. Then start a new agent session and work as usual, or say:

- "show my skills"
- "turn on tdd"
- "with humanizer, never change quotes"
- "undo that"
- "add the repo owner/name"
- "update my skills"
- "back up my skills"

To add, update or approve skills you also need the scanner, [SkillSpector](https://github.com/NVIDIA/SkillSpector):

```sh
uv tool install --python 3.13 git+https://github.com/NVIDIA/skillspector.git@c41a67a
```

## Your choices

Your choices are ordinary files in `personal/`, in this same Git repo: which skills are on, your notes and the authors you trust. Every change is one local commit that holds nothing else. The skills themselves are downloaded to `personal/repos/`, which Git ignores.

**Keep a private copy.** Say "back up my skills". With GitHub's `gh` tool signed in, one yes makes a private repo `my-skill-index` on your account and pushes every change to it from then on. Your copy becomes `origin` and this project becomes `upstream`. Without `gh`, it prints the steps. Nothing is pushed before you do this.

**Use it on a new computer.** Clone your private copy instead of this project:

```sh
git clone https://github.com/YOU/my-skill-index.git skills-index && cd skills-index && ./install.sh
```

**Get updates of this project.** Your choices stay as they are:

```sh
git pull --no-rebase upstream main    # origin instead of upstream if you have no private copy
```

**Several skills for the same job.** You can turn on as many as you like. Their catalog lines say `Same job as ...`, and your agent asks each time which one to use.

## What keeps you safe, and what doesn't

- Your list of trusted authors starts with [authors.default.md](authors.default.md). If you add a repo from anyone else, your agent asks if you are sure before it downloads anything. A yes puts that author on your list, `personal/authors.md`.
- Every skill is scanned before it can be turned on. An overall score of HIGH or CRITICAL flags it, and then only you can turn it on, by typing its name in a terminal. That yes counts for that one version, also when you combine two computers. Single HIGH findings below that score are shown, but don't flag it.
- **A clean scan means little.** Pattern scans miss most attacks, so your agent reads the skills too, and you should trust the author.
- **These questions are a guard, not a wall.** Your agent passes on your yes about an author. For a flagged skill you answer in a terminal yourself, but an agent that can run commands as you could fake a terminal or edit the catalog. `skill/SKILL.md` tells agents never to do that.
- Skills are instructions your agent follows. Turn on only what you use.
- **Your choices stay private.** `index.py` pushes only to a repo that `gh` says is private, or that you say you checked. It never pushes to this public project. A Git hook also stops a `git push` of your choices to it by hand, unless you already have a `pre-push` hook or your own hooks folder.

## Agents

| Agent | 15-prompt test |
|---|---|
| Claude Code | 15 of 15. Prompts 14 and 15, asking which of two review skills to use, passed 6 of 6 times each |
| OpenCode | untested |
| Pi | untested |
| Freehand | untested |

An agent needs 12 of 15 to be supported. Test one that is signed in on your computer with `python3 tests/run_prompts.py opencode --installed`, after turning on `code-review` and `documentation-and-adrs`. The prompts are in [tests/prompts.md](tests/prompts.md).

## Every promise and its test

`./check.sh` runs all tests except the prompts, which need a signed-in agent.

| [PRODUCT.md](PRODUCT.md) says I can | Checked by |
|---|---|
| install it with one command, for all my agents | [test_install.py](tests/test_install.py) |
| start with a few good skills already turned on | [test_catalog.py](tests/test_catalog.py) |
| back up my choices by saying yes once | [test_backup.py](tests/test_backup.py), with a stand-in for GitHub, and [test_project.py](tests/test_project.py) |
| get everything back on a new computer | [test_backup.py](tests/test_backup.py) |
| work as usual, and my agent picks the right skill | [prompts 1 to 5 and 8 to 10](tests/prompts.md) |
| see which skill it is using | [prompts 1 to 7](tests/prompts.md) |
| name a skill to use it, or be offered to turn it on | [prompts 6, 7 and 11 to 13](tests/prompts.md) |
| get asked only when two skills conflict | [prompts 14 and 15](tests/prompts.md) |
| say "show my skills" to see them by repo | [test_choose.py](tests/test_choose.py) |
| turn a skill on or off by asking | [test_choose.py](tests/test_choose.py) |
| add a whole repo, then pick from a list | [test_add.py](tests/test_add.py) |
| write my own skill and use it in every agent | [test_own.py](tests/test_own.py) |
| remove a repo | [test_remove.py](tests/test_remove.py) |
| only add repos from authors I trust | [test_add.py](tests/test_add.py) |
| see what the scan and AI review found first | [test_add.py](tests/test_add.py), [test_malicious.py](tests/test_malicious.py). The AI review itself is an instruction in [SKILL.md](skill/SKILL.md), not tested |
| make the final call on security, never my agent | [test_choose.py](tests/test_choose.py), [test_add.py](tests/test_add.py) |
| see what changed before I accept an update | [test_update.py](tests/test_update.py) |
| keep the old version | [test_update.py](tests/test_update.py) |
| say "with deslop, never touch tests" and have it remembered | [test_notes_undo.py](tests/test_notes_undo.py) |
| keep my notes when the original updates | [test_update.py](tests/test_update.py) |
| undo my last change | [test_notes_undo.py](tests/test_notes_undo.py), [test_project.py](tests/test_project.py) |

[test_failures.py](tests/test_failures.py) checks that these still hold when a step fails or a repo does something odd. [test_project.py](tests/test_project.py) checks that commands never touch other files in the project, and that choices never end up in the public one.

How it works: [the user flows in pictures](docs/flows.md), [architecture](docs/architecture.md) and [glossary](docs/glossary.md).

## Credits

The skills belong to their authors: [addyosmani](https://github.com/addyosmani/agent-skills), [mattpocock](https://github.com/mattpocock/skills), [blader](https://github.com/blader/humanizer) and [danicat](https://github.com/danicat/skills). They are fetched from their own repos, with their licenses, and not copied here.
