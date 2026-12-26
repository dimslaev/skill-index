# Plan: an agent checks a skill when you turn it on

Replaces SkillSpector. The reasons are in [ADR 7](../adr/0007-agent-check.md). Where this differs from the Safety part of [the version 1 decisions](decisions.md), this wins.

Serves these lines of [PRODUCT.md](../../PRODUCT.md), under "Stay safe": see what was found before anything is turned on, and make the final call on any security issue.

## User story

As someone who turns on skills written by others, I want an agent to read a skill when I turn it on and tell me plainly what worries it, so that harmless skills aren't blocked by word matches and I decide on the real concerns.

Done when:

- Adding a repo checks nothing. Turning a skill on checks it, and any skill it needs that has no current result.
- `choose` asks once whether to use Claude Code or OpenCode, and says how many checks will run. It offers only the ones installed.
- Nothing found: the skill turns on, with a short summary.
- A concern or a failed check: the skill stays off until I type its name in a terminal. Other skills are not held up.
- Each concern quotes a file and line. Files the skill relies on outside its folder are listed as "not checked".
- An update checks only the skills that are on and whose files changed, before I accept it.
- A result, and my approval, last until that skill's own files change.
- Skills that were already on stay on, shown as "not checked".

## Tasks

1. **Prompt.** Add `security-check.md`. It looks for hidden instructions, theft of data or credentials, running downloaded code, destructive commands, changes to agent settings, and behaviour the description doesn't mention. Text aimed at the checker is always a concern. The reply is JSON: a summary, the concerns and what was not checked.
2. **Run a check.** Collect the files, without `.git`, send them through standard input and read the JSON. These count as a failed check: a file that isn't text, a link out of the folder, a bundled `node_modules`, a timeout, a prompt that doesn't fit, and a reply that can't be read. Nothing is cut silently.
   - Claude Code: `claude -p --tools "" --strict-mcp-config --safe-mode --no-session-persistence`
   - OpenCode: `opencode run --standalone`, with `{"permission": {"*": "deny", "skill": "deny"}}` in `OPENCODE_CONFIG_CONTENT`
3. **Save the result** on the skill's catalog line: outcome, date, agent, model, a fingerprint of its files and any approval. Save concerns too, so approving doesn't run the check again. Catalogs in the old format still load.
4. **Connect the commands.** `on` gets `--agent claude|opencode`, and `choose` asks. Run up to three checks at once. `add` stops scanning. `update` runs the checks and keeps them for `--accept`. `undo`, and combining two computers, still never turn on a concern nobody approved.
5. **Remove the old parts:** the scanner code, repo warnings, flags, and the `scan` and `review` commands.
6. **Tests.** Replace `fake_skillspector.py` with a fake agent. Cover: nothing found, a concern, a failed check, changed files, several skills at once and no agent installed.
7. **Default catalog.** List the flagged skills that are hidden now, turned off. Turn on `plain-english` and `less-is-more` from `danicat/skills`.
8. **Real run.** Check the 8 default skills with both agents. The owner reviews any concern before the results ship with the catalog.
9. **Docs.** Mark ADR 4 as replaced. Update the README, `skill/SKILL.md`, architecture, glossary, flows, decisions and diagrams. In PRODUCT.md, change the scan line to "I can see what the security check found before a skill is turned on."

SkillSpector stays until task 8 passes. Tasks 5 and 9 land together.

## Tried on 2026-12-26

Each agent was asked to read a test file and create another. With all tools blocked, neither could do either. With only the read tool allowed, both read the file, so the test does notice a tool that works. OpenCode 2.2.6 still shows its `skill` tool to the model, but refuses the call.

Not tried: a very large skill, and whether OpenCode's plugins and MCP servers still start.

## Open question

Task 8 shows whether the check raises false alarms, not whether it catches an attack. Should it also run on one skill that is bad on purpose?
