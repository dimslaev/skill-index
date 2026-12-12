# Claude Code

Run from the repo root. Link each skill and print the path of the `/index` mod:

```sh
mkdir -p ~/.claude/skills
for s in "$PWD"/skills/*/; do ln -sfn "$s" ~/.claude/skills/"$(basename "$s")"; done
echo "$PWD/harness/claude-code/skills-index"
```

Put the printed path in the `env` block of `~/.claude/settings.json`:

```json
"CLAUDE_CODE_PLUGIN_DIRS": "<printed path>"
```

Rerun the loop after adding a skill. After removing one, clear the dead links:

```sh
find -L ~/.claude/skills -maxdepth 1 -type l -delete
```
