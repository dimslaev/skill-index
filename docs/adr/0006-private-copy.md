# 6. One private copy

Accepted, 2026-12-25. Replaces [3. A nested personal repo](0003-nested-personal-repo.md) and the submodules in [2. Keep whole repos](0002-whole-repos.md).

**Decision:** your choices are ordinary tracked files in `personal/`, in the same Git repo as the project. The backup is a private copy of the whole project, with the public one as `upstream`. Skill repos are plain clones that Git ignores, and the catalog is the only record of their commits.

**Why:** there is one repo to understand instead of three layers: project, nested repo and submodules. A new computer needs only `git clone` and `./install.sh`, so there is no restore. Project updates are a normal `git pull`, and never conflict, because the public project has no files in `personal/`.

**Cost:** choices and public code share a history, so a wrong push could make choices public. `index.py` pushes only after `backup`, only to a repo checked to be private, and never to the public project. A Git hook and an `upstream` that can't be pushed to stop accidents by hand. A fix for the public project has to be made on a branch without your choices. Commits land on whatever branch is checked out.
