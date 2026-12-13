# Feedback log

The agent adds an entry each time you correct an essence, newest first. When the same correction appears twice, or you state it as a rule, it moves into `SKILL.md` and the entry is marked `promoted`.

```
### YYYY-MM-DD: short title
- Asked: what you asked for, in a line.
- Corrected: what you changed or said, in your own words.
- Accepted: the final line you kept, verbatim.
- Lesson: the rule this suggests.
- Status: logged | promoted YYYY-MM-DD
```

## Entries

### 2026-12-13: "so" must follow
- Asked: Cloudflare audit summary, again.
- Corrected: "Scripts run each step and the model only judges, so repeat runs find nearly the same bugs" — the result doesn't follow from the first clause.
- Accepted: not recorded.
- Lesson: state the problem, then the fix that answers it. A "so" clause must follow from what comes before it.
- Status: promoted 2026-12-13

### 2026-12-13: the lesson, not the result
- Asked: one-line description of Cloudflare's security-audit skill v2 post.
- Corrected: "Code runs the audit and the model only reviews, finding 7 of 10 known bugs for $190" was weak; read the whole article.
- Lesson: read the full source, then give its lesson ("prompts can't enforce, so move the process into code"), not its benchmark numbers. Second "too many facts" correction after the OpenRouter one.
- Accepted: not recorded.
- Status: promoted 2026-12-13

### 2026-12-13: one point, not two stats
- Asked: one-line description of OpenRouter's State of AI report for the newsletter.
- Corrected: "Agents now send 79% of all tokens, and caching cut the average price 84%" was too dense and didn't say much.
- Accepted: not recorded.
- Lesson: pick the single finding a reader takes away; drop the second clause and stack of numbers.
- Status: promoted 2026-12-13
