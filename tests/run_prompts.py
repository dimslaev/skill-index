#!/usr/bin/env python3
"""Run the prompts in prompts.md against one agent and count how many pass.

    python3 tests/run_prompts.py claude              fresh install in a temporary home folder
    python3 tests/run_prompts.py opencode --installed   your own home folder, where the agent is signed in
"""
import argparse
import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import index  # noqa: E402

EXTRA_ON = ("code-review", "code-simplification", "documentation-and-adrs")
PASS_MARK = 12
# Only the claude command was tried. Check the others against your version's --help.
AGENTS = {
    "claude": ["claude", "-p", "{prompt}", "--output-format", "stream-json", "--verbose", "--max-turns", "15"],
    "opencode": ["opencode", "run", "--format", "json", "{prompt}"],
    "pi": ["pi", "-p", "--mode", "json", "{prompt}"],
    "freehand": ["freehand", "-p", "{prompt}"],
}


def read_prompts():
    rows = re.findall(r"^\| (\d+) \| (.+?) \| (use|none|off|ask) ?(.*?) \|$", (ROOT / "tests/prompts.md").read_text(), re.M)
    return [(int(n), prompt, kind, [s.strip() for s in skills.split(",") if s.strip()])
            for n, prompt, kind, skills in rows]


def judge(kind, skills, found, opened, text, paths, needs):
    """(passed, reason). `opened` holds the paths the agent opened, `found` is whether it used skill-index."""
    # Agents may cd into the repo first, so the skill's own folder and file name are enough.
    used = {name for name, path in paths.items()
            if any(re.search(rf"(^|[^\w-]){re.escape('/'.join(path.split('/')[-2:]))}", o) for o in opened)}
    said = [name for name in paths if re.search(rf"\bUsing [*`\"']*{re.escape(name)}(?![\w-])", text)]
    if kind == "none":
        return (not used and not said), f"opened {sorted(used) or 'nothing'}"
    if not found:
        return False, "did not use skill-index"
    if kind == "use":
        extra = used - set(skills) - needs.get(skills[0], set())
        if skills[0] not in used:
            return False, f"did not open it, opened {sorted(used) or 'nothing'}"
        if extra:
            return False, f"also opened {sorted(extra)}"
        return skills[0] in said, "opened it" if skills[0] in said else f'did not say "Using {skills[0]}"'
    if used:
        return False, f"opened {sorted(used)}"
    if not all(name in text for name in skills):
        return False, "did not name the skill" + "s" * (len(skills) > 1)
    if kind == "off":
        return bool(re.search(r"\b(off|on)\b", text) and "?" in text), "offered to turn it on"
    return "?" in text, "asked which one"


def transcript(output):
    """(tool inputs as text, everything the agent said) from JSON lines, or from plain text."""
    calls, said = [], []

    def walk(item):
        if isinstance(item, list):
            for part in item:
                walk(part)
        elif isinstance(item, dict):
            if item.get("type") in ("user", "tool_result") or item.get("role") in ("user", "toolResult"):
                return
            for key, value in item.items():
                if key in ("input", "args", "arguments"):
                    calls.append(json.dumps(value, ensure_ascii=False))
                elif key == "text" and isinstance(value, str):
                    said.append(value)
                elif key not in ("output", "result"):
                    walk(value)

    for line in output.splitlines():
        try:
            walk(json.loads(line))
        except ValueError:
            said.append(line)
    return calls, "\n".join(said)


def git(folder, *commands):
    who = ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false"]
    for command in commands:
        subprocess.run([*who, *command], cwd=folder, check=True)


def make_workspace(folder):
    files = {
        "README.md": "# Shop\n\nA small web shop.\n",
        "docs/launch.md": "In today's fast-paced world, our app isn't just a tool, it's a game-changer. Let's dive in!\n",
        "docs/spec.md": "# Wishlist\n\nUsers can save products to a wishlist, see it on their profile, share it by "
                        "link, and get an email when a saved product is on sale. Stored in Postgres. REST API.\n",
        "src/math.py": "def add(a, b):\n    return a + b\n\n\nprint(add(1, 2))\n",
        "src/cart.ts": "// This function adds an item to the cart\nexport function addItem(cart: string[], item: string) {\n"
                       "  try {\n    // return the new cart\n    return [...cart, item];\n  } catch (e) {\n    throw e;\n  }\n}\n",
        "src/order.ts": "export type Order = { paid: boolean; paidAt?: any; shipped: boolean; error?: any };\n"
                        "export function total(order: any): any {\n  return order.items.reduce((s: any, i: any) => s + i.price, 0);\n}\n",
    }
    for name, text in files.items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text(text)
    git(folder, ["init", "-q", "-b", "main"], ["add", "-A"], ["commit", "-qm", "Start"], ["checkout", "-qb", "discount"])
    (folder / "src/discount.ts").write_text(
        "export function discount(price: number, percent: number) {\n  return price - price * percent;\n}\n")
    git(folder, ["add", "-A"], ["commit", "-qm", "Add discount"])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("agent", choices=AGENTS)
    parser.add_argument("--installed", action="store_true", help="test your own install instead of a temporary one")
    parser.add_argument("--only", type=int, nargs="+", help="run only these prompt numbers")
    parser.add_argument("--jobs", type=int, default=5)
    parser.add_argument("--keep", help="save each transcript in this folder")
    args = parser.parse_args()
    if not shutil.which(AGENTS[args.agent][0]):
        sys.exit(f"{args.agent}: untested, it is not installed here")

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp).resolve()
        env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_CODE_SYNC_PLUGINS", "CLAUDE_CODE_SYNC_SKILLS")}
        project = ROOT
        if not args.installed:
            project = tmp / "skills-index"
            shutil.copytree(ROOT, project, ignore=shutil.ignore_patterns("personal", ".git", "__pycache__"))
            git(project, ["init", "-q", "-b", "main"], ["add", "-A"], ["commit", "-qm", "Project"])
            (tmp / "home").mkdir()
            env["HOME"] = str(tmp / "home")
            subprocess.run([project / "install.sh", "--yes"], env=env, check=True, stdout=subprocess.DEVNULL)
            catalog = project / "personal/catalog.md"
            catalog.write_text(re.sub(rf"(?m)^- \[ \] ({'|'.join(EXTRA_ON)}): ", r"- [x] \1: ", catalog.read_text()))
        _, sections = index.parse((project / "personal/catalog.md").read_text())
        skills = [s for section in sections for s in section.skills]
        off = set(EXTRA_ON) - {s.name for s in skills if s.on}
        if off:
            print(f"! Turn on {', '.join(sorted(off))} first, or prompts 2, 5, 14 and 15 can fail.")
        paths = {s.name: s.path for s in sorted(skills, key=lambda s: s.on)}
        needs = {s.name: set(s.needs) for s in skills}

        def run(row):
            number, prompt, kind, expected = row
            work = tmp / f"work{number}"
            work.mkdir()
            make_workspace(work)
            command = [part.format(prompt=prompt) for part in AGENTS[args.agent]]
            try:
                output = subprocess.run(command, cwd=work, env=env, stdin=subprocess.DEVNULL, capture_output=True,
                                        text=True, timeout=300).stdout
            except subprocess.TimeoutExpired as late:
                output = (late.stdout or b"").decode(errors="replace")
            if args.keep:
                Path(args.keep).mkdir(parents=True, exist_ok=True)
                Path(args.keep, f"{number}.jsonl").write_text(output)
            calls, text = transcript(output)
            found = any("skill-index" in c or "personal/catalog.md" in c for c in calls)
            return row, *judge(kind, expected, found, calls, text, paths, needs)

        rows = [r for r in read_prompts() if not args.only or r[0] in args.only]
        passed = 0
        with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
            for (number, prompt, kind, expected), ok, reason in pool.map(run, rows):
                passed += ok
                print(f"{'pass' if ok else 'FAIL'} {number:2} {kind} {', '.join(expected)}: {reason}", flush=True)
        print(f"\n{args.agent}: {passed} of {len(rows)}")
        sys.exit(0 if passed >= (PASS_MARK if len(rows) == 15 else len(rows)) else 1)


if __name__ == "__main__":
    main()
