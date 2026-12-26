# 5. One section per repo

Accepted, 2026-12-25. Changed by [7. An agent checks a skill when you turn it on](0007-agent-check.md): results are now on each skill's line, not the repo's.

**Decision:** the catalog has one section per repo, with its commit and scan result, and one line per skill with its full path.

**Why:** commit, scan and removal all apply to a repo, so they sit in one place. Full paths mean a grep result is enough to load a skill, without its heading.

**Cost:** similar skills from different repos are far apart, so their lines name each other.
