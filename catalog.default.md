# Skills

One line per skill. `[x]` is on. Change it with `index.py`, not by hand.
Scanned with SkillSpector 2.14.0 (`c41a67a`), without its AI step. The scan could not look up known vulnerabilities in dependencies.

## addyosmani/agent-skills
commit 702dac3bb2282d8c88c003acb15070e21331cd08, scanned 2026-12-25, flagged: context-engineering (HIGH), security-and-hardening (CRITICAL), shipping-and-launch (HIGH), 7 with minor findings, not flagged but with HIGH or CRITICAL findings: ci-cd-and-automation, code-review-and-quality, code-simplification, constraint-driven-development, doubt-driven-development, git-workflow-and-versioning, source-driven-development
The flagged skills are left out of this list.
AI review: nothing harmful found. Read in full: code-review-and-quality, planning-and-task-breakdown (their checklists searched, not read in full). The others were searched for risky commands, hidden text, credentials and actions taken without asking, not read in full. The repo has .claude and .gemini settings, so never start an agent inside it.

- [ ] accessibility-engineering: audit a page against WCAG and fix what fails. New UI → frontend-ui-engineering. [a11y, wcag, screen reader, axe, contrast, keyboard] → repos/addyosmani/agent-skills/skills/accessibility-engineering/SKILL.md
- [ ] api-and-interface-design: design an API or module boundary that stays stable. [rest, graphql, endpoint, contract, types, interface] → repos/addyosmani/agent-skills/skills/api-and-interface-design/SKILL.md
- [ ] browser-testing-with-devtools: check a page in a real browser through Chrome DevTools. Same job as control-ui. [dom, console errors, network, browser, mcp] → repos/addyosmani/agent-skills/skills/browser-testing-with-devtools/SKILL.md
- [ ] ci-cd-and-automation: set up or change build, test and deploy pipelines. Failing PR checks → fix-ci. [github actions, pipeline, deploy, ci] → repos/addyosmani/agent-skills/skills/ci-cd-and-automation/SKILL.md
- [x] code-review-and-quality: review a change for correctness, readability, design, security and speed before merge. Replying to a review → receiving-code-review. Same job as code-review, dyl-review, thermos, requesting-code-review. [review, pr, diff, merge, quality] → repos/addyosmani/agent-skills/skills/code-review-and-quality/SKILL.md
- [ ] code-simplification: make working code easier to read without changing what it does. Leftovers from AI → deslop. [refactor, simplify, complex, readability] → repos/addyosmani/agent-skills/skills/code-simplification/SKILL.md
- [ ] constraint-driven-development: write down a project's quality limits and stop agents lowering them. [quality bar, thresholds, coverage, gates] → repos/addyosmani/agent-skills/skills/constraint-driven-development/SKILL.md
- [ ] debugging-and-error-recovery: find the root cause of a failure step by step. Same job as diagnosing-bugs. [bug, error, crash, failing test, broken build] → repos/addyosmani/agent-skills/skills/debugging-and-error-recovery/SKILL.md
- [ ] deprecation-and-migration: remove an old system or move users and data off it. [deprecate, migrate, legacy, schema change, sunset] → repos/addyosmani/agent-skills/skills/deprecation-and-migration/SKILL.md
- [ ] documentation-and-adrs: record decisions as ADRs and keep docs in step with the code. Sentence rules → technical-writing. [adr, docs, readme, decision] → repos/addyosmani/agent-skills/skills/documentation-and-adrs/SKILL.md
- [ ] doubt-driven-development: have a fresh agent attack each important decision before it stands. [assumptions, adversarial, second opinion, risk] → repos/addyosmani/agent-skills/skills/doubt-driven-development/SKILL.md
- [ ] frontend-ui-engineering: build accessible, responsive interfaces. Audit an existing one → accessibility-engineering. [ui, component, react, css, layout, responsive] → repos/addyosmani/agent-skills/skills/frontend-ui-engineering/SKILL.md
- [ ] git-workflow-and-versioning: commit, branch, resolve conflicts and split messy work into clean commits. [git, commit, branch, conflict, semver] → repos/addyosmani/agent-skills/skills/git-workflow-and-versioning/SKILL.md
- [ ] idea-refine: widen a vague idea into options, then pick one. Question a plan you have → grill-me. [brainstorm, idea, options, concept] → repos/addyosmani/agent-skills/skills/idea-refine/SKILL.md
- [ ] incremental-implementation: build a feature in thin slices that are each checked. [implement, feature, slices, feature flag] → repos/addyosmani/agent-skills/skills/incremental-implementation/SKILL.md
- [ ] interview-me: find out what the user really wants, one question at a time, before any work. Question a finished plan → grill-me. [requirements, vague, underspecified, interview] → repos/addyosmani/agent-skills/skills/interview-me/SKILL.md
- [ ] observability-and-instrumentation: add logs, metrics, traces and alerts. [logging, metrics, tracing, alerts, monitoring] → repos/addyosmani/agent-skills/skills/observability-and-instrumentation/SKILL.md
- [ ] performance-optimization: measure and fix slow pages, queries and code. [slow, performance, core web vitals, n+1, profiling] → repos/addyosmani/agent-skills/skills/performance-optimization/SKILL.md
- [x] planning-and-task-breakdown: split a spec or clear requirements into small, ordered tasks. Plan not agreed yet → grill-me. Same job as writing-plans. [plan, tasks, breakdown, estimate, todo] → repos/addyosmani/agent-skills/skills/planning-and-task-breakdown/SKILL.md
- [ ] source-driven-development: check each choice against the official docs and cite them. [docs, official, api reference, outdated, cite] → repos/addyosmani/agent-skills/skills/source-driven-development/SKILL.md
- [ ] spec-driven-development: write a spec with goals and limits before coding. [spec, prd, requirements, scope] → repos/addyosmani/agent-skills/skills/spec-driven-development/SKILL.md
- [ ] test-driven-development: write a failing test first, then the code. Same job as mattpocock/skills/tdd, cursor/plugins/tdd, obra/superpowers/test-driven-development. [tdd, test first, red green refactor] → repos/addyosmani/agent-skills/skills/test-driven-development/SKILL.md
- [ ] using-agent-skills: the author's own guide to picking among these skills. skill-index does this job. [meta, skills, discovery] → repos/addyosmani/agent-skills/skills/using-agent-skills/SKILL.md

## mattpocock/skills
commit 688f28b1fffc493a91d0d92f4a41ec1a8a853194, scanned 2026-12-25, flagged: git-guardrails-claude-code (HIGH), 5 with minor findings, not flagged but with HIGH or CRITICAL findings: diagnosing-bugs, software-factory, to-questionnaire, to-tickets, wizard
The flagged skills are left out of this list.
AI review: nothing harmful found. Read in full: grill-me, grilling. The others were searched for risky commands, hidden text, credentials and actions taken without asking, not read in full. claude-handoff starts a background agent, and setup-matt-pocock-skills changes your repo.

- [ ] ask-matt: pick a skill or flow from this repo. skill-index does this job. [router, which skill] → repos/mattpocock/skills/skills/engineering/ask-matt/SKILL.md
- [ ] claude-handoff: start a background Claude agent that continues this conversation. Write a file instead → handoff. [handoff, background, continue] → repos/mattpocock/skills/skills/in-progress/claude-handoff/SKILL.md
- [ ] code-review: review changes since a commit or branch against the repo's rules and the issue. Same job as code-review-and-quality, dyl-review, thermos, requesting-code-review. [review, diff, standards, spec] → repos/mattpocock/skills/skills/engineering/code-review/SKILL.md
- [ ] codebase-design: shared words and rules for designing deep modules. [module, interface, seam, architecture, testable] → repos/mattpocock/skills/skills/engineering/codebase-design/SKILL.md
- [ ] diagnosing-bugs: find the cause of a hard bug or slowdown by building a fast way to reproduce it. Same job as debugging-and-error-recovery. [debug, bug, diagnose, reproduce, regression] → repos/mattpocock/skills/skills/engineering/diagnosing-bugs/SKILL.md
- [ ] domain-modeling: agree on a project's terms and record them in a glossary or ADR. [glossary, domain, terminology, ddd, adr] → repos/mattpocock/skills/skills/engineering/domain-modeling/SKILL.md
- [ ] ea: act as an assistant that delegates work and keeps a wiki. In progress. [assistant, delegate, memory, wiki] → repos/mattpocock/skills/skills/in-progress/ea/SKILL.md
- [x] grill-me: question the user about a plan or design until both agree on it. Vague idea → idea-refine. Same job as grill-with-docs. [plan, decision, design, stress-test, grill] (needs grilling) → repos/mattpocock/skills/skills/productivity/grill-me/SKILL.md
- [ ] grill-with-docs: question a plan like grill-me, and write the ADRs and glossary along the way. Same job as grill-me. [plan, decision, adr, glossary] (needs grilling, domain-modeling) → repos/mattpocock/skills/skills/engineering/grill-with-docs/SKILL.md
- [x] grilling: the interview method that grill-me and others use. [interview, questions, design tree] → repos/mattpocock/skills/skills/productivity/grilling/SKILL.md
- [ ] handoff: write the session down so a fresh agent can continue. [handoff, context, summary, continue] → repos/mattpocock/skills/skills/productivity/handoff/SKILL.md
- [ ] implement: build one piece of work from a spec or tickets. [implement, ticket, spec, build] → repos/mattpocock/skills/skills/engineering/implement/SKILL.md
- [ ] implement-spec: build a whole spec and its tickets, using subagents. One ticket → implement. [spec, tickets, implement] → repos/mattpocock/skills/skills/engineering/implement-spec/SKILL.md
- [ ] improve-codebase-architecture: find shallow modules worth deepening and show them in an HTML report. [architecture, refactor, modules, report] (needs codebase-design, grilling) → repos/mattpocock/skills/skills/engineering/improve-codebase-architecture/SKILL.md
- [ ] loop-me: question the user until a workflow is specified. In progress. [workflow, spec, automate] (needs grilling) → repos/mattpocock/skills/skills/in-progress/loop-me/SKILL.md
- [ ] migrate-to-shoehorn: replace `as` in TypeScript tests with the shoehorn library. [typescript, tests, assertions, shoehorn] → repos/mattpocock/skills/skills/misc/migrate-to-shoehorn/SKILL.md
- [ ] perfect-docs: a target to aim for in a library's docs site. In progress. [docs site, library, guides, reference] → repos/mattpocock/skills/skills/in-progress/perfect-docs/SKILL.md
- [ ] pr: write a short pull request description. [pr, pull request, description] → repos/mattpocock/skills/skills/engineering/pr/SKILL.md
- [ ] prototype: build something throwaway to answer a design question. [prototype, experiment, spike, mockup] → repos/mattpocock/skills/skills/engineering/prototype/SKILL.md
- [ ] research: answer a question from primary sources and save the findings as markdown. [research, sources, docs, facts] → repos/mattpocock/skills/skills/engineering/research/SKILL.md
- [ ] retro: look back at a coding session and find what to improve. [retrospective, lessons, session] → repos/mattpocock/skills/skills/engineering/retro/SKILL.md
- [ ] scaffold-exercises: create folders for course exercises that pass linting. [course, exercises, scaffold] → repos/mattpocock/skills/skills/misc/scaffold-exercises/SKILL.md
- [ ] setup-matt-pocock-skills: set a repo up for this author's issue tracker, labels and docs. Changes the repo. [setup, config, issue tracker] → repos/mattpocock/skills/skills/engineering/setup-matt-pocock-skills/SKILL.md
- [ ] setup-ts-deep-modules: enforce module boundaries in TypeScript with dependency-cruiser. In progress. [typescript, boundaries, dependency-cruiser] → repos/mattpocock/skills/skills/in-progress/setup-ts-deep-modules/SKILL.md
- [ ] software-factory: shared words for designing a system of coding agents. In progress. [automation, agents, factory] → repos/mattpocock/skills/skills/in-progress/software-factory/SKILL.md
- [ ] tdd: build or fix something test first, one small slice at a time. Same job as addyosmani/agent-skills/test-driven-development, cursor/plugins/tdd, obra/superpowers/test-driven-development. [tdd, test first, red green refactor] → repos/mattpocock/skills/skills/engineering/tdd/SKILL.md
- [ ] teach: teach the user a topic over several sessions, with files in this workspace. Explain code → cursor's teach. [learn, lesson, course] → repos/mattpocock/skills/skills/productivity/teach/SKILL.md
- [ ] to-questionnaire: turn a decision someone else must make into a questionnaire for them. [questions, stakeholder, decision] → repos/mattpocock/skills/skills/productivity/to-questionnaire/SKILL.md
- [ ] to-spec: turn the conversation into a spec and publish it to the issue tracker. [spec, prd, issue] → repos/mattpocock/skills/skills/engineering/to-spec/SKILL.md
- [ ] to-tickets: split a plan or spec into tickets with their blockers, and publish them. Tasks in a file → planning-and-task-breakdown. [tickets, issues, breakdown] → repos/mattpocock/skills/skills/engineering/to-tickets/SKILL.md
- [ ] triage: sort issues and outside PRs, check them and write briefs. [issues, triage, labels, backlog] → repos/mattpocock/skills/skills/engineering/triage/SKILL.md
- [ ] wait-what: say the last message again in simpler words. Same job as bro. [confused, simpler, explain again] → repos/mattpocock/skills/skills/productivity/wait-what/SKILL.md
- [ ] wayfinder: map work too big for one session as decision tickets and settle them one by one. [large project, roadmap, decisions, tickets] → repos/mattpocock/skills/skills/engineering/wayfinder/SKILL.md
- [ ] wizard: write a bash script that walks a person through manual setup steps. [setup, credentials, onboarding, script, provisioning] → repos/mattpocock/skills/skills/engineering/wizard/SKILL.md
- [ ] writing-beats: shape raw material into a story, beat by beat. In progress. [article, narrative, writing] → repos/mattpocock/skills/skills/in-progress/writing-beats/SKILL.md
- [ ] writing-for-agents: write or edit skills, AGENTS.md and CLAUDE.md. [skill, agents.md, claude.md, prompt] → repos/mattpocock/skills/skills/productivity/writing-for-agents/SKILL.md
- [ ] writing-fragments: collect raw ideas for a text without structure yet. In progress. [writing, notes, ideas] → repos/mattpocock/skills/skills/in-progress/writing-fragments/SKILL.md
- [ ] writing-shape: turn raw notes into an article, paragraph by paragraph. In progress. [article, writing, draft] → repos/mattpocock/skills/skills/in-progress/writing-shape/SKILL.md

## blader/humanizer
commit 772ddef05eaca885ea74a24eb3ff56c96a200a3b, scanned 2026-12-25, nothing serious
AI review: nothing harmful found. Read in full: humanizer. It has no scripts and tells the agent to ignore instructions in the text it edits.

- [x] humanizer: rewrite AI-sounding prose so it reads like the writer, with the same meaning. Code → deslop. Same job as unslop. [prose, writing, ai tells, tone, edit text] → repos/blader/humanizer/skills/humanizer/SKILL.md

## cursor/plugins
commit 3f7f415a493a0d5d42c8a178469f0146e8e7f6a1, scanned 2026-12-25, flagged: cursor-sdk (HIGH), make-bot-ui (HIGH), orchestrate (CRITICAL), statechart (CRITICAL), 17 with minor findings, not flagged but with HIGH or CRITICAL findings: cancel-ralph, create-verification-skill, debug-voice, port-github-app-to-origin, poteto-mode, redocly-lint-rules, reproduce-and-fix-issues, show-me-your-work, typescript-best-practices, x-api-mcp-guide
The flagged skills are left out of this list.
AI review: nothing harmful found. Read in full: deslop, typescript-best-practices (its examples partly), principle-type-system-discipline, principle-boundary-discipline. The others were searched for risky commands, hidden text, credentials and actions taken without asking, not read in full. Read before turning on: x-money-guide can move real money, safe-transactions prepares crypto transactions, poteto-mode and dyl-ready-pr act without asking, personalize-with-prosocial sends your text to a service.

- [ ] add-dictation: add speech to text with Grok. [speech to text, dictation, grok, voice] → repos/cursor/plugins/grok-voice/skills/add-dictation/SKILL.md
- [ ] add-read-aloud: add text to speech with Grok. [text to speech, tts, read aloud, grok] → repos/cursor/plugins/grok-voice/skills/add-read-aloud/SKILL.md
- [ ] add-voice: add live voice chat with Grok to an app. [voice, realtime, grok, speech] → repos/cursor/plugins/grok-voice/skills/add-voice/SKILL.md
- [ ] advisor: ask a stronger model for advice at key moments. Made for Cursor. [advice, second opinion, model] → repos/cursor/plugins/advisor/skills/advisor/SKILL.md
- [ ] architect: sketch types, signatures and modules before writing code. [design, types, structure, architecture] → repos/cursor/plugins/pstack/skills/architect/SKILL.md
- [ ] arena: have several agents try the same task, then merge the best parts. [parallel, compare, candidates] → repos/cursor/plugins/pstack/skills/arena/SKILL.md
- [ ] automate-me: turn how you work into a personal skill. Same job as workflow-from-chats. [preferences, style, personal skill] → repos/cursor/plugins/pstack/skills/automate-me/SKILL.md
- [ ] benchmark-checklist: check that a performance measurement means what it seems to. [benchmark, performance, measure] → repos/cursor/plugins/pstack/skills/benchmark-checklist/SKILL.md
- [ ] blast-radius: find what a change could break elsewhere, and prove it doesn't. [impact, risk, regression, side effects] → repos/cursor/plugins/pstack/skills/blast-radius/SKILL.md
- [ ] bro: say the last message again without jargon. Same job as wait-what. [plain language, jargon, explain again] → repos/cursor/plugins/pstack/skills/bro/SKILL.md
- [ ] build-figma: build a Figma design with the repo's own components. Needs Figma's MCP server. [figma, design, ui] → repos/cursor/plugins/dyl-stack/skills/build-figma/SKILL.md
- [ ] cancel-ralph: stop a running Ralph Loop. [ralph, loop, stop] → repos/cursor/plugins/ralph-loop/skills/cancel-ralph/SKILL.md
- [ ] check-agent-compatibility: check how easily an agent can start, test and understand a repo. [agent ready, repo, startup, docs] → repos/cursor/plugins/agent-compatibility/skills/check-agent-compatibility/SKILL.md
- [ ] check-compiler-errors: run the compiler and type checks and report failures. [typecheck, compile, tsc, errors] → repos/cursor/plugins/cursor-team-kit/skills/check-compiler-errors/SKILL.md
- [ ] cli-for-agents: design or review a command line tool that agents can use reliably. [cli, flags, help, stdin, dry-run] → repos/cursor/plugins/cli-for-agent/skills/cli-for-agents/SKILL.md
- [ ] continual-learning: update AGENTS.md from past chats. Made for Cursor. [memory, agents.md, transcripts] → repos/cursor/plugins/continual-learning/skills/continual-learning/SKILL.md
- [ ] control-cli: drive and profile an interactive terminal program. [cli, tui, terminal, hang, memory leak] → repos/cursor/plugins/cursor-team-kit/skills/control-cli/SKILL.md
- [ ] control-ui: drive and inspect a local web or Electron app. Same job as browser-testing-with-devtools. [browser, screenshot, ui test, cdp, electron] → repos/cursor/plugins/cursor-team-kit/skills/control-ui/SKILL.md
- [ ] correct: make the mistakes agents repeat in a repo impossible, with types, lints or tests. Same job as principle-encode-lessons-in-structure. [lint, guardrails, repeated mistakes] → repos/cursor/plugins/pstack/skills/correct/SKILL.md
- [ ] create-formal-verification-skill: write a project skill that proves critical code correct. [formal verification, model checking, proof] → repos/cursor/plugins/pstack/skills/create-formal-verification-skill/SKILL.md
- [ ] create-learning-path: make a learning plan with milestones. [learn, roadmap, study] → repos/cursor/plugins/teaching/skills/create-learning-path/SKILL.md
- [ ] create-plugin-scaffold: start a new Cursor plugin. [cursor plugin, manifest, scaffold] → repos/cursor/plugins/create-plugin/skills/create-plugin-scaffold/SKILL.md
- [ ] create-verification-skill: write a project skill that tests your app like a user would. [verify, app, end to end] → repos/cursor/plugins/pstack/skills/create-verification-skill/SKILL.md
- [ ] debug-voice: log and debug a Grok voice session. [voice, debug, grok, logs] → repos/cursor/plugins/grok-voice/skills/debug-voice/SKILL.md
- [x] deslop: clean leftovers of AI writing out of code, such as needless comments, checks and casts. Prose → humanizer. [slop, cleanup, ai code, comments, clean] → repos/cursor/plugins/cursor-team-kit/skills/deslop/SKILL.md
- [ ] docs-canvas: show docs as a Cursor Canvas. [docs, canvas, architecture, cursor] → repos/cursor/plugins/docs-canvas/skills/docs-canvas/SKILL.md
- [ ] dyl-mode: work in the style of Dylan, one of the authors. [style, persona, concise] → repos/cursor/plugins/dyl-stack/skills/dyl-mode/SKILL.md
- [ ] dyl-ready-pr: get a PR ready to merge, Dylan's way. Marks it ready without asking. [pr, merge ready, ci] → repos/cursor/plugins/dyl-stack/skills/dyl-ready-pr/SKILL.md
- [ ] dyl-review: short PR review in Dylan's style. Same job as code-review-and-quality, code-review, thermos, requesting-code-review. [pr, review, terse] → repos/cursor/plugins/dyl-stack/skills/dyl-review/SKILL.md
- [ ] figure-it-out: design a careful plan for a large task that fits no other skill. [migration, large change, long task] → repos/cursor/plugins/pstack/skills/figure-it-out/SKILL.md
- [ ] fix-ci: find failing PR checks, read their logs and fix them. Watch until green → loop-on-ci. [ci, failing checks, logs, github actions] → repos/cursor/plugins/cursor-team-kit/skills/fix-ci/SKILL.md
- [ ] fix-merge-conflicts: resolve merge conflicts and check the build. [git, merge, conflict, rebase] → repos/cursor/plugins/cursor-team-kit/skills/fix-merge-conflicts/SKILL.md
- [ ] get-pr-comments: fetch and sum up the review comments on the current PR. [pr, comments, feedback] → repos/cursor/plugins/cursor-team-kit/skills/get-pr-comments/SKILL.md
- [ ] google-docs: write and edit Google Docs. Needs its MCP server. [google docs, document] → repos/cursor/plugins/third_party/google-docs/skills/google-docs/SKILL.md
- [ ] google-drive: find, organize and share files in Google Drive. Needs its MCP server. [google drive, files, share] → repos/cursor/plugins/third_party/google-drive/skills/google-drive/SKILL.md
- [ ] google-sheets: build and edit Google Sheets. Needs its MCP server. [google sheets, spreadsheet, chart] → repos/cursor/plugins/third_party/google-sheets/skills/google-sheets/SKILL.md
- [ ] google-slides: build and edit Google Slides. Needs its MCP server. [google slides, deck, presentation] → repos/cursor/plugins/third_party/google-slides/skills/google-slides/SKILL.md
- [ ] how: explain how a part of the code works, or where something belongs. Reasons → why. [explain code, walkthrough, ownership] → repos/cursor/plugins/pstack/skills/how/SKILL.md
- [ ] in-your-own-words: have the agent say what it thinks your goal is. [goal, understanding, restate] → repos/cursor/plugins/pstack/skills/in-your-own-words/SKILL.md
- [ ] interrogate: have several models attack a change or design. [adversarial, stress test, blind spots, review] → repos/cursor/plugins/pstack/skills/interrogate/SKILL.md
- [ ] ketchup: catch up on what changed in this chat and what waits on you. [catch up, summary, waiting] → repos/cursor/plugins/pstack/skills/ketchup/SKILL.md
- [ ] ketchup-video: catch up on this chat with a short video. [catch up, video, summary] → repos/cursor/plugins/pstack/skills/ketchup-video/SKILL.md
- [ ] loop-on-ci: watch PR checks and fix failures until they pass. [ci, watch, green, checks] → repos/cursor/plugins/cursor-team-kit/skills/loop-on-ci/SKILL.md
- [ ] maintain-formal-verification-skill: update formal checks after the code changed. [formal verification, maintain] → repos/cursor/plugins/pstack/skills/maintain-formal-verification-skill/SKILL.md
- [ ] maintain-verification-skill: keep a project's verification skill up to date. [verification, maintain] → repos/cursor/plugins/pstack/skills/maintain-verification-skill/SKILL.md
- [ ] make-pr-easy-to-review: tidy a PR's commits, description and notes for reviewers. [pr, commits, reviewer, tidy] → repos/cursor/plugins/cursor-team-kit/skills/make-pr-easy-to-review/SKILL.md
- [ ] new-branch-and-pr: start a branch, finish the work and open a PR. [branch, pr, git] → repos/cursor/plugins/cursor-team-kit/skills/new-branch-and-pr/SKILL.md
- [ ] no-comments: cut needless code comments with a strict reviewer agent. [comments, cleanup] → repos/cursor/plugins/pstack/skills/no-comments/SKILL.md
- [ ] no-prose: replace written rules for agents with lints, types and tests. [rules, lint, agents.md] → repos/cursor/plugins/pstack/skills/no-prose/SKILL.md
- [ ] origin-api: find the right part of the Cursor Origin API docs. [origin, cursor, api, webhooks] → repos/cursor/plugins/origin-apps/skills/origin-api/SKILL.md
- [ ] personalize-with-prosocial: check a message's tone with the ProSocial service. Sends your text there. [tone, message, prosocial] → repos/cursor/plugins/third_party/prosocial/skills/personalize-with-prosocial/SKILL.md
- [ ] port-github-app-to-origin: plan moving a GitHub App to Cursor Origin. [github app, origin, migrate] → repos/cursor/plugins/origin-apps/skills/port-github-app-to-origin/SKILL.md
- [ ] poteto-help: guide to this author's skills. [pstack, help] → repos/cursor/plugins/pstack/skills/poteto-help/SKILL.md
- [ ] poteto-mode: work in this author's style, with few questions. Acts in chat and trackers without asking. [style, persona, autonomous] → repos/cursor/plugins/pstack/skills/poteto-mode/SKILL.md
- [ ] pr-review-canvas: show a PR as an HTML walkthrough that separates key changes from routine ones. [pr, review, visual, html] → repos/cursor/plugins/cursor-team-kit/skills/pr-review-canvas/SKILL.md
- [ ] principle-attack-the-premise: after two failed fixes, test the assumption behind them. [debugging, assumption, stuck, principle] → repos/cursor/plugins/pstack/skills/principle-attack-the-premise/SKILL.md
- [x] principle-boundary-discipline: check data where it enters the system and trust it inside. [validation, boundaries, error handling, principle] → repos/cursor/plugins/pstack/skills/principle-boundary-discipline/SKILL.md
- [ ] principle-build-the-lever: build a tool or script for the work instead of doing it by hand. [codemod, script, automate, principle] → repos/cursor/plugins/pstack/skills/principle-build-the-lever/SKILL.md
- [ ] principle-encode-lessons-in-structure: turn a repeated instruction into a lint or check. Same job as correct. [lint, rules, principle] → repos/cursor/plugins/pstack/skills/principle-encode-lessons-in-structure/SKILL.md
- [ ] principle-exhaust-the-design-space: compare two or three prototypes before a new kind of decision. [prototype, options, design, principle] → repos/cursor/plugins/pstack/skills/principle-exhaust-the-design-space/SKILL.md
- [ ] principle-experience-first: choose what is best for users over what is easy to build. [ux, product, scope, principle] → repos/cursor/plugins/pstack/skills/principle-experience-first/SKILL.md
- [ ] principle-explain-the-number: find out what limits a measurement before trusting it. [metrics, benchmark, principle] → repos/cursor/plugins/pstack/skills/principle-explain-the-number/SKILL.md
- [ ] principle-fix-root-causes: fix a bug where it starts, not where it shows. [bug, root cause, principle] → repos/cursor/plugins/pstack/skills/principle-fix-root-causes/SKILL.md
- [ ] principle-foundational-thinking: choose the data structures before writing logic. [data structures, design, principle] → repos/cursor/plugins/pstack/skills/principle-foundational-thinking/SKILL.md
- [ ] principle-guard-the-context-window: keep large output out of the main conversation. [context, subagents, principle] → repos/cursor/plugins/pstack/skills/principle-guard-the-context-window/SKILL.md
- [ ] principle-laziness-protocol: prefer deleting and the smallest change that works. [minimal, yagni, delete, principle] → repos/cursor/plugins/pstack/skills/principle-laziness-protocol/SKILL.md
- [ ] principle-make-operations-idempotent: make commands safe to run again after a crash. [idempotent, retry, crash, principle] → repos/cursor/plugins/pstack/skills/principle-make-operations-idempotent/SKILL.md
- [ ] principle-migrate-callers-then-delete-legacy-apis: move all callers and delete the old API together. [migration, legacy, api, principle] → repos/cursor/plugins/pstack/skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md
- [ ] principle-minimize-reader-load: cut layers and hidden state that make code hard to follow. [readability, layers, state, principle] → repos/cursor/plugins/pstack/skills/principle-minimize-reader-load/SKILL.md
- [ ] principle-model-the-domain: model states and shapes directly instead of repeating branches. [state machine, domain, branches, principle] → repos/cursor/plugins/pstack/skills/principle-model-the-domain/SKILL.md
- [ ] principle-never-block-on-the-human: go ahead with work that can be undone instead of asking. [autonomy, principle] → repos/cursor/plugins/pstack/skills/principle-never-block-on-the-human/SKILL.md
- [ ] principle-outcome-oriented-execution: aim a rewrite at the final design, without temporary layers. [rewrite, migration, principle] → repos/cursor/plugins/pstack/skills/principle-outcome-oriented-execution/SKILL.md
- [ ] principle-prove-it-works: check the real result before saying it is done. Same job as verification-before-completion. [verify, done, evidence, principle] → repos/cursor/plugins/pstack/skills/principle-prove-it-works/SKILL.md
- [ ] principle-redesign-from-first-principles: fit a new requirement in as if it had always been there. [redesign, requirement, principle] → repos/cursor/plugins/pstack/skills/principle-redesign-from-first-principles/SKILL.md
- [ ] principle-separate-before-serializing-shared-state: remove shared writes before adding locks. [concurrency, race, locks, principle] → repos/cursor/plugins/pstack/skills/principle-separate-before-serializing-shared-state/SKILL.md
- [ ] principle-sequence-verifiable-units: split long work into steps that each end in a check. [steps, commits, principle] → repos/cursor/plugins/pstack/skills/principle-sequence-verifiable-units/SKILL.md
- [ ] principle-subtract-before-you-add: remove dead code before adding new code. [dead code, cleanup, principle] → repos/cursor/plugins/pstack/skills/principle-subtract-before-you-add/SKILL.md
- [ ] principle-test-behavior-not-implementation: test what users of the code can see. [tests, behavior, mocks, principle] → repos/cursor/plugins/pstack/skills/principle-test-behavior-not-implementation/SKILL.md
- [ ] principle-the-algorithm: question the requirement, delete, then simplify before designing. [requirements, delete, simplify, principle] → repos/cursor/plugins/dyl-stack/skills/principle-the-algorithm/SKILL.md
- [x] principle-type-system-discipline: use types to rule out invalid states, in any typed language. TypeScript syntax → typescript-best-practices. [types, invalid states, branded types, principle] → repos/cursor/plugins/pstack/skills/principle-type-system-discipline/SKILL.md
- [ ] ralph-loop: repeat a task automatically until it is done. [ralph, loop, iterate, autonomous] → repos/cursor/plugins/ralph-loop/skills/ralph-loop/SKILL.md
- [ ] ralph-loop-help: explain the Ralph Loop. [ralph, loop, help] → repos/cursor/plugins/ralph-loop/skills/ralph-loop-help/SKILL.md
- [ ] recall: rebuild where you left off from your chat history. [resume, history, context] → repos/cursor/plugins/pstack/skills/recall/SKILL.md
- [ ] recheck-config: set up Redocly's prose checks. [redocly, lint, prose, config] → repos/cursor/plugins/third_party/redocly/skills/recheck-config/SKILL.md
- [ ] recheck-lint: run Redocly's prose checks on changed Markdown. [redocly, lint, markdown] → repos/cursor/plugins/third_party/redocly/skills/recheck-lint/SKILL.md
- [ ] redocly: set up and publish a Redocly docs site. [redocly, docs site, publish] → repos/cursor/plugins/third_party/redocly/skills/redocly/SKILL.md
- [ ] redocly-api-docs: add or change API reference pages in Redocly. [redocly, openapi, api docs] → repos/cursor/plugins/third_party/redocly/skills/redocly-api-docs/SKILL.md
- [ ] redocly-authoring: write and organize pages in a Redocly project. [redocly, pages, markdoc] → repos/cursor/plugins/third_party/redocly/skills/redocly-authoring/SKILL.md
- [ ] redocly-cli: lint, bundle and preview API descriptions with Redocly. [redocly, openapi, lint, bundle] → repos/cursor/plugins/third_party/redocly/skills/redocly-cli/SKILL.md
- [ ] redocly-lint-rules: write your own Redocly lint rule. [redocly, lint rule, openapi] → repos/cursor/plugins/third_party/redocly/skills/redocly-lint-rules/SKILL.md
- [ ] reflect: turn lessons from this session into edits to skills. [lessons, session, improve skills] → repos/cursor/plugins/pstack/skills/reflect/SKILL.md
- [ ] reframe: learn the expert words for what you are building. [terminology, vocabulary, describe] → repos/cursor/plugins/pstack/skills/reframe/SKILL.md
- [ ] reproduce-and-fix-issues: part of the Benny bot: reproduce a Slack bug and open a draft PR. Only for its automation. [benny, slack, bug, automation] → repos/cursor/plugins/pstack/automations/benny/skills/reproduce-and-fix-issues/SKILL.md
- [ ] review-and-ship: review the branch, test it, commit and open a PR. [review, ship, commit, pr] → repos/cursor/plugins/cursor-team-kit/skills/review-and-ship/SKILL.md
- [ ] review-plugin-submission: check a Cursor plugin before publishing it. [cursor plugin, marketplace, audit] → repos/cursor/plugins/create-plugin/skills/review-plugin-submission/SKILL.md
- [ ] run-learning-retrospective: look back at learning progress and adjust the plan. [learn, review, study] → repos/cursor/plugins/teaching/skills/run-learning-retrospective/SKILL.md
- [ ] run-smoke-tests: run Playwright smoke tests and fix failures. [playwright, e2e, smoke test] → repos/cursor/plugins/cursor-team-kit/skills/run-smoke-tests/SKILL.md
- [ ] safe-transactions: prepare unsigned Morpho crypto transactions for you to sign. Involves money. [morpho, crypto, defi, vault] → repos/cursor/plugins/third_party/morpho/skills/safe-transactions/SKILL.md
- [ ] setup-benny: set up the Benny bot for Slack issues. [benny, slack, setup] → repos/cursor/plugins/pstack/automations/benny/skills/setup-benny/SKILL.md
- [ ] setup-pstack: choose which models this author's skills use. Made for Cursor. [pstack, models, config] → repos/cursor/plugins/pstack/skills/setup-pstack/SKILL.md
- [ ] sharpen: make a task deeper, then rewrite its prompt. [prompt, task, improve] → repos/cursor/plugins/pstack/skills/sharpen/SKILL.md
- [ ] show-me-your-work: log each decision during long unattended work. [decision log, audit, unattended] → repos/cursor/plugins/pstack/skills/show-me-your-work/SKILL.md
- [ ] swarm: split work across many parallel agents and get one report. Same job as dispatching-parallel-agents. [parallel, agents, coverage] → repos/cursor/plugins/pstack/skills/swarm/SKILL.md
- [ ] tailscale-setup: connect Grok Bot to a Tailscale network. [tailscale, vpn, grok] → repos/cursor/plugins/third_party/tailscale/skills/tailscale-setup/SKILL.md
- [ ] tdd: write a failing test first, only when asked or when it is cheap. Same job as addyosmani/agent-skills/test-driven-development, mattpocock/skills/tdd, obra/superpowers/test-driven-development. [tdd, regression test] → repos/cursor/plugins/pstack/skills/tdd/SKILL.md
- [ ] teach: explain a piece of work so a person really understands it. Lessons on a topic → mattpocock's teach. [explain, understand, change] (needs how, why, unslop) → repos/cursor/plugins/pstack/skills/teach/SKILL.md
- [ ] technical-writing: structure and sentence rules for docs. AI-sounding prose → humanizer. [docs, readme, rfc, writing, style guide] → repos/cursor/plugins/pstack/skills/technical-writing/SKILL.md
- [ ] thermo-nuclear-code-quality-review: a very strict review of structure and maintainability. Normal review → code-review-and-quality. [strict review, maintainability, spaghetti] → repos/cursor/plugins/cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md
- [ ] thermo-nuclear-review: a very strict check of a branch for bugs and security holes. Normal review → code-review-and-quality. [strict review, security, bugs, audit] → repos/cursor/plugins/thermos/skills/thermo-nuclear-review/SKILL.md
- [ ] thermos: run both thermo-nuclear reviews at once. Same job as code-review-and-quality, code-review, dyl-review, requesting-code-review. [strict review, security, quality] → repos/cursor/plugins/thermos/skills/thermos/SKILL.md
- [ ] triage-issue-reports: part of the Benny bot: sort bug reports in Slack. Only for its automation. [benny, slack, triage] → repos/cursor/plugins/pstack/automations/benny/skills/triage-issue-reports/SKILL.md
- [x] typescript-best-practices: type rules for reading and editing TypeScript. [typescript, ts, tsx, types, any, casts, unions] (needs principle-type-system-discipline, principle-boundary-discipline) → repos/cursor/plugins/pstack/skills/typescript-best-practices/SKILL.md
- [ ] unslop: cut signs of AI from writing. Same job as humanizer. [ai tells, prose, edit text] → repos/cursor/plugins/pstack/skills/unslop/SKILL.md
- [ ] verify-this: test one claim with a before and after comparison. [verify, claim, evidence, proof] → repos/cursor/plugins/cursor-team-kit/skills/verify-this/SKILL.md
- [ ] weekly-review: sum up a week of your commits by type. Same job as what-did-i-get-done. [weekly, commits, summary, report] → repos/cursor/plugins/cursor-team-kit/skills/weekly-review/SKILL.md
- [ ] what-did-i-get-done: sum up your commits over a period. Same job as weekly-review. [status update, commits, standup] → repos/cursor/plugins/cursor-team-kit/skills/what-did-i-get-done/SKILL.md
- [ ] why: find out why the code is the way it is, with sources. Behavior → how. [rationale, history, decision, postmortem] → repos/cursor/plugins/pstack/skills/why/SKILL.md
- [ ] workflow-from-chats: turn habits from past Cursor chats into skills or rules. Same job as automate-me. [preferences, chats, rules, cursor] → repos/cursor/plugins/cursor-team-kit/skills/workflow-from-chats/SKILL.md
- [ ] x-api-mcp-guide: read and post on X through its tools. [x, twitter, posts, api] → repos/cursor/plugins/third_party/x/skills/x-api-mcp-guide/SKILL.md
- [ ] x-money-guide: rules for using X Money. Can move real money. [x money, payment, card] → repos/cursor/plugins/third_party/x-money/skills/x-money-guide/SKILL.md

## louisfb01/oreilly-skills
commit 684d26af31071185542c4af8297dd9a481154a54, scanned 2026-12-25, flagged: workshop-kit (CRITICAL), 1 with minor findings, not flagged but with HIGH or CRITICAL findings: html-prototypes, llm-judge-benchmark
The flagged skills are left out of this list.
AI review: nothing harmful found. No skill here was read in full. All were searched for risky commands, hidden text, credentials and actions taken without asking.

- [ ] agent-status-board: build a page that shows the status of all your agents and scheduled jobs. [dashboard, agents, monitoring, status] → repos/louisfb01/oreilly-skills/skills/agent-status-board/SKILL.md
- [ ] html-prototypes: build a quick HTML page instead of a long answer. [html, page, compare, diagram, explainer, tracker] → repos/louisfb01/oreilly-skills/skills/html-prototypes/SKILL.md
- [ ] llm-judge-benchmark: build a benchmark for your own task with LLM judges you can trust. [eval, benchmark, judge, rubric, llm] → repos/louisfb01/oreilly-skills/skills/llm-judge-benchmark/SKILL.md
- [ ] scheduled-tasks: turn repeated work into a task an agent runs on a schedule. [automation, schedule, cron, recurring] → repos/louisfb01/oreilly-skills/skills/scheduled-tasks/SKILL.md
- [ ] talk-decks: prepare a talk and its slides, from plan to rehearsal. [presentation, slides, talk, speaker notes] → repos/louisfb01/oreilly-skills/skills/talk-decks/SKILL.md

## obra/superpowers
commit 522986dabe61efd8bee711a6ffe30df679cf6195, scanned 2026-12-25, flagged: brainstorming (HIGH), systematic-debugging (HIGH), writing-skills (CRITICAL), 3 with minor findings, not flagged but with HIGH or CRITICAL findings: diagnosing-superpowers, executing-plans, subagent-driven-development, using-superpowers
The flagged skills are left out of this list.
AI review: nothing harmful found. No skill here was read in full. All were searched for risky commands, hidden text, credentials and actions taken without asking. The repo has a hook that runs at session start if installed as a plugin. skill-index never installs it.

- [ ] diagnosing-superpowers: find out why a session with these skills went wrong. [transcript, session, cost, diagnose] → repos/obra/superpowers/skills/diagnosing-superpowers/SKILL.md
- [ ] dispatching-parallel-agents: give independent tasks to several agents at once. Same job as swarm. [parallel, subagents, delegate] → repos/obra/superpowers/skills/dispatching-parallel-agents/SKILL.md
- [ ] executing-plans: carry out a written plan in this session, step by step. With subagents → subagent-driven-development. [plan, execute, implement] → repos/obra/superpowers/skills/executing-plans/SKILL.md
- [ ] finishing-a-development-branch: decide how to merge, open a PR for or drop finished work. [merge, pr, branch, finish] → repos/obra/superpowers/skills/finishing-a-development-branch/SKILL.md
- [ ] receiving-code-review: check review comments before acting on them. Do a review → code-review-and-quality. [feedback, review comments, respond] → repos/obra/superpowers/skills/receiving-code-review/SKILL.md
- [ ] requesting-code-review: have a fresh agent review finished work. Same job as code-review-and-quality, code-review, dyl-review, thermos. [review, subagent, before merge] → repos/obra/superpowers/skills/requesting-code-review/SKILL.md
- [ ] subagent-driven-development: carry out a plan with a new subagent and a review for each task. [plan, subagents, implement] → repos/obra/superpowers/skills/subagent-driven-development/SKILL.md
- [ ] test-driven-development: write the failing test first, with strict rules. Same job as addyosmani/agent-skills/test-driven-development, mattpocock/skills/tdd, cursor/plugins/tdd. [tdd, test first, red green refactor] → repos/obra/superpowers/skills/test-driven-development/SKILL.md
- [ ] using-git-worktrees: do feature work in a separate worktree. [git, worktree, isolate, branch] → repos/obra/superpowers/skills/using-git-worktrees/SKILL.md
- [ ] using-superpowers: makes agents load skills from this repo before every reply. skill-index does this job. [meta, skills] → repos/obra/superpowers/skills/using-superpowers/SKILL.md
- [ ] verification-before-completion: run the checks before saying work is done. Same job as principle-prove-it-works. [verify, done, evidence, tests pass] → repos/obra/superpowers/skills/verification-before-completion/SKILL.md
- [ ] writing-plans: write a detailed plan that another agent can carry out. Same job as planning-and-task-breakdown. [plan, steps, implementation] → repos/obra/superpowers/skills/writing-plans/SKILL.md
