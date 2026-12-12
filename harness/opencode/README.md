# OpenCode

OpenCode reads `~/.agents/skills/` already. Run from the repo root to add `/index`, and stop OpenCode listing the Claude Code copies twice:

```sh
mkdir -p ~/.config/opencode/commands
ln -sfn "$PWD/harness/opencode/commands/index.md" ~/.config/opencode/commands/index.md
grep -q OPENCODE_DISABLE_CLAUDE_CODE_SKILLS ~/.zshrc || echo 'export OPENCODE_DISABLE_CLAUDE_CODE_SKILLS=1' >> ~/.zshrc
```
