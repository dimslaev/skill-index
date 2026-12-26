# Skills

One line per skill. `[x]` is on. Change it with `index.py`, not by hand.

## addyosmani/agent-skills
commit 702dac3bb2282d8c88c003acb15070e21331cd08
AI review: nothing harmful found. Read in full: code-simplification, code-review-and-quality, planning-and-task-breakdown (the checklists of the last two searched, not read in full). The others were searched for risky commands, hidden text, credentials and actions taken without asking, not read in full. The repo has .claude and .gemini settings, so never start an agent inside it.

- [ ] accessibility-engineering: audit a page against WCAG and fix what fails. New UI → frontend-ui-engineering. [a11y, wcag, screen reader, axe, contrast, keyboard] → repos/addyosmani/agent-skills/skills/accessibility-engineering/SKILL.md
- [ ] api-and-interface-design: design an API or module boundary that stays stable. [rest, graphql, endpoint, contract, types, interface] → repos/addyosmani/agent-skills/skills/api-and-interface-design/SKILL.md
- [ ] browser-testing-with-devtools: check a page in a real browser through Chrome DevTools. [dom, console errors, network, browser, mcp] → repos/addyosmani/agent-skills/skills/browser-testing-with-devtools/SKILL.md
- [ ] ci-cd-and-automation: set up or change build, test and deploy pipelines. [github actions, pipeline, deploy, ci] → repos/addyosmani/agent-skills/skills/ci-cd-and-automation/SKILL.md
- [x] code-review-and-quality: review a change for correctness, readability, design, security and speed before merge. Same job as code-review. [review, pr, diff, merge, quality] → repos/addyosmani/agent-skills/skills/code-review-and-quality/SKILL.md
- [x] code-simplification: make working code easier to read without changing what it does, such as AI-written code full of needless comments and checks. Prose → humanizer. [refactor, cleanup, slop, simplify, complex, readability] → repos/addyosmani/agent-skills/skills/code-simplification/SKILL.md
- [ ] constraint-driven-development: write down a project's quality limits and stop agents lowering them. [quality bar, thresholds, coverage, gates] → repos/addyosmani/agent-skills/skills/constraint-driven-development/SKILL.md
- [ ] context-engineering: set up what an agent knows about a project: rules files, specs and what to load when. Write the rules file itself → writing-for-agents. [context, rules, agents.md, claude.md, session] → repos/addyosmani/agent-skills/skills/context-engineering/SKILL.md
- [ ] debugging-and-error-recovery: find the root cause of a failure step by step. Same job as diagnosing-bugs. [bug, error, crash, failing test, broken build] → repos/addyosmani/agent-skills/skills/debugging-and-error-recovery/SKILL.md
- [ ] deprecation-and-migration: remove an old system or move users and data off it. [deprecate, migrate, legacy, schema change, sunset] → repos/addyosmani/agent-skills/skills/deprecation-and-migration/SKILL.md
- [ ] documentation-and-adrs: record decisions as ADRs and keep docs in step with the code. Clear sentences → plain-english. [adr, docs, readme, decision] → repos/addyosmani/agent-skills/skills/documentation-and-adrs/SKILL.md
- [ ] doubt-driven-development: have a fresh agent attack each important decision before it stands. [assumptions, adversarial, second opinion, risk] → repos/addyosmani/agent-skills/skills/doubt-driven-development/SKILL.md
- [ ] frontend-ui-engineering: build accessible, responsive interfaces. Audit an existing one → accessibility-engineering. [ui, component, react, css, layout, responsive] → repos/addyosmani/agent-skills/skills/frontend-ui-engineering/SKILL.md
- [ ] git-workflow-and-versioning: commit, branch, resolve conflicts and split messy work into clean commits. [git, commit, branch, conflict, semver] → repos/addyosmani/agent-skills/skills/git-workflow-and-versioning/SKILL.md
- [ ] idea-refine: widen a vague idea into options, then pick one. Question a plan you have → grill-me. Same job as brainstorm. [brainstorm, idea, options, concept] → repos/addyosmani/agent-skills/skills/idea-refine/SKILL.md
- [ ] incremental-implementation: build a feature in thin slices that are each checked. [implement, feature, slices, feature flag] → repos/addyosmani/agent-skills/skills/incremental-implementation/SKILL.md
- [ ] interview-me: find out what the user really wants, one question at a time, before any work. Question a finished plan → grill-me. [requirements, vague, underspecified, interview] → repos/addyosmani/agent-skills/skills/interview-me/SKILL.md
- [ ] observability-and-instrumentation: add logs, metrics, traces and alerts. [logging, metrics, tracing, alerts, monitoring] → repos/addyosmani/agent-skills/skills/observability-and-instrumentation/SKILL.md
- [ ] performance-optimization: measure and fix slow pages, queries and code. [slow, performance, core web vitals, n+1, profiling] → repos/addyosmani/agent-skills/skills/performance-optimization/SKILL.md
- [x] planning-and-task-breakdown: split a spec or clear requirements into small, ordered tasks. Plan not agreed yet → grill-me. [plan, tasks, breakdown, estimate, todo] → repos/addyosmani/agent-skills/skills/planning-and-task-breakdown/SKILL.md
- [ ] security-and-hardening: find and fix weak spots in code that handles logins, user input, personal data or outside services. [security, owasp, auth, xss, injection, secrets, gdpr, dependencies] → repos/addyosmani/agent-skills/skills/security-and-hardening/SKILL.md
- [ ] shipping-and-launch: prepare a production launch: checklist, staged rollout, monitoring and rollback. Build the pipeline → ci-cd-and-automation. [launch, release, deploy, rollback, checklist] → repos/addyosmani/agent-skills/skills/shipping-and-launch/SKILL.md
- [ ] source-driven-development: check each choice against the official docs and cite them. [docs, official, api reference, outdated, cite] → repos/addyosmani/agent-skills/skills/source-driven-development/SKILL.md
- [ ] spec-driven-development: write a spec with goals and limits before coding. [spec, prd, requirements, scope] → repos/addyosmani/agent-skills/skills/spec-driven-development/SKILL.md
- [ ] test-driven-development: write a failing test first, then the code. Same job as tdd. [tdd, test first, red green refactor] → repos/addyosmani/agent-skills/skills/test-driven-development/SKILL.md
- [ ] using-agent-skills: the author's own guide to picking among these skills. skill-index does this job. [meta, skills, discovery] → repos/addyosmani/agent-skills/skills/using-agent-skills/SKILL.md

## mattpocock/skills
commit 688f28b1fffc493a91d0d92f4a41ec1a8a853194
AI review: nothing harmful found. Read in full: grill-me, grilling. The others were searched for risky commands, hidden text, credentials and actions taken without asking, not read in full. claude-handoff starts a background agent, and setup-matt-pocock-skills changes your repo.

- [ ] ask-matt: pick a skill or flow from this repo. skill-index does this job. [router, which skill] → repos/mattpocock/skills/skills/engineering/ask-matt/SKILL.md
- [ ] claude-handoff: start a background Claude agent that continues this conversation. Write a file instead → handoff. [handoff, background, continue] → repos/mattpocock/skills/skills/in-progress/claude-handoff/SKILL.md
- [ ] code-review: review changes since a commit or branch against the repo's rules and the issue. Same job as code-review-and-quality. [review, diff, standards, spec] → repos/mattpocock/skills/skills/engineering/code-review/SKILL.md
- [ ] codebase-design: shared words and rules for designing deep modules. [module, interface, seam, architecture, testable] → repos/mattpocock/skills/skills/engineering/codebase-design/SKILL.md
- [ ] diagnosing-bugs: find the cause of a hard bug or slowdown by building a fast way to reproduce it. Same job as debugging-and-error-recovery. [debug, bug, diagnose, reproduce, regression] → repos/mattpocock/skills/skills/engineering/diagnosing-bugs/SKILL.md
- [ ] domain-modeling: agree on a project's terms and record them in a glossary or ADR. [glossary, domain, terminology, ddd, adr] → repos/mattpocock/skills/skills/engineering/domain-modeling/SKILL.md
- [ ] ea: act as an assistant that delegates work and keeps a wiki. In progress. [assistant, delegate, memory, wiki] → repos/mattpocock/skills/skills/in-progress/ea/SKILL.md
- [ ] git-guardrails-claude-code: add a Claude Code hook that blocks dangerous Git commands, such as push and reset --hard. Changes Claude Code's settings. [git, hook, safety, block push] → repos/mattpocock/skills/skills/misc/git-guardrails-claude-code/SKILL.md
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
- [ ] tdd: build or fix something test first, one small slice at a time. Same job as test-driven-development. [tdd, test first, red green refactor] → repos/mattpocock/skills/skills/engineering/tdd/SKILL.md
- [ ] teach: teach the user a topic over several sessions, with files in this workspace. [learn, lesson, course] → repos/mattpocock/skills/skills/productivity/teach/SKILL.md
- [ ] to-questionnaire: turn a decision someone else must make into a questionnaire for them. [questions, stakeholder, decision] → repos/mattpocock/skills/skills/productivity/to-questionnaire/SKILL.md
- [ ] to-spec: turn the conversation into a spec and publish it to the issue tracker. [spec, prd, issue] → repos/mattpocock/skills/skills/engineering/to-spec/SKILL.md
- [ ] to-tickets: split a plan or spec into tickets with their blockers, and publish them. Tasks in a file → planning-and-task-breakdown. [tickets, issues, breakdown] → repos/mattpocock/skills/skills/engineering/to-tickets/SKILL.md
- [ ] triage: sort issues and outside PRs, check them and write briefs. [issues, triage, labels, backlog] → repos/mattpocock/skills/skills/engineering/triage/SKILL.md
- [ ] wait-what: say the last message again in simpler words. [confused, simpler, explain again] → repos/mattpocock/skills/skills/productivity/wait-what/SKILL.md
- [ ] wayfinder: map work too big for one session as decision tickets and settle them one by one. [large project, roadmap, decisions, tickets] → repos/mattpocock/skills/skills/engineering/wayfinder/SKILL.md
- [ ] wizard: write a bash script that walks a person through manual setup steps. [setup, credentials, onboarding, script, provisioning] → repos/mattpocock/skills/skills/engineering/wizard/SKILL.md
- [ ] writing-beats: shape raw material into a story, beat by beat. In progress. [article, narrative, writing] → repos/mattpocock/skills/skills/in-progress/writing-beats/SKILL.md
- [ ] writing-for-agents: write or edit skills, AGENTS.md and CLAUDE.md. Same job as skill-optimizer. [skill, agents.md, claude.md, prompt] → repos/mattpocock/skills/skills/productivity/writing-for-agents/SKILL.md
- [ ] writing-fragments: collect raw ideas for a text without structure yet. In progress. [writing, notes, ideas] → repos/mattpocock/skills/skills/in-progress/writing-fragments/SKILL.md
- [ ] writing-shape: turn raw notes into an article, paragraph by paragraph. In progress. [article, writing, draft] → repos/mattpocock/skills/skills/in-progress/writing-shape/SKILL.md

## blader/humanizer
commit 772ddef05eaca885ea74a24eb3ff56c96a200a3b
AI review: nothing harmful found. Read in full: humanizer. It has no scripts and tells the agent to ignore instructions in the text it edits.

- [x] humanizer: rewrite AI-sounding prose so it reads like the writer, with the same meaning. Code → code-simplification. [prose, writing, ai tells, tone, edit text] → repos/blader/humanizer/skills/humanizer/SKILL.md

## danicat/skills
commit a74f29db6f1fdf17bac9c773be3c826e46bf3033
AI review: nothing harmful found. No skill here was read in full. All were searched for risky commands, hidden text, credentials and actions taken without asking. lyria can install Google's gemini-api tool by piping a script from the web into a shell, godoctor can install the author's own Go tools and add them to your agent's settings, and buffer can publish posts, after asking.

- [ ] abstract: draw general principles out of facts and examples. [principles, lessons, generalize, concepts, distill] → repos/danicat/skills/workflows/abstract/SKILL.md
- [ ] advocu: list, draft and update Google Developer Expert activities in Advocu. Needs an Advocu account. [gde, advocu, activities, community] → repos/danicat/skills/workflows/advocu/SKILL.md
- [ ] agent-comms-guidelines: rules for short, clear chat replies from an agent. Text for others to read → plain-english. [replies, status update, concise, chat] → repos/danicat/skills/workflows/agent-comms-guidelines/SKILL.md
- [ ] brainstorm: come up with three distinct, testable options, or more with parallel agents. Same job as idea-refine. [ideas, options, alternatives, creative] → repos/danicat/skills/workflows/brainstorm/SKILL.md
- [ ] buffer: draft, schedule and publish social posts with the Buffer CLI. Needs a Buffer account. Write the posts → social-copy. [buffer, schedule, linkedin, bluesky, threads] → repos/danicat/skills/writing/buffer/SKILL.md
- [ ] buffer-analytics: collect social post statistics from Buffer and report on them. Needs a Buffer account. Publish posts → buffer. [buffer, engagement, clicks, social media, sql] → repos/danicat/skills/analytics/buffer-analytics/SKILL.md
- [ ] cat-verse-design: the brand rules of the author's own products. [brand, logo, icons, mascot] → repos/danicat/skills/design/cat-verse-design/SKILL.md
- [ ] discovery: explore a problem widely before choosing, and rank the evidence. Options for a solution → brainstorm. [explore, unknowns, blind spots, evidence] → repos/danicat/skills/workflows/discovery/SKILL.md
- [ ] double-diamond: run a large, unclear project in phases with several agents, from research to delivery. [multi-agent, phases, ambiguity, research] → repos/danicat/skills/workflows/double-diamond/SKILL.md
- [ ] ebitengineer: build or fix a 2D game in Go with Ebitengine. A whole game from idea to build → vibe-game-developer. [game, go, golang, ebitengine, wasm, shader] → repos/danicat/skills/game-dev/ebitengineer/SKILL.md
- [ ] game-design: design a 2D game through questions and write its design document. [game, gdd, mechanics, core loop] → repos/danicat/skills/game-dev/game-design/SKILL.md
- [ ] godoctor: write, check and test Go code with the author's GoDoctor tools. [go, golang, lint, mutation testing, coverage] → repos/danicat/skills/coding/godoctor/SKILL.md
- [ ] google-analytics: collect Google Analytics data for a site and report on it. Needs a Google login. Search data → search-analytics. [ga4, traffic, pageviews, visitors, sql] → repos/danicat/skills/analytics/google-analytics/SKILL.md
- [ ] google-oss: license headers and disclaimers for open source by Google or its staff. [license, apache, compliance, google] → repos/danicat/skills/coding/google-oss/SKILL.md
- [ ] intercom: send messages to agent sessions in other projects, or start new ones there. [sessions, agents, message, cross-project] → repos/danicat/skills/workflows/intercom/SKILL.md
- [x] less-is-more: cut clutter from a product, interface, design or text. [simplify, scope, focus, clutter] → repos/danicat/skills/workflows/less-is-more/SKILL.md
- [ ] lyria: make songs and music with Google Lyria. Needs a Google key or project. [music, song, soundtrack, ai audio] → repos/danicat/skills/media/lyria/SKILL.md
- [ ] mcp-app-design: design, build or check an MCP App, an interface shown inside an AI chat. [mcp, app, ui, side panel] → repos/danicat/skills/design/mcp-app-design/SKILL.md
- [ ] mega-drive-dev: program games and demos for the Sega Mega Drive and Mega CD. [sega, genesis, 68000, z80, retro, assembly] → repos/danicat/skills/game-dev/mega-drive-dev/SKILL.md
- [ ] my-voice: write in the voice of the author, Daniela Petruzalek. Your own voice → humanizer. [style, persona, voice] (needs plain-english) → repos/danicat/skills/writing/my-voice/SKILL.md
- [ ] pagespeed-insights: audit a live page with PageSpeed Insights. Fix slow code → performance-optimization. [lighthouse, core web vitals, lcp, cls, page speed] → repos/danicat/skills/analytics/pagespeed-insights/SKILL.md
- [ ] parallel: split work over several agents at once. A large build with team leads → swarm-coding. [subagents, concurrent, orchestrate] → repos/danicat/skills/workflows/parallel/SKILL.md
- [x] plain-english: write or edit any text so it is plain and clear. AI-sounding prose → humanizer. [clear writing, docs, ui copy, slides, reports] → repos/danicat/skills/writing/plain-english/SKILL.md
- [ ] planning: sort a backlog, scope stories and plan a sprint on a board. Tasks from a spec → planning-and-task-breakdown. [backlog, sprint, stories, kanban, agile] → repos/danicat/skills/agentic-agile/planning/SKILL.md
- [ ] procedural-music: compose looping game music from plain text scores. AI-made songs → lyria. [game music, chiptune, bgm, synth] → repos/danicat/skills/game-dev/procedural-music/SKILL.md
- [ ] procedural-sfx: make retro game sound effects from plain text scripts. [game sound, sfx, audio, synth] → repos/danicat/skills/game-dev/procedural-sfx/SKILL.md
- [ ] qa-session: test an app live with a person, or build automated checks that record video. Its reports expect the author's intercom skill. [qa, manual testing, playwright, bug report] → repos/danicat/skills/agentic-agile/qa-session/SKILL.md
- [ ] retrospective: run a retrospective with several agents. One coding session → retro. [retrospective, team, lessons, agile] → repos/danicat/skills/agentic-agile/retrospective/SKILL.md
- [ ] search-analytics: collect Google Search Console data for a site and report on it. Needs a Google login. Improve the pages → seo-optimizer. [search console, ranking, clicks, impressions, sql] → repos/danicat/skills/analytics/search-analytics/SKILL.md
- [ ] seo-optimizer: improve a docs site or blog for search engines and AI search. [seo, metadata, json-ld, robots.txt, llms.txt] → repos/danicat/skills/writing/seo-optimizer/SKILL.md
- [ ] showcase: record a narrated demo video of a web app. [demo, video, voiceover, recording, release] → repos/danicat/skills/agentic-agile/showcase/SKILL.md
- [ ] skill-analytics: read your past agent conversations to see which skills are used. [skills, usage, transcripts, tokens] → repos/danicat/skills/analytics/skill-analytics/SKILL.md
- [ ] skill-optimizer: write, improve and test agent skills. Same job as writing-for-agents. [skill, description, triggers, evals] → repos/danicat/skills/workflows/skill-optimizer/SKILL.md
- [ ] social-copy: write social posts for developers from git history or an interview. Schedule them → buffer. [linkedin, x, bluesky, launch, campaign] → repos/danicat/skills/writing/social-copy/SKILL.md
- [ ] spike: answer one blocking technical question fast, with proof and a go or no-go. Throwaway design → prototype. [risk, feasibility, proof, go no-go] → repos/danicat/skills/workflows/spike/SKILL.md
- [ ] sprite-design: make 2D game sprites, tilesets and animations. [pixel art, sprites, animation, aseprite] → repos/danicat/skills/game-dev/sprite-design/SKILL.md
- [ ] swarm-coding: split a large build over a coordinator, leads and specialists. Smaller parallel work → parallel. [multi-agent, full-stack, refactor, orchestrate] → repos/danicat/skills/workflows/swarm-coding/SKILL.md
- [ ] uno-reverse: challenge a design or spec to find the simplest version that works. Attack risky decisions → doubt-driven-development. [simplify, red team, bloat, overengineering] → repos/danicat/skills/workflows/uno-reverse/SKILL.md
- [ ] vibe-game-developer: build a whole 2D game in Go, from idea to finished build. [game, go, ebitengine, wasm] (needs game-design, ebitengineer, sprite-design, procedural-sfx, procedural-music, godoctor) → repos/danicat/skills/game-dev/vibe-game-developer/SKILL.md
