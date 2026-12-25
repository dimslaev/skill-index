# 2. Keep whole repos

Accepted, 2026-12-25. Changed the same day by [6. One private copy](0006-private-copy.md): the repos are plain clones, not submodules, and the catalog records their commits. Keeping whole repos still stands.

**Decision:** an added repo is a Git submodule of the complete repo, never a copy of one skill folder.

**Why:** skills link to files outside their folder and to other skills. Copies break those links. A submodule also records the exact commit, so updates can be compared and undone.

**Cost:** more disk space, and files from skills that are off are on disk too. Only the catalog decides what is used.
