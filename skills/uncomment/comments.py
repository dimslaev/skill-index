#!/usr/bin/env python3
"""List comments for review, then apply the reply: rewrite the ones it keeps, delete the rest.

    comments.py list [--base REF] [PATH ...]
    comments.py apply REPLY.json|- [--accept-long]
"""
import argparse
import ast
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tokenize

HERE = os.path.dirname(os.path.abspath(__file__))
TS_EXT = (".ts", ".tsx", ".js", ".jsx", ".mts", ".cts", ".mjs", ".cjs")
MAX_WORDS = 15
REASONS = {"warning", "why", "api-doc", "user", "must-keep"}
DIRECTIVE = re.compile(
    r"^(?:#|//+|/\*+)\s*(?:"
    r"eslint|@ts-|prettier-ignore|biome-ignore|deno-lint|istanbul ignore|[cv]8 ignore|@vite-ignore|webpack[A-Z]|[#@]__PURE__|@jsx|<reference"
    r"|noqa|type:\s*ignore|pragma|pylint:|mypy:|ruff:|fmt:\s*(?:off|on|skip)|isort:|pyright:|nosec|-\*-|coding[:=]"
    r")"
)
LICENSE = re.compile(r"copyright|license|SPDX", re.I)
MUST_KEEP = re.compile(r"https?://|\b(?:TODO|FIXME|XXX)\b|\b[A-Z][A-Z0-9]+-\d+\b|#\d{2,}\b|(?i:\b(?:bug|issue|ticket)\s*#?\d+)")
MARKERS = re.compile(r'^[rRbBuUfF]*(?:"""|\'\'\'|"|\')|(?:"""|\'\'\'|"|\')$|^\s*/\*+|\*+/$|^\s*//+|^\s*#+|^\s*\*(?!/)', re.M)


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def sha(text):
    return hashlib.sha1(text.encode()).hexdigest()


def changed_lines(base):
    """Map path -> added line numbers vs base (working tree included), None for a whole untracked file."""
    root = git("rev-parse", "--show-toplevel").strip()
    out, path = {}, None
    for line in git("diff", "-U0", "--no-color", "--diff-filter=AM", base, "--").splitlines():
        if line.startswith("+++ "):
            path = None if line.endswith("/dev/null") else os.path.join(root, line[6:])
            if path:
                out[path] = set()
        elif line.startswith("@@") and path:
            m = re.search(r"\+(\d+)(?:,(\d+))?", line)
            start, count = int(m[1]), int(m[2] or 1)
            out[path].update(range(start, start + count))
    for f in git("ls-files", "--others", "--exclude-standard", "--full-name").splitlines():
        out[os.path.join(root, f)] = None
    return out


def expand(paths):
    files = []
    for p in paths:
        if os.path.isdir(p):
            files += [os.path.join(p, f) for f in git("-C", p, "ls-files", "-co", "--exclude-standard").splitlines()]
        else:
            files.append(p)
    return [os.path.abspath(f) for f in files if os.path.isfile(f)]


def py_pieces(src):
    """Comments and docstrings of a Python file as (start, end, style) code point ranges, and where code starts."""
    starts = [0] + [m.end() for m in re.finditer("\n", src)]
    at = lambda row, col: starts[row - 1] + col
    pieces, code_start = [], len(src)
    for tok in tokenize.generate_tokens(io.StringIO(src).readline):
        if tok.type == tokenize.COMMENT:
            pieces.append({"start": at(*tok.start), "end": at(*tok.end), "style": "py"})
        elif tok.type not in (tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER):
            code_start = min(code_start, at(*tok.start))
    lines = src.split("\n")
    char =lambda row, col: at(row, len(lines[row - 1].encode()[:col].decode()))
    tree = ast.parse(src)
    for node in [tree, *ast.walk(tree)]:
        body = getattr(node, "body", None)
        if not isinstance(body, list) or not body or not isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        first = body[0]
        if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
            # A docstring that is the whole body can't go: the def would be empty.
            fixed = len(body) == 1 and not isinstance(node, ast.Module)
            pieces.append({"start": char(first.lineno, first.col_offset), "end": char(first.end_lineno, first.end_col_offset), "style": "pydoc", "fixed": fixed})
    return sorted({p["start"]: p for p in pieces}.values(), key=lambda p: p["start"]), code_start


def ts_pieces(paths, text=None):
    if not paths:
        return {}
    args = ["--stdin", *paths] if text is not None else paths
    res = subprocess.run(["node", os.path.join(HERE, "comments.mjs"), *args], input=text, capture_output=True, text=True)
    sys.stderr.write(res.stderr)
    out = {}
    for line in res.stdout.splitlines():
        c = json.loads(line)
        out.setdefault(c.pop("path"), []).append(c)
    return out


def pieces_of(path, src, ts_found):
    if path.endswith(".py"):
        return py_pieces(src)
    found = ts_found.get(path, [])
    for p in found:
        raw = src[p["start"]:p["end"]]
        p["style"] = "line" if raw.startswith("//") else "tsdoc" if raw.startswith("/**") and raw != "/**/" else "block"
    return found, (found[0]["codeStart"] if found else len(src))


def line_of(src, pos):
    return src.count("\n", 0, pos) + 1


def whole_line(src, s, e):
    ls = src.rfind("\n", 0, s) + 1
    le = src.find("\n", e)
    le = len(src) if le == -1 else le
    return not src[ls:s].strip() and not src[e:le].strip()


def entries_of(path, src, pieces, code_start):
    """Group pieces into reviewable entries; directives, shebangs and license headers stay out."""
    out = []
    for p in pieces:
        raw = src[p["start"]:p["end"]]
        if p.get("fixed") or DIRECTIVE.search(raw) or raw.startswith("#!") or (p["start"] < code_start and LICENSE.search(raw)):
            continue
        prev = out[-1] if out else None
        # Consecutive whole-line comments are one note, so they're judged and rewritten together.
        if (prev and p["style"] in ("py", "line") and prev["style"] == p["style"] and re.fullmatch(r"\n[ \t]*", src[prev["end"]:p["start"]])
                and whole_line(src, prev["start"], prev["end"]) and whole_line(src, p["start"], p["end"])):
            prev["end"] = p["end"]
            continue
        out.append({"path": path, "start": p["start"], "end": p["end"], "style": p["style"], "jsx": p.get("jsx")})
    for e in out:
        raw = src[e["start"]:e["end"]]
        e["text"] = " ".join(MARKERS.sub(" ", raw).split())
        e["must_keep"] = bool(MUST_KEEP.search(raw))
        e["line"], e["end_line"] = line_of(src, e["start"]), line_of(src, e["end"])
    return out


def signature(path, src):
    """The code with every comment and docstring removed and whitespace collapsed."""
    ts_found = ts_pieces([path], src) if path.endswith(TS_EXT) else {}
    pieces, _ = pieces_of(path, src, ts_found)
    spans = sorted(tuple(p["jsx"]) if p.get("jsx") else (p["start"], p["end"]) for p in pieces)
    parts, at = [], 0
    for s, e in spans:
        if s >= at:
            parts.append(src[at:s])
            at = e
    parts.append(src[at:])
    # A comment counts as a space; spacing only matters between two word characters (`return x` vs `returnx`).
    return re.sub(r"(?<=\W) | (?=\W)", "", " ".join(" ".join(parts).split()))


def state_path():
    return os.path.join(os.path.abspath(git("rev-parse", "--git-dir").strip()), "uncomment.json")


def cmd_list(a):
    scope = None if a.paths else changed_lines(a.base)
    files = expand(a.paths) if a.paths else list(scope)
    files = sorted(f for f in files if f.endswith((".py",) + TS_EXT))
    ts_found = ts_pieces([f for f in files if f.endswith(TS_EXT)])
    entries, shas = [], {}
    for f in files:
        src = open(f, encoding="utf-8").read()
        try:
            pieces, code_start = pieces_of(f, src, ts_found)
        except (SyntaxError, tokenize.TokenError) as e:
            print(f"skipped {f}: {e}", file=sys.stderr)
            continue
        lines = scope.get(f) if scope else None
        found = [e for e in entries_of(f, src, pieces, code_start)
                 if lines is None or lines.intersection(range(e["line"], e["end_line"] + 1))]
        if found:
            shas[f] = sha(src)
            entries += found
    for i, e in enumerate(entries, 1):
        e["id"] = i
        tags = ", ".join(t for t, on in (("doc", e["style"] in ("pydoc", "tsdoc")), ("must-keep", e["must_keep"])) if on)
        print(f"[{i}] {os.path.relpath(e['path'])}:{e['line']}{' (' + tags + ')' if tags else ''}: {e['text']}")
    json.dump({"entries": entries, "shas": shas}, open(state_path(), "w"))
    print(f"{len(entries)} comment(s) in {len(shas)} file(s). Anything not in the reply is deleted.", file=sys.stderr)


def render(e, src, text):
    if "\n" in text or (e["style"] in ("block", "tsdoc") and "*/" in text):
        raise ValueError("text must be one line with no */")
    if e["style"] == "py":
        return "# " + text
    if e["style"] == "line":
        return "// " + text
    if e["style"] == "block":
        return "/* " + text + " */"
    if e["style"] == "tsdoc":
        return "/** " + text + " */"
    quote = re.match(r'[rRbBuU]*("""|\'\'\'|"|\')', src[e["start"]:e["end"]])
    if quote[1][0] in text:
        raise ValueError(f"text can't contain {quote[1][0]}")
    return quote[0] + text + quote[1]


def delete(src, e):
    s, t = e["jsx"] or (e["start"], e["end"])
    ls = src.rfind("\n", 0, s) + 1
    le = src.find("\n", t)
    le = len(src) if le == -1 else le
    before, after = src[ls:s], src[t:le]
    if not before.strip() and not after.strip():
        return src[:ls] + src[le + 1:]
    if not after.strip():
        return src[:ls + len(before.rstrip())] + src[t:]
    # Mid-line: drop one of the spaces around it, so `a /* x */ b` becomes `a b`, and `${a /* x */}` becomes `${a}`.
    if t < len(src) and src[t] == " " and s > 0 and src[s - 1] in " \t":
        t += 1
    elif s > 0 and src[s - 1] == " ":
        s -= 1
    return src[:s] + src[t:]


def cmd_apply(a):
    state = json.load(open(state_path()))
    reply = json.load(sys.stdin if a.reply == "-" else open(a.reply))
    by_id = {e["id"]: e for e in state["entries"]}
    problems, long = [], []
    for k, v in reply.items():
        e = by_id.get(int(k))
        if not e:
            problems.append(f"[{k}] is not a listed id")
        elif not isinstance(v, dict) or v.get("reason") not in REASONS or not str(v.get("text", "")).strip():
            problems.append(f"[{k}] needs a reason ({', '.join(sorted(REASONS))}) and a text")
        elif len(str(v["text"]).split()) > MAX_WORDS:
            long.append(f"[{k}] {len(v['text'].split())} words: {v['text']}")
    kept = {int(k) for k in reply}
    problems += [f"[{e['id']}] is must-keep: keep it, rewriting is fine" for e in state["entries"] if e["must_keep"] and e["id"] not in kept]
    if problems or (long and not a.accept_long):
        print("\n".join(problems + ([f"Over {MAX_WORDS} words, shorten once and apply again (or --accept-long):"] + long if long and not a.accept_long else [])))
        sys.exit(2)
    totals = {"removed": 0, "kept": 0, "rewritten": 0}
    for path, digest in state["shas"].items():
        src = open(path, encoding="utf-8").read()
        if sha(src) != digest:
            print(f"{os.path.relpath(path)} changed since list: run list again")
            sys.exit(2)
        new, counts = src, {"removed": 0, "kept": 0, "rewritten": 0}
        for e in sorted((e for e in state["entries"] if e["path"] == path), key=lambda e: e["start"], reverse=True):
            if e["id"] in kept:
                text = " ".join(str(reply[str(e["id"])]["text"]).split())
                try:
                    new = new[:e["start"]] + render(e, new, text) + new[e["end"]:]
                except ValueError as err:
                    print(f"[{e['id']}] {err}")
                    sys.exit(2)
                counts["kept"] += 1
                counts["rewritten"] += text != e["text"]
            else:
                new = delete(new, e)
                counts["removed"] += 1
        if src.endswith("\n") and not src.endswith("\n\n"):
            new = new.rstrip("\n") + "\n"
        if signature(path, new) != signature(path, src):
            print(f"{os.path.relpath(path)}: code would change, nothing written to it")
            continue
        open(path, "w", encoding="utf-8").write(new)
        print(f"{os.path.relpath(path)}: removed {counts['removed']}, kept {counts['kept']} ({counts['rewritten']} rewritten)")
        for k in totals:
            totals[k] += counts[k]
    os.remove(state_path())
    print(f"total: removed {totals['removed']}, kept {totals['kept']} ({totals['rewritten']} rewritten)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    ls = sub.add_parser("list", help="number the comments in scope")
    ls.add_argument("paths", nargs="*", help="files or dirs, every comment in them; default: lines changed vs --base")
    ls.add_argument("--base", default="HEAD", help="default HEAD, so uncommitted changes; HEAD~3 adds the last 3 commits")
    ap_ = sub.add_parser("apply", help="write the reply: keep and rewrite what it names, delete the rest")
    ap_.add_argument("reply", help="JSON file, or - for stdin")
    ap_.add_argument("--accept-long", action="store_true", help=f"write texts over {MAX_WORDS} words anyway")
    a = ap.parse_args()
    cmd_list(a) if a.cmd == "list" else cmd_apply(a)


if __name__ == "__main__":
    main()
