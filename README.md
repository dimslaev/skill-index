<p align="center">
  <img src="https://cdn.jsdelivr.net/gh/dimslaev/skill-index@10f4b460bbeb02d83f304f6a6b00f04b2c59509b/docs/diagrams/banner.png" width="830" alt="skill-index: Skill manager for coding agents">
</p>

<p align="center">
  One skill that finds and loads your other skills, in every agent.
</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#usage">Usage</a> ·
  <a href="#security">Security</a> ·
  <a href="#backup">Backup</a> ·
  <a href="docs/architecture.md">Architecture</a>
</p>

<table>
  <tr>
    <td width="50%" valign="top"><b>One install, every agent</b><br>Claude Code, OpenCode, Pi and Freehand link to the same catalog and skill files.</td>
    <td width="50%" valign="top"><b>Optimized context</b><br>The agent runs <code>grep</code> on a catalog with one line per skill, then loads only the matching <code>SKILL.md</code>.</td>
  </tr>
  <tr>
    <td width="50%" valign="top"><b>Security scan</b><br>A headless agent scans each skill you turn on for prompt injection, data theft and destructive commands.</td>
    <td width="50%" valign="top"><b>Persistent overrides</b><br>Per-skill memory in <code>personal/notes/&lt;skill&gt;.md</code> overrides the skill's own instructions.</td>
  </tr>
</table>

## Install

```sh
git clone https://github.com/dimslaev/skill-index.git && ./skill-index/install.sh
```

The installer opens a checklist of the [full catalog](catalog.default.md):

<p align="center">
  <img src="https://cdn.jsdelivr.net/gh/dimslaev/skill-index@10f4b460bbeb02d83f304f6a6b00f04b2c59509b/docs/diagrams/checklist.png" width="640" alt="The checklist. Skills: 9 of 105 on, 1 changed. Under addyosmani/agent-skills, 4 of 26 are on. Each line has a tick box, the skill's name and what it does. api-and-interface-design is ticked.">
</p>

Needs Git and Python 3.9 or newer. Only Claude Code is tested so far.

## Usage

The agent matches each task against the skills that are on, and names the one it uses. If two do the same job, it asks.

Manage skills by prompting the agent:

| Prompt | Result |
|---|---|
| "show my skills" | Lists all skills by repo, and which are on |
| "turn on tdd" | Scans the skill, then turns it on |
| "with humanizer, never change quotes" | Saves the rule to `personal/notes/humanizer.md` |
| "add the repo owner/name" | Adds its skills to the catalog, all off |
| "update my skills" | Shows the diff. You accept it or keep the old version |
| "undo that" | Reverts your last change |

To open the checklist again, run `python3 index.py choose` in the `skill-index` folder.

## Security

A skill is a set of instructions the agent follows with access to your files and shell. Before one is turned on, a separate headless Claude Code or OpenCode session reads every file in its folder. That session has no tools, so a prompt injection in the skill can't run commands or touch your files. The default skills are not scanned until you ask, such as "scan humanizer".

The scan reports:

- Prompt injection: hidden or encoded instructions, and text aimed at the scanner.
- Theft of passwords, keys, tokens or private files.
- Downloaded code that runs without asking you.
- Destructive commands that run without asking you.
- Changes to agent settings, permissions, hooks or MCP servers.
- Behaviour the skill's description doesn't mention.

Repos from authors who are not on [your trusted list](authors.default.md) are added only after you confirm.

## Backup

Stores your catalog, overrides and trusted authors in a private GitHub repo.

1. **Back up.** Say "back up my skills" once. Every later change is pushed automatically.
2. **Restore.** On a new computer, clone your private repo instead of this one, and run its `./install.sh`.

Needs GitHub's `gh` tool, signed in. Without a backup, they exist only on your computer.

## Repos

The default repos are:

- [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills)
- [mattpocock/skills](https://github.com/mattpocock/skills)
- [blader/humanizer](https://github.com/blader/humanizer)
- [danicat/skills](https://github.com/danicat/skills)

Add as many as you want with `add repo https://github.com/owner/name`. Each skill belongs to its author and keeps its own license.
