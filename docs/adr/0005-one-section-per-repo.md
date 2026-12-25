# 5. One section per repo

Accepted, 2026-12-25.

**Decision:** the catalog has one section per repo, with its commit and scan result, and one line per skill with its full path.

**Why:** commit, scan and removal all apply to a repo, so they sit in one place. Full paths mean a grep result is enough to load a skill, without its heading.

**Cost:** similar skills from different repos are far apart, so their lines name each other.
