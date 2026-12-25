# skills

Curated list of agent skills picked from other repos, trimmed to plain folders with no dependencies or cross-references.

The `/index` command shows the list in your terminal:

```
PLAN        P1  idea-refine                     addy         widen an idea into options, then pick one
            P2  grill-me                        matt         question a plan until you both agree on it
            P3  planning-and-task-breakdown     addy         break the spec into ordered tasks
            P4  html-prototypes                 louis        a quick self-contained HTML page instead of a long answer

BUILD       B1  incremental-implementation      addy         build in thin, verified slices
            B2  typescript-best-practices       cursor       type rules for reading and editing .ts and .tsx
            B3  improve-codebase-architecture   matt         find shallow modules worth deepening, as an HTML report

CLEAN       C1  code-simplification             addy         simplify working code without changing behavior
            C2  deslop                          cursor       clean AI slop out of code
            C3  uncomment                       local        find comments with real parsers, cut the rest, flag code to reshape
            C4  humanizer                       blader       rewrite AI-sounding prose so it reads like the writer
            C5  essence                         local        the essence of any context

REVIEW      R1  code-review-and-quality         addy         review code on five axes before merge
            R2  security-and-hardening          addy         check for common security holes
            R3  receiving-code-review           superpowers  check review feedback before applying it

WRITE       W1  documentation-and-adrs          addy         record decisions as ADRs, keep docs current
            W2  pr                              matt         short PR body: visual summary, evidence, impact
            W3  technical-writing               cursor       doc structure and sentence rules

MISC        M1  handoff                         matt         write the session down for a fresh one
            M2  wait-what                       matt         ask the agent to repeat in simple language
```

## Install

Clone the repo and link the shared folders, since a code tells the agent to read `~/.agents/skills/<skill>/SKILL.md`:

```sh
git clone https://github.com/dimslaev/skills-index.git && cd skills-index
mkdir -p ~/.agents
ln -sfn "$PWD/skills" ~/.agents/skills
ln -sfn "$PWD/references" ~/.agents/references
ln -sfn "$PWD/index.txt" ~/.agents/skills-index.txt
```

Then follow the README for your harness, from the repo root: [Claude Code](harness/claude-code/README.md), [OpenCode](harness/opencode/README.md), [Freehand](harness/freehand/README.md).
