---
name: essence
description: Boils any context down to its essence. Use for "essence", "tldr", "summarize", "one-line description", "blurb", or "what's the point of".
---

Read `FEEDBACK.md` in this folder first: the user's past corrections.

Take the context the user names. With none, use the last substantial thing in the conversation.

Extract the essence, the most important part that a human can understand in an instant.

## Process

1. Name 2 or 3 candidate points to yourself. Keep the one the author would call the point.
2. Give its lesson, not the results behind it. Cut every second clause and every number unless the number is the point.
3. Check each "so" or "because": the second half must follow from the first. State the problem, then the fix that answers it.

## Writing

- 20 words at most, aim for 10 to 15. A length the user or project gives wins.
- Full sentences, not fragments: keep articles and verbs.
- No headings, title or intro.
- Give the essence: the purpose, the effect, the root cause, the thing that made it click.
- Leave out what the reader already knows, what follows from the rest, and steps that led nowhere.
- Plain words a human would say out loud. Use a real file, symbol or flag name only when it is the point.
- State it straight: no "not X but Y", no hype, no hedging, no bold labels, no closing summary.
- Actor first, active verb: "the cache drops stale keys", never "stale keys are dropped".
- Say "is" or the real verb, never "plays a role", "serves as" or "stands as".
- Banned words: crucial, delve, key (adjective), landscape, leverage, pivotal, robust, seamless, showcase, underscore. Also figurative verbs: unlocks, powers, drives.

## Feedback log

When the user corrects an essence, add an entry to `FEEDBACK.md`, including the line they accepted. When the same correction shows up twice, or the user states it as a rule, move it into this file and mark the entry as promoted.
