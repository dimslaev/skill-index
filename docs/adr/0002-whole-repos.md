# 2. Keep whole repos

Accepted, 2026-12-25.

**Decision:** an added repo is a Git submodule of the complete repo, never a copy of one skill folder.

**Why:** skills link to files outside their folder and to other skills. Copies break those links. A submodule also records the exact commit, so updates can be compared and undone.

**Cost:** more disk space, and files from skills that are off are on disk too. Only the catalog decides what is used.
