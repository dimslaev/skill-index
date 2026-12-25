# 3. A nested personal repo

Superseded by [6. One private copy](0006-private-copy.md), 2026-12-25.

**Decision:** your choices live in `personal/`, inside the project folder, as a separate Git repo that the project ignores.

**Why:** the project can be public and updated with `git pull` while your choices stay private. One commit per change gives undo, and one push gives a backup.

**Cost:** two Git repos in one folder. `git clean -fdx` in the project skips nested repos, but `git clean -ffdx` would delete `personal/`.
