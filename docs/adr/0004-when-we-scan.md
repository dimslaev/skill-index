# 4. When we scan

Superseded by [7. An agent checks a skill when you turn it on](0007-agent-check.md), 2026-12-26.

**Decision:** scan each skill folder with SkillSpector when a repo is added and before an update is accepted. Turning a skill on scans first if the current commit has no scan. The user's agent then reviews what the scan can't judge. HIGH or CRITICAL flags that skill, not its repo.

**Why:** a skill can only change when its commit changes, so scanning at other times finds nothing new. Good repos contain skills that set off false alarms, so refusing the whole repo would leave nothing.

**Cost:** pattern scans miss most attacks. A clean result means little, which is why you are asked about unknown authors and a person approves flagged skills.
