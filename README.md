# skills

Curated list of agent skills picked from other repos, trimmed to plain folders with no dependencies or cross-references.

The `/index` command shows the list in your terminal:

```
PLAN        P1  idea-refine                     addy         widen an idea into options, then pick one
            P2  grill-me                        matt         question a plan until you both agree on it
            P3  planning-and-task-breakdown     addy         break the spec into ordered tasks

BUILD       B1  incremental-implementation      addy         build in thin, verified slices
            B2  typescript-best-practices       cursor       type rules for reading and editing .ts and .tsx
            B3  html-prototypes                 louis        a quick self-contained HTML page instead of a long answer

CLEAN       C1  code-simplification             addy         simplify working code without changing behavior
            C2  deslop                          cursor       clean AI slop out of code
            C3  comment-sicko                   cursor       clean comments ruthlessly, flag code to reshape
            C4  humanizer                       blader       rewrite AI-sounding prose so it reads like the writer

REVIEW      R1  code-review-and-quality         addy         review code on five axes before merge
            R2  security-and-hardening          addy         check for common security holes
            R3  receiving-code-review           superpowers  check review feedback before applying it
            R4  improve-codebase-architecture   matt         find shallow modules worth deepening, as an HTML report

WRITE       W1  documentation-and-adrs          addy         record decisions as ADRs, keep docs current
            W2  pr                              matt         short PR body: visual summary, evidence, impact
            W3  essence                         local        the essence of any context
            W4  technical-writing               cursor       doc structure and sentence rules

MISC        M1  handoff                         matt         write the session down for a fresh one
            M2  wait-what                       matt         ask the agent to repeat in simple language
```

## Install

Clone the repo anywhere, then run every block below from its root:

```sh
git clone https://github.com/dimslaev/skills-index.git && cd skills-index
```

Every harness needs the shared links first, since a code tells the agent to read `~/.agents/skills/<skill>/SKILL.md`:

```sh
mkdir -p ~/.agents
ln -sfn "$PWD/skills" ~/.agents/skills
ln -sfn "$PWD/references" ~/.agents/references
ln -sfn "$PWD/index.txt" ~/.agents/skills-index.txt
```

**Claude Code.** Link each skill and print the path of the `/index` mod:

```sh
mkdir -p ~/.claude/skills
for s in "$PWD"/skills/*/; do ln -sfn "$s" ~/.claude/skills/"$(basename "$s")"; done
echo "$PWD/harness/claude-code/skills-index"
```

Then put that path in the `env` block of `~/.claude/settings.json`:

```json
"CLAUDE_CODE_PLUGIN_DIRS": "<printed path>"
```

**OpenCode.** It reads `~/.agents/skills/` already. Add `/index`, and stop it listing the Claude Code copies twice:

```sh
mkdir -p ~/.config/opencode/commands
ln -sfn "$PWD/harness/opencode/commands/index.md" ~/.config/opencode/commands/index.md
grep -q OPENCODE_DISABLE_CLAUDE_CODE_SKILLS ~/.zshrc || echo 'export OPENCODE_DISABLE_CLAUDE_CODE_SKILLS=1' >> ~/.zshrc
```

**Freehand.** Link each skill and `/index`:

```sh
mkdir -p ~/.freehand/skills ~/.freehand/commands
for s in "$PWD"/skills/*/; do ln -sfn "$s" ~/.freehand/skills/"$(basename "$s")"; done
ln -sfn "$PWD/harness/freehand/commands/index.md" ~/.freehand/commands/index.md
```

Rerun the loops after adding a skill. After removing one, clear the dead links:

```sh
find -L ~/.claude/skills ~/.freehand/skills -maxdepth 1 -type l -delete
```
