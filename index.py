#!/usr/bin/env python3
"""Manage the skills in personal/. Run `python3 index.py --help`."""
import argparse
import concurrent.futures
import datetime
import difflib
import fcntl
import json
import os
import re
import shlex
import shutil
import signal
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


NO_REVIEW = "AI review: not done yet for this commit."
NOT_SCANNED = "SkillSpector could not scan"
JUNK = {".DS_Store", "__pycache__"}
BELOW = ", not flagged but with HIGH or CRITICAL findings: "
# A repo's .gitattributes or the user's Git settings must not hide a change.
DIFF = ("diff", "--text", "--no-ext-diff", "--no-textconv", "--no-color")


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


def safe(text, keep=""):
    """Text from a repo, without characters that could move the cursor or hide other text."""
    return "".join(c if c.isprintable() or c in keep else "?" for c in text)


def quote_author(text):
    text = safe(re.sub(r"[\[\]()→`<>]", "", " ".join(text.split())))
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
        if not str(where).isprintable() or "→" in str(where):
            continue  # such a folder name could fake or break a catalog line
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
                try:
                    if not file.resolve().is_relative_to(repo.resolve()):
                        warnings.append(f"link to a file outside the repo: {where}")
                except (OSError, RuntimeError):  # Python before 3.13 raises on links that go in circles
                    warnings.append(f"broken link: {where}")
            elif name == "package.json":
                hooks = re.findall(r'"(preinstall|install|postinstall|prepare)"\s*:', file.read_text(errors="replace"))
                if hooks:
                    warnings.append(f"runs on install ({', '.join(hooks)}): {where}")
            elif file.suffix in (".js", ".cjs", ".mjs", ".ts", ".py", ".sh"):
                text = file.read_text(errors="replace")
                if max(map(len, text.splitlines()), default=0) > 5000:
                    warnings.append(f"unreadable script: {where}")
    return [safe(w) for w in warnings]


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
            raise Stop(f"{NOT_SCANNED} {folder}: {error} {detail}") from error
    findings = [safe(f"{i['severity']} {i['location']['file']}:{i['location'].get('start_line') or 1} "
                     f"{i.get('pattern') or i['id']}: {i.get('explanation', '')}") for i in data["issues"]]
    if any(p.is_dir() for p in folder.rglob("node_modules")):
        level = level if level in SERIOUS else "HIGH"
        findings.insert(0, "HIGH node_modules bundled in the skill")
    return level, findings


def have_scanner():
    return shutil.which("skillspector") is not None


def scan_folders(folders, strict=True):
    """{name: (level, findings)}. A skill that can't be scanned raises Stop, or is HIGH if not strict."""
    def scan(folder):
        try:
            return scan_skill(folder)
        except Stop as problem:
            if strict:
                raise
            return "HIGH", [safe(str(problem))]

    if not have_scanner():
        raise Stop(f"SkillSpector is not installed. Install it with:\n  {SCANNER}")
    with concurrent.futures.ThreadPoolExecutor(os.cpu_count() or 2) as pool:
        return dict(zip(folders, pool.map(scan, folders.values())))


def below_flag(results):
    """{name: its HIGH and CRITICAL findings} for skills whose overall score is too low to be flagged."""
    found = {n: [f for f in findings if f.startswith(SERIOUS)] for n, (level, findings) in results.items()
             if level not in SERIOUS}
    return {n: f for n, f in found.items() if f}


def scan_line(commit, results):
    serious = [f"{n} ({level})" for n, (level, _) in results.items() if level in SERIOUS]
    below = below_flag(results)
    minor = sum(1 for n, (level, found) in results.items() if found and level not in SERIOUS and n not in below)
    outcome = f"flagged: {', '.join(serious)}" if serious else "nothing flagged" if below else "nothing serious"
    if minor:
        outcome += f", {minor} with minor findings"
    if below:
        outcome += BELOW + ", ".join(below)  # always last, cmd_on reads it back
    return f"commit {commit}, scanned {datetime.date.today()}, {outcome}"


def warning_line(warnings):
    more = f", and {len(warnings) - 10} more" if len(warnings) > 10 else ""
    return f"Warnings: {clean('; '.join(warnings[:10]))}{more}"


def show_scan(results, warnings):
    for warning in warnings:
        print(f"! {warning}")
    for name, (level, findings) in results.items():
        if level in SERIOUS:
            print(f"! {name} is flagged {level}")
            for finding in findings:
                print(f"    {finding}")
    below = below_flag(results)
    for name, findings in below.items():
        print(f"! {name} is not flagged, because its overall score is {results[name][0]}, but it has:")
        for finding in findings:
            print(f"    {finding}")
    minor = [n for n, (level, found) in results.items() if found and level not in SERIOUS and n not in below]
    if minor:
        print(f"Minor findings in: {', '.join(minor)}")
    if not warnings and not any(found for _, found in results.values()):
        print("The scan found nothing. Pattern scans miss most attacks, so this means little.")


# --- personal/, a Git repo of its own ----------------------------------------

def hide_password(text):
    return re.sub(r"//[^/@\s]*@", "//", text)


def git(*args, cwd=None, check=True):
    """Run Git without hooks, prompts or signing. Returns its output."""
    options = ["-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", "-c", "advice.detachedHead=false"]
    done = subprocess.run(["git", *options, *args], cwd=cwd or PERSONAL, capture_output=True, text=True,
                          errors="replace", stdin=subprocess.DEVNULL, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    if check and done.returncode:
        raise Stop(hide_password(f"git {' '.join(args[:3])} failed:\n{(done.stderr or done.stdout).strip()}"))
    return done.stdout.strip()


def commit(message, *paths):
    """Commit everything in personal/, or only the given paths. Pushes if there is a backup."""
    git("add", "-A", *(["--", *paths] if paths else []))
    if not git("diff", "--cached", "--name-only"):
        return False
    who = [] if git("config", "user.email", check=False) else [
        "-c", "user.name=skill-index", "-c", "user.email=skill-index@localhost"]
    git(*who, "commit", "-q", "-m", message)
    if backup_address():
        try:
            push()
        except Stop as problem:
            print(f"! Saved here, but not backed up: {problem}")
    return True


def push():
    try:
        git("push", "-q", "origin", "HEAD:main")
    except Stop as problem:
        if "rejected" not in str(problem):
            raise
        raise Stop(f"the backup has changes from another computer. To combine them, run:\n"
                   f"  git -C '{PERSONAL}' pull --no-rebase origin main\n  '{ROOT / 'install.sh'}'\n"
                   f"  python3 '{Path(__file__).resolve()}' backup\n"
                   "If Git reports a conflict, run the last one to see what to do.") from problem


def check_merge():
    """Stop while two computers are half combined: the catalog can't be trusted then."""
    if not (PERSONAL / ".git/MERGE_HEAD").exists():
        return
    files = git("diff", "--name-only", "--diff-filter=U").splitlines()
    todo = (f"In these files, keep what you want from both computers, with one line per skill, and delete the lines that "
            f"start with <<<<<<<, ======= and >>>>>>>:\n  " + "\n  ".join(files) + "\nAgents: ask the user which on or off to keep.\nThen run:\n") if files else "Run:\n"
    raise Stop(f"Changes from two computers are only half combined, so nothing was changed. {todo}"
               f"  git -C '{PERSONAL}' add -A\n  git -C '{PERSONAL}' commit --no-edit\n  '{ROOT / 'install.sh'}'\n"
               f"  python3 '{Path(__file__).resolve()}' backup\n"
               f"To go back to how this computer was: git -C '{PERSONAL}' merge --abort")


def backup_address():
    """Where the backup is, without any password in the address."""
    return hide_password(git("remote", "get-url", "origin", check=False))


def commit_hand_edits(command):
    """Keep what the user edited out of the next command's commit."""
    for inner in (PERSONAL / "mine").rglob(".git"):
        raise Stop(f"{inner.parent} is a Git repo of its own, so its files would not be backed up. Nothing was changed.\n"
                   f"Move {inner} somewhere else, then try again.")
    if (PERSONAL / ".git").exists() and git("status", "--porcelain"):
        commit("authors: edited by hand", "authors.md")
        if command != "save":  # save puts the edits and the new catalog in one commit
            commit("edited by hand")


def load():
    if not CATALOG.exists():
        raise Stop(f"nothing is installed yet. Run {ROOT / 'install.sh'}")
    return parse(CATALOG.read_text())


def save(head, sections):
    text = render(head, sections)
    parse(text)  # never write a catalog that can't be read back
    CATALOG.write_text(text)


def put_back(command, catalog, head):
    """After a failed command, go back to the last commit. Edits made by hand are never touched."""
    if catalog is None:
        return
    nothing_committed = git("rev-parse", "HEAD", check=False) == head
    if command == "save":  # here the hand edits are not committed yet
        if nothing_committed:
            git("reset", "-q", check=False)
            CATALOG.write_text(catalog)
        return
    try:
        if git("status", "--porcelain"):
            git("reset", "-q", "--hard")
            git("clean", "-fdq", "--", "notes")
            match_repos()
    except Stop as problem:
        if nothing_committed:
            CATALOG.write_text(catalog)
        print(f"! Not everything could be put back: {problem}")


def repo_path(repo):
    return PERSONAL / "repos" / repo


def on_disk(repo):
    """The commit of a repo on disk, or nothing if it isn't downloaded."""
    path = repo_path(repo)
    return git("rev-parse", "HEAD", cwd=path) if (path / ".git").exists() else ""


def need_repo(repo):
    if not on_disk(repo):
        raise Stop(f"{repo} is not downloaded. Run {ROOT / 'install.sh'} to try again.")


def changed_files(repo):
    """Files in a repo that differ from its commit, without junk left by Finder or Python."""
    lines = git("status", "--porcelain", cwd=repo_path(repo)).splitlines()
    return [line for line in lines if not (line.startswith("?? ") and JUNK & set(line[3:].strip('"').split("/")))]


def clear_repo(repo):
    """Take a repo's files away, but keep its place. Its files must never be a version nobody scanned."""
    path = repo_path(repo)
    where = str(path.relative_to(PERSONAL))
    shutil.rmtree(path, ignore_errors=True)
    git("reset", "-q", "--", where, check=False)
    if git("ls-files", "--", where):
        path.mkdir(parents=True)  # without the folder, `git add -A` would drop the recorded commit


def fetch_repo(repo, sha=""):
    """Put a repo in place as a submodule, at a commit or at the newest one."""
    path = repo_path(repo)
    where = str(path.relative_to(PERSONAL))
    new = not on_disk(repo)
    try:
        if new:
            if git("ls-files", "--", where):
                git("submodule", "update", "--init", "--depth", "1", "--", where)
            else:
                git("submodule", "add", "--force", "--depth", "1", "--", f"https://github.com/{repo}", where)
        if sha and on_disk(repo) != sha:
            git("checkout", "-q", "--detach", sha, cwd=path, check=False)  # works offline if we had it before
        if on_disk(repo) != sha:
            git("fetch", "-q", "--depth", "1", "origin", sha or "HEAD", cwd=path)
            git("checkout", "-q", "--detach", "FETCH_HEAD", cwd=path)
    except BaseException:
        if new:
            clear_repo(repo)
        raise
    git("add", "--", where)
    return on_disk(repo)


# --- install -----------------------------------------------------------------

PARAGRAPH = ("Skills: most are not loaded. Before improvising a multi-step workflow, or in an area where you have "
             "no loaded skill, use skill-index. If nothing fits, carry on.")
AUTHORS = """# Repos I trust

Only you edit this file. Agents never do. One exact address per line.

"""


def ask(question, yes):
    if yes:
        return True
    if not sys.stdin.isatty():
        print("  Skipped: run install.sh in a terminal to answer, or add --yes.")
        return False
    return input(f"{question} [y/N] ").strip().lower() in ("y", "yes")


def create_personal():
    PERSONAL.mkdir(exist_ok=True)
    if not (PERSONAL / ".git").exists():
        git("init", "-q", "-b", "main")
    exclude = PERSONAL / ".git/info/exclude"
    exclude.parent.mkdir(exist_ok=True)
    exclude.write_text("".join(f"{name}\n" for name in sorted(JUNK)))
    if not CATALOG.exists():
        shutil.copy(ROOT / "catalog.default.md", CATALOG)
    head, sections = load()
    authors = PERSONAL / "authors.md"
    if not authors.exists():
        authors.write_text(AUTHORS + "".join(f"- github.com/{s.repo}\n" for s in sections if "/" in s.repo))
    missing = []
    for section in sections:
        here = "/" in section.repo and on_disk(section.repo)
        if "/" not in section.repo or here and here == (section.commit or here):
            continue
        print(f"Fetching {section.repo}")
        try:
            fetch_repo(section.repo, section.commit)
        except Stop as problem:
            missing.append(section.repo)
            print(f"! {problem}")
            if on_disk(section.repo) and changed_files(section.repo):
                print(f"! {repo_path(section.repo)} has changes of yours and is not the version that was scanned.")
            else:
                clear_repo(section.repo)
    commit("install")
    return missing


def link_skill(yes):
    target = ROOT / "skill"
    todo = []
    for folder in (".claude/skills", ".agents/skills", ".freehand/skills"):
        link = Path.home() / folder / "skill-index"
        if link.is_symlink() and link.resolve() == target:
            continue
        if link.exists() and not link.is_symlink():
            print(f"! {link} already exists and is not a link. Move it away and run this again.")
            continue
        todo.append(link)
    if not todo:
        return
    print("\nLink the skill for Claude Code, OpenCode, Pi and Freehand:")
    for link in todo:
        old = f" (now points to {os.readlink(link)})" if link.is_symlink() else ""
        print(f"  {link} → {target}{old}")
    if ask("Create these links?", yes):
        for link in todo:
            link.parent.mkdir(parents=True, exist_ok=True)
            link.unlink(missing_ok=True)
            link.symlink_to(target)


def add_paragraph(yes):
    home = Path.home()
    files = [home / ".claude/CLAUDE.md", home / ".pi/agent/AGENTS.md", home / ".freehand/AGENTS.md"]
    # OpenCode reads ~/.claude/CLAUDE.md until this file exists, so it is never created here.
    opencode = home / ".config/opencode/AGENTS.md"
    if opencode.exists():
        files.append(opencode)
    todo = [f for f in files if not f.exists() or PARAGRAPH not in f.read_text()]
    if not todo:
        return
    print(f"\nTell your agents when to use it, by adding this paragraph:\n  {PARAGRAPH}\nto:")
    for file in todo:
        print(f"  {file}{'' if file.exists() else ' (new)'}")
    if ask("Add it?", yes):
        for file in todo:
            file.parent.mkdir(parents=True, exist_ok=True)
            old = file.read_text().rstrip() if file.exists() else ""
            file.write_text(f"{old}\n\n{PARAGRAPH}\n" if old else f"{PARAGRAPH}\n")


def allow_reading(yes):
    file = Path.home() / ".claude/settings.json"
    rule = f"Read(/{ROOT}/**)"
    try:
        settings = json.loads(file.read_text()) if file.exists() else {}
        allowed = settings.setdefault("permissions", {}).setdefault("allow", [])
        if rule in allowed:
            return
        allowed.append(rule)
    except (ValueError, AttributeError, TypeError):
        print(f"\n! {file} could not be read as settings. Add {rule} to permissions.allow yourself.")
        return
    print(f"\nLet Claude Code read the skills without asking each time:\n  add {rule} to {file}")
    if ask("Add it?", yes):
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n")


BACKUP = "my-skill-index"


def have_gh():
    return bool(shutil.which("gh")) and subprocess.run(
        ["gh", "auth", "status"], stdin=subprocess.DEVNULL, capture_output=True).returncode == 0


def cmd_backup(args):
    load()
    if backup_address():
        push()
        print(f"Backed up to {backup_address()}. Every change is pushed there.")
        return
    if args.address:
        git("remote", "add", "origin", args.address)
        try:
            git("push", "-q", "-u", "origin", "HEAD:main")
        except Stop:
            git("remote", "remove", "origin")
            raise
    elif not have_gh():
        print(f"GitHub's gh tool is not installed or not signed in. To back up by hand:\n"
              f"1. Create an empty private repo called {BACKUP} at https://github.com/new\n"
              f"2. Run: python3 '{Path(__file__).resolve()}' backup https://github.com/YOU/{BACKUP}.git")
        return
    elif not args.yes:
        print(f"This creates a private GitHub repo called {BACKUP} with your list of skills, notes, trusted repos and "
              "own skills, and pushes every change to it. If the user says yes, run backup --yes.")
        return
    else:
        done = subprocess.run(["gh", "repo", "create", BACKUP, "--private", "--source", str(PERSONAL), "--remote",
                               "origin", "--push"], stdin=subprocess.DEVNULL, capture_output=True, text=True)
        if done.returncode:
            git("remote", "remove", "origin", check=False)
            raise Stop(f"The backup was not set up:\n{done.stderr.strip()}\nIf {BACKUP} already exists on GitHub, "
                       "run backup with its address, or restore from it.")
    print(f"Backed up to {backup_address()}. Every change is pushed there from now on.")


def last_commit():
    return git("rev-parse", "-q", "--verify", "HEAD", check=False)


def has_choices():
    """Whether personal/ holds anything besides a first install."""
    if not (PERSONAL / ".git").exists() or not last_commit():
        return False
    return bool(backup_address() or git("status", "--porcelain", "--ignore-submodules=dirty")
                or git("rev-list", "--count", "HEAD") != "1")


def restore(address):
    """Get personal/ back from a backup. Never replaces choices made on this computer."""
    if has_choices():
        raise Stop(f"{PERSONAL} already has your choices in it. Move that folder away first to restore a backup.")
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        copy = Path(tmp) / "personal"
        if address:
            git("clone", "-q", "--", address, str(copy), cwd=ROOT)
        elif have_gh():
            done = subprocess.run(["gh", "repo", "clone", BACKUP, str(copy), "--", "-q"], stdin=subprocess.DEVNULL,
                                  capture_output=True, text=True)
            if done.returncode:
                raise Stop(f"Could not get {BACKUP} from GitHub:\n{done.stderr.strip()}")
        else:
            raise Stop("GitHub's gh tool is not installed or not signed in. Run it with your backup's address:\n"
                       f"  ./install.sh --restore https://github.com/YOU/{BACKUP}.git")
        if not (copy / "catalog.md").exists():
            raise Stop("That repo is not a skill-index backup: it has no catalog.md.")
        if PERSONAL.exists():
            old = ROOT / f"personal-old-{datetime.datetime.now():%Y%m%d-%H%M%S}"
            PERSONAL.rename(old)
            print(f"The old folder is kept as {old}")
        copy.rename(PERSONAL)
    print(f"Restored your choices from {backup_address()}")


def cmd_install(args):
    if args.restore is not None:
        restore(args.restore)
    elif (PERSONAL / "authors.md").exists() and (PERSONAL / ".git").exists() and last_commit():
        commit_hand_edits("install")
    missing = create_personal()
    link_skill(args.yes)
    add_paragraph(args.yes)
    allow_reading(args.yes)
    print('\nReady. Start a new agent session and say "show my skills".')
    if missing:
        raise Stop(f"\nCould not download {', '.join(missing)}, so those skills can't be used yet. Run install.sh again "
                   f"later. If a repo is gone for good, run: python3 '{Path(__file__).resolve()}' remove OWNER/REPO")


# --- commands ----------------------------------------------------------------

def pick(sections, name, prefer_on=False):
    """The one (section, skill) meant by `name` or `owner/repo/name`."""
    repo, _, short = name.rpartition("/")
    found = [(sec, sk) for sec in sections for sk in sec.skills
             if sk.name == short and (not repo or sec.repo == repo)]
    if prefer_on and len(found) > 1:
        found = [f for f in found if f[1].on] or found
    if len(found) == 1:
        return found[0]
    if found:
        raise Stop(f"{short} is in more than one repo. Use one of:\n" + "\n".join(f"  {s.repo}/{short}" for s, _ in found))
    names = {sk.name for sec in sections for sk in sec.skills}
    close = difflib.get_close_matches(short, names, 3, 0.5) or [n for n in sorted(names) if short in n][:3]
    raise Stop(f"there is no skill called {name}." + (f" Did you mean: {', '.join(close)}?" if close else ""))


def with_needs(sections, picked):
    """The picked skills and everything they need."""
    todo, seen = list(picked), []
    while todo:
        section, skill = todo.pop(0)
        if any(skill is s for _, s in seen):
            continue
        seen.append((section, skill))
        for name in skill.needs:
            same_repo = [(section, s) for s in section.skills if s.name == name]
            try:
                todo.append(same_repo[0] if same_repo else pick(sections, name, prefer_on=True))
            except Stop:
                print(f"! {skill.name} needs {name}, which is not in the catalog.")
    return seen


def approve(name, reason):
    """Only a person can pass this. Nothing skips it: no flag, no environment variable."""
    if not sys.stdin.isatty():
        raise Stop(f"{reason}\nOnly a person can approve this, so nothing was changed. If you are an agent, don't "
                   f"answer it. Ask the user to run this in their own terminal:\n"
                   f"  python3 '{Path(__file__).resolve()}' {shlex.join(sys.argv[1:])}")
    print(reason)
    if input(f"Type {name} to approve, or press Enter to stop: ").strip() != name:
        raise Stop("Not approved. Nothing was changed.")


REPO = re.compile(r"(?:https://)?(?:github\.com/)?([A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_-][A-Za-z0-9._-]*?)(?:\.git)?/?")


def repo_name(text):
    match = REPO.fullmatch(text.strip())
    if not match:
        raise Stop(f"{text} is not a GitHub repo. Write it as owner/repo.")
    return match[1]


def trusted(repo):
    """The repo as written in authors.md. Raises Stop if it isn't there."""
    file = PERSONAL / "authors.md"
    for line in file.read_text().splitlines() if file.exists() else []:
        match = REPO.fullmatch(line[2:].strip()) if line.startswith("- ") and "github.com/" in line else None
        if match and match[1].lower() == repo.lower():
            return match[1]
    raise Stop(f"{repo} is not on your list of trusted repos, so nothing was downloaded.\n"
               f"If you trust its author, add this line to {file} yourself:\n\n- github.com/{repo}\n\n"
               "Check the exact address first: fake repos copy familiar names. Agents must not edit that file.")


def find_section(sections, repo):
    for section in sections:
        if section.repo.lower() == repo.lower():
            return section
    raise Stop(f"{repo} is not in your catalog. You have: {', '.join(s.repo for s in sections if '/' in s.repo)}")


def new_skill(repo, name, folder, level):
    file = folder / "SKILL.md"
    path = f"repos/{repo}/{file.relative_to(repo_path(repo))}"
    return Skill(name, quote_author(front_matter(file)["description"]), path, flag=level if level in SERIOUS else "")


def drop_repo(repo):
    """Take a repo out of personal/. Git keeps its history, so undo can bring it back."""
    where = f"repos/{repo}"
    git("rm", "-q", "--cached", "--ignore-unmatch", "--", where)
    for file in (["-f", ".gitmodules"], []):
        git("config", *file, "--remove-section", f"submodule.{where}", check=False)
    shutil.rmtree(repo_path(repo), ignore_errors=True)
    if not any(repo_path(repo).parent.glob("*")):
        shutil.rmtree(repo_path(repo).parent, ignore_errors=True)


def cmd_add(args):
    head, sections = load()
    repo = trusted(repo_name(args.repo))
    if any(s.repo.lower() == repo.lower() for s in sections):
        raise Stop(f"{repo} is already added. To get its newest version, use update.")
    scanner = have_scanner()
    if not scanner:
        approve(repo, f"SkillSpector is not installed, so {repo} can't be scanned. Install it with:\n  {SCANNER}")
    print(f"Fetching {repo}")
    try:
        sha = fetch_repo(repo)
        folders = find_skills(repo_path(repo))
        if not folders:
            raise Stop(f"{repo} has no skills.")
        if scanner:
            print(f"Scanning {len(folders)} skills")
        results = scan_folders(folders, strict=False) if scanner else {}
        warnings = repo_warnings(repo_path(repo))
    except BaseException:
        drop_repo(repo)
        git("reset", "-q", "--hard")
        raise
    section = Section(repo, [scan_line(sha, results) if scanner else f"commit {sha}, not scanned"])
    if warnings:
        section.info.append(warning_line(warnings))
    section.info.append(NO_REVIEW)
    section.skills = [new_skill(repo, n, f, results.get(n, ("",))[0]) for n, f in folders.items()]
    sections.append(section)
    save(head, sections)
    commit(f"add: {repo}")
    if scanner:
        show_scan(results, warnings)
    else:
        print("! Not scanned.", *(f"! {w}" for w in warnings), sep="\n")
    print(f"\nAdded {repo}. All its skills are off:")
    for skill in section.skills:
        print(f"  {skill.name}{f' (flagged: {skill.flag})' if skill.flag else ''}: {skill.text}")


def cmd_remove(args):
    head, sections = load()
    section = find_section(sections, repo_name(args.repo))
    sections.remove(section)
    left = {s.name for sec in sections for s in sec.skills}
    for other in (s for sec in sections for s in sec.skills if s.on):
        for name in set(other.needs) & {s.name for s in section.skills} - left:
            print(f"! {other.name} is on and needs {name}.")
    drop_repo(section.repo)
    save(head, sections)
    commit(f"remove: {section.repo}")
    print(f"Removed {section.repo}. Your notes for its skills are kept.")


def scan_version(section, sha):
    """(skills, scan results, warnings) of a fetched version, without touching the current one."""
    cache = PERSONAL / ".git" / f"scan-{sha}.json"
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp).resolve() / "new"
        path = repo_path(section.repo)
        git("worktree", "add", "-q", "--detach", str(copy), sha, cwd=path)
        try:
            folders = find_skills(copy)
            results = json.loads(cache.read_text()) if cache.exists() else {}
            todo = {n: f for n, f in folders.items() if n not in results}
            if todo or not cache.exists():
                print(f"Scanning {len(todo)} skills in the new version of {section.repo}")
                results.update(scan_folders(todo, strict=False))
                # a scan that failed is not kept, so it is tried again next time
                cache.write_text(json.dumps({n: r for n, r in results.items()
                                             if not any(f.startswith(NOT_SCANNED) for f in r[1])}))
            names = {n: str(f.relative_to(copy)) for n, f in folders.items()}
            return names, results, repo_warnings(copy)
        finally:
            git("worktree", "remove", "--force", str(copy), cwd=path)


def show_update(section, sha):
    path = repo_path(section.repo)
    names, results, warnings = scan_version(section, sha)
    show_scan(results, warnings)
    old = {s.name: s for s in section.skills}
    for title, found in (("New skills", set(names) - set(old)), ("Removed skills", set(old) - set(names))):
        if found:
            print(f"{title}: {', '.join(sorted(found))}")
    print("\nAll changed files:\n" + safe(git(*DIFF, "--stat=100", section.commit, sha, cwd=path), "\n\t"))
    changes = []
    for skill in (s for s in section.skills if s.on):
        before = str(Path(skill.path).parent.relative_to(f"repos/{section.repo}"))
        after = names.get(skill.name, before)
        if after == before:
            changes.append(git(*DIFF, section.commit, sha, "--", before, cwd=path))
        else:
            trees = [f"{c}:{'' if f == '.' else f}" for c, f in ((section.commit, before), (sha, after))]
            changes.append(f"! {skill.name} moved from {before} to {after}\n" + git(*DIFF, *trees, cwd=path))
    print("\nChanges in skills that are on:\n" + (safe("\n".join(filter(None, changes)), "\n\t") or "none"))
    script = f"python3 '{Path(__file__).resolve()}'"
    print(f"\nNothing has changed yet. Every change: git -C '{path}' {' '.join(DIFF)} {section.commit[:12]} {sha[:12]}"
          f"\nTo accept this version: {script} update {section.repo} --accept {sha}")


def accept_update(head, sections, section, sha):
    path = repo_path(section.repo)
    if not re.fullmatch(r"[0-9a-f]{40}", sha) or not (PERSONAL / ".git" / f"scan-{sha}.json").exists():
        raise Stop(f"{sha} was not shown yet. Run update {section.repo} first.")
    names, results, warnings = scan_version(section, sha)
    git("checkout", "-q", "--detach", sha, cwd=path)
    old = {s.name: s for s in section.skills}
    section.skills = []
    for name, where in names.items():
        level = results[name][0]
        fresh = new_skill(section.repo, name, path / where, level)
        skill = old.get(name, fresh)
        skill.path, skill.flag = fresh.path, fresh.flag
        if skill.on and skill.flag:
            skill.on = False
            print(f"! {name} is flagged {level} in this version, so it is off now. Only you can turn it on again.")
        section.skills.append(skill)
    for name in sorted(set(old) - set(names)):
        if old[name].on:
            print(f"! {name} was on, but the author removed it.")
    section.info = [scan_line(sha, results)]
    if warnings:
        section.info.append(warning_line(warnings))
    section.info.append(NO_REVIEW)
    save(head, sections)
    commit(f"update: {section.repo}")
    print(f"Updated {section.repo}. To go back to the old version, use undo.")


def cmd_update(args):
    head, sections = load()
    if args.accept and len(args.repos) != 1:
        raise Stop("Accept one repo at a time: update owner/repo --accept COMMIT")
    chosen = [find_section(sections, repo_name(r)) for r in args.repos] or [s for s in sections if "/" in s.repo]
    if args.accept:
        trusted(chosen[0].repo)
        accept_update(head, sections, chosen[0], args.accept)
        return
    failed = []
    for section in chosen:
        path = repo_path(section.repo)
        try:
            trusted(section.repo)
        except Stop:
            if args.repos:
                raise
            print(f"! {section.repo} is no longer on your list of trusted repos, so it was skipped.")
            continue
        try:
            need_repo(section.repo)
            git("fetch", "-q", "--depth", "1", "origin", "HEAD", cwd=path)
            sha = git("rev-parse", "FETCH_HEAD", cwd=path)
        except Stop as problem:
            failed.append(f"{section.repo}: {problem}")
            continue
        if sha == section.commit:
            print(f"{section.repo} is up to date.")
        elif args.check:
            print(f"{section.repo} has a new version.")
        else:
            print(f"\n## {section.repo}: {section.commit[:12]} → {sha[:12]}")
            show_update(section, sha)
    if failed:
        raise Stop("Could not check for a new version of:\n" + "\n".join(failed))


def cmd_review(args):
    head, sections = load()
    section = find_section(sections, repo_name(args.repo))
    section.info = [i for i in section.info if not i.startswith("AI review: ")]
    section.info.append(f"AI review: {clean(' '.join(args.text))}")
    save(head, sections)
    commit(f"review: {section.repo}")
    print(section.info[-1])


def rescan(section, sha):
    """Scan a repo's skills as they are on disk and update its section."""
    folders = find_skills(repo_path(section.repo))
    print(f"Scanning {len(folders)} skills in {section.repo}")
    results = scan_folders(folders)
    for skill in section.skills:
        level = results.get(skill.name, ("", []))[0]
        skill.flag = level if level in SERIOUS else ""
        if skill.on and skill.flag:
            skill.on = False
            print(f"! {skill.name} is flagged {level} in this version, so it is off now. Only you can turn it on again.")
    rest = section.info[1:] if section.commit == sha else [NO_REVIEW]
    section.info = [scan_line(sha, results), *rest]
    return results


def cmd_list(args):
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)  # so `list | head` ends quietly
    _, sections = load()
    for section in sections:
        on = [s for s in section.skills if s.on]
        print(f"\n{section.repo}: {len(on)} of {len(section.skills)} on")
        for skill in section.skills:
            text = re.sub(r" \[[^\[\]]*\]$", "", skill.text)
            flag = f" (flagged: {skill.flag})" if skill.flag else ""
            notes = " (has notes)" if (PERSONAL / "notes" / f"{skill.name}.md").exists() else ""
            print(f"  [{'x' if skill.on else ' '}] {skill.name}: {text}{flag}{notes}")
    behind = backup_address() and git("rev-list", "--count", "origin/main..HEAD", check=False) != "0"
    print(f"\nBackup: {backup_address() or 'not backed up'}"
          + (". The last changes are not backed up. Run backup to see why." if behind else ""))


def cmd_on(args):
    head, sections = load()
    wanted = with_needs(sections, [pick(sections, name) for name in args.skills])
    turning = [(sec, sk) for sec, sk in wanted if not sk.on]
    if not turning:
        print("Already on.")
        return
    for section in {id(sec): sec for sec, _ in turning if "/" in sec.repo}.values():
        need_repo(section.repo)
        changed = changed_files(section.repo)
        if changed:
            raise Stop(f"files in {repo_path(section.repo)} were changed, so its scan no longer counts. "
                       "Undo these changes first:\n  " + "\n  ".join(changed[:10]))
        sha = on_disk(section.repo)
        if not section.scanned or section.commit != sha:
            show_scan(rescan(section, sha), [])
            save(head, sections)  # kept even if the user approves nothing below
            commit(f"scan: {section.repo}")
    turning = [(sec, sk) for sec, sk in wanted if not sk.on]
    for section, skill in turning:
        if skill.flag:
            _, findings = scan_folders({skill.name: (PERSONAL / skill.path).parent})[skill.name]
            approve(skill.name, "\n  ".join([f"{skill.name} from {section.repo} is flagged {skill.flag}:", *findings]))
    for section, skill in turning:
        skill.on = True
        if section.info and skill.name in section.info[0].partition(BELOW)[2].split(", "):
            print(f"! The scan found something HIGH or CRITICAL in {skill.name}, but did not flag it. To see it, run:\n"
                  f"  python3 '{Path(__file__).resolve()}' scan '{(PERSONAL / skill.path).parent}'")
    save(head, sections)
    names = ", ".join(sk.name for _, sk in turning)
    commit(f"on: {names}")
    print(f"On: {names}")


def cmd_off(args):
    head, sections = load()
    picked = [pick(sections, name, prefer_on=True)[1] for name in args.skills]
    turning = [skill for skill in picked if skill.on]
    if not turning:
        print("Already off.")
        return
    for skill in turning:
        skill.on = False
    for other in (s for sec in sections for s in sec.skills if s.on):
        for name in set(other.needs) & {s.name for s in turning}:
            print(f"! {other.name} is on and needs {name}.")
    save(head, sections)
    names = ", ".join(s.name for s in turning)
    commit(f"off: {names}")
    print(f"Off: {names}")


def cmd_note(args):
    _, sections = load()
    name = pick(sections, args.skill, prefer_on=True)[1].name
    file = PERSONAL / "notes" / f"{name}.md"
    file.parent.mkdir(exist_ok=True)
    old = file.read_text().rstrip() if file.exists() else f"# My notes for {name}\n"
    file.write_text(f"{old}\n- {' '.join(' '.join(args.text).split())}\n")
    commit(f"note: {name}")
    print(f"Noted for {name}. All notes for it:\n{file.read_text()}")


def last_change():
    """The newest commit that can be undone, or nothing."""
    undone = set()
    for line in git("log", "--first-parent", "--format=%H %s", check=False).splitlines():
        sha, _, subject = line.partition(" ")
        if subject.startswith("undo "):
            undone.add(subject.split()[1])
        elif subject == "install":
            return None
        elif sha not in undone and not subject.startswith(("authors: ", "scan: ")):
            return sha, subject
    return None


def match_repos():
    """Make the repos on disk match the commits recorded in personal/."""
    wanted = {}
    for line in git("ls-files", "-s", "--", "repos").splitlines():
        info, path = line.split("\t")
        if info.startswith("160000"):
            wanted[path] = info.split()[1]
    for path, sha in wanted.items():
        repo = path[len("repos/"):]
        had = on_disk(repo)
        try:
            fetch_repo(repo, sha)
        except Stop as problem:
            if had:
                raise
            print(f"! {repo} is still not downloaded: {problem}")
    for path in (PERSONAL / "repos").glob("*/*"):
        if path.is_dir() and str(path.relative_to(PERSONAL)) not in wanted:
            shutil.rmtree(path)


def cmd_undo(args):
    load()
    change = last_change()
    if not change:
        print("There is nothing to undo.")
        return
    sha, subject = change
    # Everything after this change is already undone, so the state before it is its parent.
    git("read-tree", "--reset", "-u", f"{sha}^")
    git("checkout", "-q", "HEAD", "--", "authors.md")
    match_repos()
    commit(f"undo {sha} ({subject})")
    print(f"Undone: {subject}")


def clean(text):
    """One line that can't be mistaken for another part of a catalog line."""
    return safe(re.sub(r"`|\((?:needs|flagged):? [^)]*\)", "", " ".join(text.split())).strip())


def cmd_save(args):
    """Bring the catalog in line with mine/, and commit everything edited by hand."""
    head, sections = load()
    mine = next((s for s in sections if s.repo == "mine"), None)
    if not mine:
        mine = Section("mine")
        sections.append(mine)
    folders = find_skills(PERSONAL / "mine")
    known = {s.name for s in mine.skills}
    new = [n for n in folders if n not in known]
    gone = sorted(known - set(folders))
    mine.skills = [s for s in mine.skills if s.name in folders]
    for skill in mine.skills:
        skill.path = str((folders[skill.name] / "SKILL.md").relative_to(PERSONAL))
    results = scan_folders({n: folders[n] for n in new}, strict=False) if new and have_scanner() else {}
    if any(found for _, found in results.values()):
        show_scan(results, [])
    for name in new:
        path = str((folders[name] / "SKILL.md").relative_to(PERSONAL))
        text = clean(front_matter(folders[name] / "SKILL.md")["description"]) or "no description yet"
        level = results.get(name, ("",))[0]
        flag = level if level in SERIOUS else ""
        mine.skills.append(Skill(name, text, path, on=not flag, flag=flag))
        if flag:
            print(f"! {name} is flagged {flag}, so it is off. Only you can turn it on: "
                  f"python3 '{Path(__file__).resolve()}' on mine/{name}")
        others = [s.repo for s in sections for k in s.skills if k.name == name and s is not mine]
        if others:
            print(f"! {', '.join(others)} also has a skill called {name}. Give yours another name, or say mine/{name}.")
    if not mine.skills:
        sections.remove(mine)
    save(head, sections)
    if commit("my skills: " + ", ".join([*new, *(f"{n} removed" for n in gone)] or ["edited"])):
        print(f"Your skills: {', '.join(folders) or 'none'}")
    else:
        print("Everything is saved.")


def cmd_describe(args):
    head, sections = load()
    section, skill = pick(sections, args.skill)
    skill.text = clean(" ".join(args.text))
    if args.needs is not None:
        skill.needs = [n.removeprefix(f"{section.repo}/") for n in re.split(r"[ ,]+", args.needs) if n]
        for name in skill.needs:
            if "/" in name:
                raise Stop(f"--needs takes plain names, not {name}. If more than one repo has that skill, turn on the one "
                           "you want first.")
            if not any(s.name == name for s in section.skills):
                pick(sections, name, prefer_on=True)
    match = LINE.fullmatch(str(skill))
    if not match or (match["needs"] or "") != ", ".join(skill.needs):
        raise Stop("That description does not fit on a catalog line.")
    save(head, sections)
    commit(f"describe: {skill.name}")
    print(skill)


def cmd_scan(args):
    folder = Path(args.folder).resolve()
    skills = find_skills(folder)
    if not skills:
        raise Stop(f"no SKILL.md in {folder}")
    show_scan(scan_folders(skills), repo_warnings(folder))


READ_ONLY = ("list", "scan", "install")
SKILLS = (["skills"], {"nargs": "+", "metavar": "skill", "help": "a name, or owner/repo/name"})


def only_one():
    """Let one command at a time change things. The system drops the lock when this process ends."""
    lock = os.open(ROOT, os.O_RDONLY)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError as error:
        raise Stop("another command is changing your skills, so nothing was changed. Try again when it is done.") from error


def main(argv=None):
    parser = argparse.ArgumentParser(prog="index.py", description="Manage your skills.")
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")

    def command(name, run, text, *arguments):
        sub = commands.add_parser(name, help=text, description=text)
        for flags, options in arguments:
            sub.add_argument(*flags, **options)
        sub.set_defaults(run=run, changes=name not in READ_ONLY)

    command("list", cmd_list, "show all skills by repo, and which are on")
    command("on", cmd_on, "turn skills on, with what they need", SKILLS)
    command("off", cmd_off, "turn skills off", SKILLS)
    command("note", cmd_note, "remember a rule for a skill",
            (["skill"], {}), (["text"], {"nargs": "+", "help": "the rule, in the user's words"}))
    command("undo", cmd_undo, "undo the last change")
    command("save", cmd_save, "save your own skills in personal/mine/ and anything edited by hand")
    command("describe", cmd_describe, "write a skill's catalog line",
            (["skill"], {}), (["text"], {"nargs": "+", "help": "what it does. [search, words]"}),
            (["--needs"], {"metavar": "NAMES", "help": "skills it can't work without, or an empty text for none"}))
    command("add", cmd_add, "add a repo you trust, with all its skills off", (["repo"], {"help": "owner/repo"}))
    command("remove", cmd_remove, "remove a repo, but keep your notes", (["repo"], {"help": "owner/repo"}))
    command("update", cmd_update, "show what changed in your repos, or accept a version you were shown",
            (["repos"], {"nargs": "*", "metavar": "repo", "help": "owner/repo, or nothing for all"}),
            (["--check"], {"action": "store_true", "help": "only say which repos have a new version"}),
            (["--accept"], {"metavar": "COMMIT", "help": "use this version"}))
    command("review", cmd_review, "record what the AI review of a repo found",
            (["repo"], {}), (["text"], {"nargs": "+"}))
    command("scan", cmd_scan, "scan the skills in a local folder", (["folder"], {}))
    command("install", cmd_install, "set everything up, safe to run again",
            (["--yes"], {"action": "store_true", "help": "answer yes to every question"}),
            (["--restore"], {"nargs": "?", "const": "", "metavar": "ADDRESS",
                             "help": f"first get your choices back from your backup, {BACKUP} on GitHub by default"}))
    command("backup", cmd_backup, "back up your choices to a private GitHub repo",
            (["address"], {"nargs": "?", "help": "an empty private repo you made yourself"}),
            (["--yes"], {"action": "store_true", "help": "the user said yes to creating the repo"}))
    args = parser.parse_args(argv)
    try:
        if args.changes or args.command == "install":
            only_one()
        if args.command != "scan":
            check_merge()
        if not args.changes:
            args.run(args)
            return 0
        lock = PERSONAL / ".git/index.lock"
        if lock.exists():
            raise Stop(f"Git is busy in {PERSONAL}, so nothing was changed. Try again in a moment.\n"
                       f"If nothing else is running, delete {lock}")
        commit_hand_edits(args.command)
        ours = CATALOG.exists() and (PERSONAL / ".git").exists()
        before = (CATALOG.read_text(), git("rev-parse", "HEAD", check=False)) if ours else (None, "")
        try:
            args.run(args)
        except BaseException:
            put_back(args.command, *before)
            raise
    except Stop as problem:
        print(safe(str(problem), "\n\t"), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
