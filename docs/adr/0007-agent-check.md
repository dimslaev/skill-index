# 7. An agent checks a skill when you turn it on

Accepted, 2026-12-26. Skills are checked this way now. `index.py scan` with SkillSpector stays until the default skills were checked with both agents, as the [plan](../plan/agent-check.md) says. Then this replaces [4. When we scan](0004-when-we-scan.md).

**Decision:** remove SkillSpector and the built-in repo warnings. When you turn a skill on, `index.py` puts every file in that skill's folder into one prompt and sends it to a fresh Claude Code or OpenCode run with all tools blocked, on that agent's default model. An update checks only the skills that are on and whose files changed. Adding a repo checks nothing. The agent advises, and only a person can accept a concern or a check that failed. A result and an approval last until that skill's own files change.

**Why:** pattern matching flagged 13 of 106 skills. The one we studied, `security-and-hardening`, was a false alarm: 24 findings and none harmful. An agent can judge what the text means. Without tools, a skill that talks the checker round can cause a wrong answer, but can't touch the computer. Sending every file means the checker can't be told to skip one. The checker runs as an OpenCode agent of its own, because a user's rules for the usual one win over a general "deny" and gave it every tool. OpenCode also shortens a prompt that doesn't fit unless that is turned off, so it is, and the reply has to repeat a code from the last line.

**Cost:** a skill could still talk the checker into "nothing found", and results differ between models. Each check uses the agent's quota and sends the skill's text to its model provider. The user's OpenCode MCP servers still start, though the checker can't use them. With neither agent installed, a person has to approve every skill that has no saved result.

**Rejected:**

- Calling a model API directly: it needs a key.
- Giving the checker a read tool: it could skip files or open private ones.
- Blocking only the network: agents have no switch for it that also covers the shell.
- Letting the agent dismiss its own concerns: the final call is yours.
