# Plan: skill-index version 1

Built in `dimslaev/skills-index`, replacing everything there. The old project is at tag `v0`. Settled decisions, folder layout and catalog format are in [decisions.md](decisions.md): read it first. A cloud session does tasks 1 to 14 alone, on one branch, ending in one draft PR. You merge it. Quoted lines are from `PRODUCT.md`.

## Phase 1: find the right skill

- [x] **1. Clean up the repo.** Delete everything except `PRODUCT.md`, `AGENTS.md`, `CLAUDE.md`, `docs/plan/` and `.claude/skills/run-plan/`.
  - Done when: only those remain, `.gitignore` covers `personal/` and `.DS_Store`, and `v0` still has the old files.
- [x] **2. Foundation.** `check.sh`, `docs/architecture.md`, `docs/glossary.md`, five short ADRs (markdown only, whole repos, nested personal repo, when we scan, one section per repo).
  - Done when: `./check.sh` runs all tests and fails if a test or a doc link is broken.
- [x] **3. Default skills, scanned.** "I can start with a few good skills already turned on."
  - Sources: `addyosmani/agent-skills`, `mattpocock/skills`, `blader/humanizer`, `cursor/plugins`, `louisfb01/oreilly-skills`, `obra/superpowers`.
  - On: `deslop`, `humanizer`, `grill-me`, `code-review-and-quality`, `planning-and-task-breakdown`, `typescript-best-practices`.
  - Also on, because the ones above need them: `grilling`, `type-system-discipline`, and anything else they turn out to need.
  - Done when: `catalog.default.md` has a section per repo with its exact commit, scan result, AI review and one line per skill. Skills with a serious finding are left out and reported, never approved. The rest of their repo stays.
- [x] **4. Install.** "I can install it with one command, and all my agents get it."
  - Done when: `./install.sh` creates `personal/`, fetches the default repos at the recorded commits, links the skill for all four agents and offers to add the instruction paragraph and Claude Code's read permission. Running it twice changes nothing. Tested in a temporary home folder.
- [x] **5. The search skill.** "My agent picks the right skill by itself", "I can see which skill it is using", "I can name a skill", "I get asked only when two skills conflict".
  - Done when: `skill/SKILL.md` covers all four, reads only the catalog, and finds the folder by following its own link.
- [x] **6. The 15-prompt test.** Includes prompts that need no skill, name a skill that is off, or fit two skills.
  - Done when: `tests/prompts.md` and a runner for all four agents exist, and Claude Code gets at least 12 of 15. The other three aren't installed in the cloud: mark them "untested".
  - A prompt passes only if `skill-index` led to the expected result. Run in a temporary home with `CLAUDE_CODE_SYNC_PLUGINS` and `CLAUDE_CODE_SYNC_SKILLS` unset, and with the same read permission `install.sh` offers.
- [x] **Checkpoint:** a fresh install in a temporary home folder works and `./check.sh` passes. If Claude Code stays under 12 after 3 rounds of fixes, stop the whole run: nothing after this matters.

## Phase 2: choose skills and make them mine

- [x] **7. Show, turn on, turn off.** "I can say 'show my skills'", "I can turn a skill on or off by asking."
  - Done when: `index.py list`, `on` and `off` work, and `on` scans a skill whose current commit has no scan, refuses if it can't, turns on what the skill needs, and asks a person to approve a flagged skill.
- [x] **8. Notes and undo.** "With deslop, never touch tests", "I can keep my notes when the original updates", "I can undo my last change."
  - Done when: a note is read after its skill and wins, and `undo` reverts the last change in `personal/`.
- [x] **9. My own skills.** "I can write my own skill and use it in every agent."
  - Done when: a skill in `personal/mine/` shows up in the catalog and can be found.
- [x] **Checkpoint:** tasks 4 to 9 work in one end-to-end test.

## Phase 3: add and update safely

- [x] **10. Add a repo.** "I can add a whole repo by naming it", "only from authors I trust", "I make the final call, never my agent."
  - Done when: unknown authors are refused before any download, with the line to add to `authors.md`. Findings show before the list of skills, and flagged skills stay off. A missing scanner needs the repo name typed in a terminal. A test shows piped input is refused.
- [x] **11. Remove a repo.** "I can remove a repo I no longer want."
  - Done when: the repo and its catalog section are gone and its notes remain.
- [x] **12. Update.** "I can see what changed", "I can keep the old version."
  - Done when: `update` shows the diff and a new scan first, and saying no changes nothing.
- [x] **13. Backup and restore.** "Back up by saying yes once", "get everything back on a new computer."
  - Done when: each change is pushed automatically and a restore gives the same skills and notes. Tested against a local Git repo, since the cloud must not create repos in your account.
- [x] **Checkpoint:** tests include a fake malicious skill, a bundled `node_modules` and a repo with its own `.claude/` settings.
- [x] **14. README and final check.** Go through `PRODUCT.md` line by line, link each to its test, and open the draft PR.

## How it runs alone

The rules are in `.claude/skills/run-plan/SKILL.md`.

## Choices made during the run

- Catalog sections use full 40-character commits, because GitHub can't fetch a short one.
- `type-system-discipline` is called `principle-type-system-discipline` in its repo, so the catalog uses that name. `principle-boundary-discipline` is on too, because `typescript-best-practices` points to it.
- `code-review-and-quality` mentions `security-and-hardening` for more detail. That skill is flagged CRITICAL and left out. The review skill works without it.
- 12 skills are left out as HIGH or CRITICAL. They are named in `catalog.default.md`. The other flagged folders from the warm-up were copies.
- The cloud blocks `api.osv.dev`, so the scan did not check dependencies for known vulnerabilities.
- The AI review read the nine skills that are on. The rest were searched for risky patterns, and each section says so.
- Install links and writes instruction files for all four agents, also those not installed yet, so a later install just works.
- Without a terminal, `install.sh` changes nothing outside the project unless you add `--yes`.
- Prompt test, Claude Code: 14, 15, 15, 15 and 14 of 15, with prompt 14 unreliable: the agent often picked `code-review-and-quality` without asking. Since the catalog lines say `Same job as ...`, prompts 14 and 15 passed 10 of 10 times each, and the whole test 15 of 15. The first run's one failure was the judge's: the agent opened the file with `cd` and a short path, which now counts. OpenCode, Pi and Freehand are untested. The prompts were written by the same agent that wrote the catalog, so treat the score as a floor check, not proof.
- `run_prompts.py --installed` tests your own install, for agents that are only signed in there. The commands for OpenCode, Pi and Freehand are guesses until someone runs them.
- Turning on a skill from a repo that was added without a scanner scans the whole repo, because the commit and scan result belong to the repo.
- Undo steps back one change at a time and never touches `authors.md`. It never turns a flagged skill back on. There is no redo.
- A skill is flagged by its overall scan score, not by its worst finding. HIGH findings below that score are printed in full and named in the catalog. 28 of the 199 default skills have one.
- Your own skills live in a repo of your own, which is added, scanned and updated like any other.
- When adding or updating, a skill the scanner can't read is flagged HIGH instead of blocking the whole repo. It can't be turned on until a scan works.
- Added skills show the author's own description, marked as such, until your agent writes one with `index.py describe`.
- Updating is two steps, show and `--accept COMMIT`, so an agent can show the changes and wait for a yes. Without a scanner nothing can be updated.
- An update turns off a skill that is now flagged, even if you approved an older version of it.
- `install.sh` never creates the backup, not even with `--yes`. You say yes to `index.py backup` once.
- On a new computer you clone your private copy and run `./install.sh`. There is no separate restore.
- `templates/` folders are skipped, like `harness/`.

## What only you can do

- [ ] Before: connect GitHub to Claude Code on the web, protect `main`, and create the scheduled task with no connectors.
- [ ] After: run the 15 prompts in OpenCode, Pi and Freehand on your Mac, where they are signed in. An agent under 12 is listed as not supported yet.
- [ ] After: try the real GitHub backup once, then merge.
- [ ] After: bring `essence` and `uncomment` back from `v0` as your own skills.

## Risks

A warm-up session on 2026-12-25 confirmed that the cloud can clone the six repos, add submodules, run SkillSpector and run `claude -p`. Not tested: pushing the branch and opening the PR.

- **The scanner gives false alarms.** 15 skill folders across the six repos score HIGH or CRITICAL. The six chosen skills don't. Flagging skills instead of repos keeps the rest usable.
- **Cloud scheduled tasks are a research preview** and use your plan's limits.
