# Glossary

- **Agent**: Claude Code, OpenCode, Pi or Freehand.
- **Skill**: a folder with a `SKILL.md` that tells an agent how to do one kind of task.
- **skill-index**: the one skill agents see. It finds the others.
- **Catalog**: `personal/catalog.md`, one line per skill.
- **On, off**: `[x]` or `[ ]` in the catalog. The agent only uses skills that are on.
- **Needs**: another skill this one tells the agent to use. Both are turned on together.
- **Note**: your own rule for a skill, in `personal/notes/`. It wins over the skill.
- **Mine**: skills you wrote, in `personal/mine/`.
- **Authors list**: `personal/authors.md`, the repos you allow. Only you edit it.
- **Finding**: something the security scan reported.
- **Flagged**: a skill whose overall scan score is HIGH or CRITICAL. Single HIGH findings below that are shown, not flagged. It stays off until a person approves it.
- **AI review**: your agent's own reading of the skills, after the scan.
- **Backup**: a private GitHub repo with a copy of `personal/`.
