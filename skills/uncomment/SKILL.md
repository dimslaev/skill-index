---
name: uncomment
description: Cut the comments in a change down to the few a reader needs, each rewritten as one short sentence. A script lists every comment and docstring with real parsers; you name the few worth keeping and their new text; the script deletes the rest and checks no code changed. Python and JS/TS/TSX. Use for "uncomment", "clean up the comments", or too many comments.
---

# Uncomment

Deleting is the default. A comment you don't name in the reply is deleted.

## 1. List

```bash
python3 ~/.agents/skills/uncomment/comments.py list               # comments on lines changed since the last commit, untracked files included
python3 ~/.agents/skills/uncomment/comments.py list --base HEAD~3 # the last 3 commits too
python3 ~/.agents/skills/uncomment/comments.py list src/ app.py   # every comment in these, committed ones too: only when the user names them
```

Each line is `[id] path:line (tags): text`. `doc` marks a docstring or doc comment. `must-keep` marks one with a link, a ticket or bug number, or a TODO: keep it, rewriting is fine.

Lint and compiler directives, shebangs, encoding lines and license headers are never listed and never touched. JS/TS needs the project's `typescript` package and Node.

## 2. Decide

Read the code around each comment. Keep one only for one of these reasons:

- `warning`: a gotcha that bites if you change the code without knowing it.
- `why`: a reason the code can't show (a vendor limit, a protocol rule, a chosen trade-off).
- `api-doc`: the doc comment of an exported function, class or type.
- `user`: the user asked for it or wrote it.
- `must-keep`: the entry is tagged `must-keep`.

Everything else goes: narration, restated code, section banners, commented-out code, step-by-step tutorials, `@param` lines that repeat the type. Most comments in a change should go. Aim for at most one inline comment per function, plus the doc comment if it's exported.

Rewrite every comment you keep:

- One sentence, at most 15 words.
- Say why, not what. Plain words, no "This function", "Note that", "Ensures", "Handles".
- A doc comment says what the function is for in one sentence. Drop `@param` and `@returns` lines that only repeat the type.
- Don't write comment markers (`//`, `#`, `"""`); the script adds the right ones.

## 3. Apply

Write the reply as JSON, ids as keys, and apply it:

```bash
python3 ~/.agents/skills/uncomment/comments.py apply - <<'EOF'
{"3": {"reason": "why", "text": "Retry once: the vendor API drops the first call after idle."},
 "7": {"reason": "must-keep", "text": "TODO(ana): drop after the v2 endpoint ships, see ENG-412."}}
EOF
```

It deletes every listed comment not in the reply, writes the rest, and refuses to write a file whose code would change. If it lists texts over 15 words, shorten those once and apply again; if they're still long, add `--accept-long`. If it says a file changed since `list`, run `list` again.

## 4. Report

Pass on the summary it prints (removed, kept, rewritten per file) and tell the user to read `git diff`.

## Changing the scripts

```bash
sh ~/.agents/skills/uncomment/fixtures/test.sh   # from a project with typescript installed; prints ok or a diff
```
