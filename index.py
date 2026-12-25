#!/usr/bin/env python3
"""Manage the skills in personal/. Run `python3 index.py --help`."""
import argparse
import concurrent.futures
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PERSONAL = ROOT / "personal"
CATALOG = PERSONAL / "catalog.md"
SERIOUS = ("HIGH", "CRITICAL")
SCANNER = "uv tool install --python 3.13 git+https://github.com/NVIDIA/skillspector.git@c41a67a"
AGENT_SETTINGS = (".claude", ".cursor", ".gemini", ".vscode")
NAME = re.compile(r"[a-z0-9][a-z0-9_-]*")


class Stop(Exception):
    """An expected problem, shown to the user as one message."""


# --- catalog -----------------------------------------------------------------

LINE = re.compile(
    r"- \[(?P<on>[ x])\] (?P<name>[a-z0-9][a-z0-9_-]*): (?P<text>.*?)"
    r"(?: \(needs (?P<needs>[a-z0-9_, -]+)\))?"
    r"(?: \(flagged: (?P<flag>HIGH|CRITICAL)\))? → (?P<path>[^→]+)")


@dataclass
class Skill:
    name: str
    text: str
    path: str
    on: bool = False
    needs: list = field(default_factory=list)
    flag: str = ""

    def __str__(self):
        needs = f" (needs {', '.join(self.needs)})" if self.needs else ""
        flag = f" (flagged: {self.flag})" if self.flag else ""
        return f"- [{'x' if self.on else ' '}] {self.name}: {self.text}{needs}{flag} → {self.path}"


@dataclass
class Section:
    repo: str
    info: list = field(default_factory=list)
    skills: list = field(default_factory=list)

    @property
    def commit(self):
        match = re.match(r"commit ([0-9a-f]{40})", "\n".join(self.info))
        return match[1] if match else ""

    @property
    def scanned(self):
        return bool(self.info) and ", scanned " in self.info[0]

    def __str__(self):
        parts = [f"## {self.repo}", *self.info]
        if self.skills:
            parts += ["", *map(str, self.skills)]
        return "\n".join(parts)


def parse(text):
    head, sections = [], []
    for number, line in enumerate(text.splitlines(), 1):
        if line.startswith("## "):
            sections.append(Section(line[3:].strip()))
        elif not sections:
            head.append(line)
        elif line.startswith("- ["):
            match = LINE.fullmatch(line)
            if not match:
                raise Stop(f"catalog line {number} is not in the right format:\n  {line}")
            needs = [n.strip() for n in (match["needs"] or "").split(",") if n.strip()]
            sections[-1].skills.append(Skill(
                match["name"], match["text"], match["path"], match["on"] == "x", needs, match["flag"] or ""))
        elif line.strip():
            sections[-1].info.append(line)
    return "\n".join(head).strip(), sections


def render(head, sections):
    return "\n\n".join([head, *map(str, sections)]) + "\n"


# --- reading a repo, always as data ------------------------------------------

def front_matter(file):
    """The name and description in a SKILL.md, without a YAML parser."""
    text = file.read_text(encoding="utf-8", errors="replace")
    match = re.match(r"---\s*\n(.*?)\n---", text, re.S)
    found = {}
    for key in ("name", "description"):
        value = re.search(rf"^{key}:[ \t]*(.*(?:\n[ \t]+.*)*)", match[1], re.M) if match else None
        value = re.sub(r"^[>|][+-]?\s", "", value[1]) if value else ""
        found[key] = " ".join(value.split()).strip("\"'")
    return found


def quote_author(text):
    text = re.sub(r"[\[\]()→`<>]", "", " ".join(text.split()))
    text = text if len(text) <= 160 else text[:157] + "..."
    return f'not described yet, the author says "{text}"'


def find_skills(repo):
    """Every skill in a repo as {name: folder}, each name once."""
    found = {}
    for folder, dirs, files in os.walk(repo):
        dirs[:] = sorted(d for d in dirs if d not in ("node_modules", "harness", "templates") and d[0] != ".")
        file = Path(folder, "SKILL.md")
        if "SKILL.md" not in files or file.is_symlink():
            continue
        name = front_matter(file)["name"]
        if not NAME.fullmatch(name):
            name = re.sub(r"[^a-z0-9_-]+", "-", Path(folder).name.lower()).strip("-_")
        where = Path(folder).relative_to(repo)
        rank = (where.parent.name != "skills", len(where.parts), str(where))
        if name and (name not in found or rank < found[name][0]):
            found[name] = (rank, Path(folder))
    return {name: folder for name, (_, folder) in sorted(found.items())}


def repo_warnings(repo):
    """Things in a repo that a person should know about, besides the scan."""
    warnings = []
    for folder, dirs, files in os.walk(repo):
        here = Path(folder)
        dirs[:] = sorted(d for d in dirs if d != ".git")
        for name in list(dirs):
            if name == "node_modules" or name in AGENT_SETTINGS:
                kind = "bundled node_modules" if name == "node_modules" else "agent or editor settings"
                warnings.append(f"{kind}: {(here / name).relative_to(repo)}")
                dirs.remove(name)
        for name in files:
            file = here / name
            where = file.relative_to(repo)
            if file.is_symlink():
                if not file.resolve().is_relative_to(repo.resolve()):
                    warnings.append(f"link to a file outside the repo: {where}")
            elif name == "package.json":
                hooks = re.findall(r'"(preinstall|install|postinstall|prepare)"\s*:', file.read_text(errors="replace"))
                if hooks:
                    warnings.append(f"runs on install ({', '.join(hooks)}): {where}")
            elif file.suffix in (".js", ".cjs", ".mjs", ".ts", ".py", ".sh"):
                text = file.read_text(errors="replace")
                if max(map(len, text.splitlines()), default=0) > 5000:
                    warnings.append(f"unreadable script: {where}")
    return warnings


# --- scanning ----------------------------------------------------------------

def scan_skill(folder):
    """(level, findings) from SkillSpector for one skill folder."""
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp, "report.json")
        try:
            done = subprocess.run(
                ["skillspector", "scan", str(folder), "--no-llm", "--format", "json", "--output", str(report)],
                cwd=tmp, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=600)
            data = json.loads(report.read_text())
            level = data["risk_assessment"]["severity"]
            if not data["execution_successful"]:
                raise ValueError("the scan did not finish")
        except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as error:
            detail = done.stderr.strip()[-300:] if "done" in locals() else ""
            raise Stop(f"SkillSpector could not scan {folder}: {error} {detail}") from error
    findings = [f"{i['severity']} {i['location']['file']}:{i['location'].get('start_line') or 1} "
                f"{i.get('pattern') or i['id']}: {i.get('explanation', '')}" for i in data["issues"]]
    if any(p.is_dir() for p in folder.rglob("node_modules")):
        level = level if level in SERIOUS else "HIGH"
        findings.insert(0, "HIGH node_modules bundled in the skill")
    return level, findings


def have_scanner():
    return shutil.which("skillspector") is not None


def scan_folders(folders):
    """{name: (level, findings)}. Raises Stop if any scan can't run."""
    if not have_scanner():
        raise Stop(f"SkillSpector is not installed. Install it with:\n  {SCANNER}")
    with concurrent.futures.ThreadPoolExecutor(os.cpu_count() or 2) as pool:
        return dict(zip(folders, pool.map(scan_skill, folders.values())))


def scan_line(commit, results):
    serious = [f"{n} ({level})" for n, (level, _) in results.items() if level in SERIOUS]
    minor = sum(1 for level, found in results.values() if found and level not in SERIOUS)
    outcome = f"flagged: {', '.join(serious)}" if serious else "nothing serious"
    if minor:
        outcome += f", {minor} with minor findings"
    return f"commit {commit}, scanned {datetime.date.today()}, {outcome}"


def show_scan(results, warnings):
    for warning in warnings:
        print(f"! {warning}")
    for name, (level, findings) in results.items():
        if level in SERIOUS:
            print(f"! {name} is flagged {level}")
            for finding in findings:
                print(f"    {finding}")
    minor = [n for n, (level, found) in results.items() if found and level not in SERIOUS]
    if minor:
        print(f"Minor findings in: {', '.join(minor)}")
    if not warnings and not any(found for _, found in results.values()):
        print("The scan found nothing. Pattern scans miss most attacks, so this means little.")


# --- commands ----------------------------------------------------------------

def cmd_scan(args):
    folder = Path(args.folder).resolve()
    skills = find_skills(folder)
    if not skills:
        raise Stop(f"no SKILL.md in {folder}")
    show_scan(scan_folders(skills), repo_warnings(folder))


def main(argv=None):
    parser = argparse.ArgumentParser(prog="index.py", description="Manage your skills.")
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")

    def command(name, run, text, *arguments):
        sub = commands.add_parser(name, help=text, description=text)
        for flags, options in arguments:
            sub.add_argument(*flags, **options)
        sub.set_defaults(run=run)

    command("scan", cmd_scan, "scan the skills in a local folder", (["folder"], {}))
    args = parser.parse_args(argv)
    try:
        args.run(args)
    except Stop as problem:
        print(problem, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
