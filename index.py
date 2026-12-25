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
AUTHORS = PERSONAL / "authors.md"
REPOS = PERSONAL / "repos"
REMOVED = REPOS / ".removed"
SCRIPT = f"python3 '{Path(__file__).resolve()}'"
PUBLIC = "https://github.com/dimslaev/skills-index"
COPY = "my-skill-index"
SERIOUS = ("HIGH", "CRITICAL")
SCANNER = "uv tool install --python 3.13 git+https://github.com/NVIDIA/skillspector.git@c41a67a"
AGENT_SETTINGS = (".claude", ".cursor", ".gemini", ".vscode")
NAME = re.compile(r"[a-z0-9][a-z0-9_-]*")
REPO = re.compile(r"(?:https://)?(?:github\.com/)?([A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_-][A-Za-z0-9._-]*?)(?:\.git)?/?")
AUTHOR = re.compile(r"- (?:https://)?github\.com/([A-Za-z0-9][A-Za-z0-9-]*)/?")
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
    r"(?: \(flagged: (?P<flag>HIGH|CRITICAL)(?:, approved at (?P<approved>[0-9a-f]{12}))?\))? → (?P<path>[^→]+)")


@dataclass
class Skill:
    name: str
    text: str
    path: str
    on: bool = False
    needs: list = field(default_factory=list)
    flag: str = ""
    approved: str = ""  # the commit at which a person approved it, so a merge can't move the yes to another version

    def __str__(self):
        needs = f" (needs {', '.join(self.needs)})" if self.needs else ""
        approved = f", approved at {self.approved}" if self.on and self.approved else ""
        flag = f" (flagged: {self.flag}{approved})" if self.flag else ""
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
    for number, line in enumerate(text.split("\n"), 1):  # a repo can put other line ends in its text
        if line.startswith("## "):
            repo = REPO.fullmatch(line[3:])
            if not repo or repo[1] != line[3:]:
                raise Stop(f"catalog line {number} is not a repo, written as owner/repo:\n  {line}")
            sections.append(Section(repo[1]))
        elif not sections:
            head.append(line)
        elif line.startswith("- ["):
            match = LINE.fullmatch(line)
            if not match:
                raise Stop(f"catalog line {number} is not in the right format:\n  {line}")
            needs = [n.strip() for n in (match["needs"] or "").split(",") if n.strip()]
            sections[-1].skills.append(Skill(
                match["name"], match["text"], match["path"], match["on"] == "x", needs,
                match["flag"] or "", match["approved"] or ""))
        elif line.strip():
            sections[-1].info.append(line)
    for section in sections:
        if not section.commit:
            raise Stop(f"{section.repo} has no commit in the catalog, so its version can't be checked.")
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


# --- personal/, tracked in this project's own Git repo ------------------------

LOCATIONS = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY",
             "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE", "GIT_PREFIX")
CHOICES = ("personal", ":(exclude)personal/authors.md")  # what undo looks at. Undoing an add also takes back its yes
written = {}  # the files this command wrote since its last commit, as they were before


def hide_password(text):
    return re.sub(r"//[^/@\s]*@", "//", text)


def git(*args, cwd=ROOT, check=True):
    """Run Git in exactly this repo, without hooks, prompts or signing. Returns its output."""
    options = ["commit.gpgsign=false", "core.hooksPath=/dev/null", "core.quotePath=false", "advice.detachedHead=false",
               "safe.bareRepository=explicit"]
    env = {**{k: v for k, v in os.environ.items() if k not in LOCATIONS}, "GIT_TERMINAL_PROMPT": "0",
           "GIT_CEILING_DIRECTORIES": str(Path(cwd).parent)}  # never fall back to a repo around this one
    done = subprocess.run(["git", *(part for o in options for part in ("-c", o)), *args], cwd=cwd, env=env,
                          stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace")
    if check and done.returncode:
        raise Stop(hide_password(f"git {' '.join(args[:3])} failed:\n{(done.stderr or done.stdout).strip()}"))
    return done.stdout.strip()


def commit(message, empty=False):
    """Commit what changed in personal/, and nothing else in the project."""
    git("add", "-A", "--", "personal")
    if empty or git("diff", "--cached", "--name-only", "--", "personal"):
        who = [] if git("config", "user.email", check=False) else [
            "-c", "user.name=skill-index", "-c", "user.email=skill-index@localhost"]
        git(*who, "commit", "-q", "--allow-empty", "-m", message, "--", "personal")
    written.clear()


def check_project():
    """Stop if Git is not in a state where a change to personal/ can be committed."""
    try:
        state = Path(git("rev-parse", "--absolute-git-dir"))
    except Stop as problem:
        raise Stop(f"{ROOT} has to be a Git repo of its own, not a ZIP download. Get it with:\n"
                   f"  git clone {PUBLIC}\n{problem}") from problem
    if (PERSONAL / ".git").exists():
        raise Stop(f"{PERSONAL} is from an older version, which kept it as a separate Git repo. Move that folder away, "
                   "run install.sh, then copy your notes/ and authors.md back.")
    if any((state / name).exists() for name in ("rebase-merge", "rebase-apply", "CHERRY_PICK_HEAD", "REVERT_HEAD")):
        raise Stop(f"Git is in the middle of something in {ROOT}, so nothing was changed. `git status` there says what.")
    if not (state / "MERGE_HEAD").exists():
        return
    here = f"git -C '{ROOT}'"
    files = git("diff", "--name-only", "--diff-filter=U").splitlines()
    todo = ("In these files, keep what you want from both sides, with one line per skill, and delete the lines that "
            "start with <<<<<<<, ======= and >>>>>>>:\n  " + "\n  ".join(files) + "\nAgents: ask the user which on or "
            f"off to keep.\nThen run:\n  {here} add {shlex.join(files)}\n") if files else "Run:\n"
    raise Stop(f"Two versions are only half combined, so nothing was changed. {todo}"
               f"  {here} commit --no-edit\n  '{ROOT / 'install.sh'}'\n  {SCRIPT} save\n"
               f"To go back to how this computer was: {here} merge --abort")


def load():
    if not CATALOG.exists():
        raise Stop(f"nothing is installed yet. Run {ROOT / 'install.sh'}")
    return parse(CATALOG.read_bytes().decode("utf-8", "replace"))


def put(file, text):
    """Write one of the user's files, or take it away if there is no text."""
    written.setdefault(file, file.read_text() if file.exists() else "")
    if text:
        file.parent.mkdir(exist_ok=True)
        file.write_text(text)
    else:
        file.unlink(missing_ok=True)


def save(head, sections):
    text = render(head, sections)
    parse(text)  # never write a catalog that can't be read back
    put(CATALOG, text)


def check_approvals():
    """Turn off flagged skills that nobody approved at this version. Combining two computers, or a hand edit, can
    leave them on, or without their flag."""
    head, sections = load()
    wrong = False
    for section in sections:
        scan = "\n".join(i for i in section.info if i.startswith("commit ")).replace(BELOW, "\n")
        flags = dict(re.findall(r"([a-z0-9_-]+) \((HIGH|CRITICAL)\)", scan))
        for skill in section.skills:
            if not skill.flag and skill.name in flags:
                skill.flag, wrong = flags[skill.name], True
            if skill.on and skill.flag and skill.approved != section.commit[:12]:
                skill.on, wrong = False, True
                print(f"! {skill.name} is flagged {skill.flag} and you did not approve this version, so it is off now. "
                      "Only you can turn it on again.")
    if wrong:
        save(head, sections)


def put_back():
    """After a failed command, undo what it did since its last commit. Nothing else is touched."""
    moved = CATALOG in written
    for file, text in list(written.items()):
        put(file, text)
    git("reset", "-q", "--", "personal", check=False)
    if moved:
        match_repos(load()[1])


# --- repos on disk -----------------------------------------------------------

def on_disk(path):
    """The commit of a clone, or nothing if there is no usable one."""
    return git("rev-parse", "-q", "--verify", "HEAD", cwd=path, check=False) if path.is_dir() else ""


def changed_files(path):
    """Files in a clone that differ from its commit, without junk left by Finder or Python."""
    lines = git("status", "--porcelain", cwd=path).splitlines()
    return [line for line in lines if not (line.startswith("?? ") and JUNK & set(line[3:].strip('"').split("/")))]


def fetch(repo, path, version="HEAD"):
    """Download one version of a trusted repo into a clone. The ref keeps it there, so undo works offline."""
    must_trust(repo)
    git("fetch", "-q", "--depth", "1", f"https://github.com/{repo}", version, cwd=path)
    sha = git("rev-parse", "FETCH_HEAD", cwd=path)
    git("update-ref", f"refs/skill-index/{sha}", sha, cwd=path)
    return sha


def place(repo, sha=""):
    """Put a repo on disk at one commit, or at its newest. It is never in place at another one. Returns the commit."""
    path, new = REPOS / repo, REPOS / ".new"
    here = on_disk(path)
    if here and here == sha:
        return sha
    if path.exists() and not here:
        set_aside(path)
    if sha and not path.exists() and on_disk(REMOVED / repo) == sha:
        path.parent.mkdir(parents=True, exist_ok=True)
        (REMOVED / repo).rename(path)  # as it was, with any edits made by hand
        return sha
    work = path if here else REMOVED / repo if on_disk(REMOVED / repo) else new
    try:
        if work == new:
            shutil.rmtree(new, ignore_errors=True)
            git("init", "-q", str(new))
        elif changed_files(work):
            raise Stop(f"{work} has changes of yours, so its version can't be changed. Move them away first.")
        elif not git("for-each-ref", "--contains", "HEAD", cwd=work):
            print(f"! {repo} was at a version of yours. It is kept there as the branch yours-{on_disk(work)[:12]}")
            git("branch", "-f", f"yours-{on_disk(work)[:12]}", cwd=work)
        if not sha or not git("rev-parse", "-q", "--verify", f"{sha}^{{commit}}", cwd=work, check=False):
            print(f"Fetching {repo}")
            try:
                sha = fetch(repo, work, sha or "HEAD")
            except Stop as problem:
                raise Stop(f"{repo} could not be downloaded. {problem}") from problem
        git("checkout", "-q", "--detach", sha, cwd=work)
        if work != path:
            path.parent.mkdir(parents=True, exist_ok=True)
            work.rename(path)
    finally:
        shutil.rmtree(new, ignore_errors=True)
    return sha


def set_aside(path):
    """Take a repo away, but keep its files, so undo works offline and edits made by hand are never lost."""
    old = REMOVED / path.relative_to(REPOS)
    while old.exists():
        old = old.with_name(f"{old.name}-old")
    old.parent.mkdir(parents=True, exist_ok=True)
    path.rename(old)
    if on_disk(old) and changed_files(old):
        print(f"! You changed files in {path}. They are kept in {old}")
    if not {f.name for f in path.parent.iterdir()} - JUNK:
        shutil.rmtree(path.parent)


def match_repos(sections, strict=False):
    """Make the repos on disk match the catalog. Returns those that can't be downloaded.
    If strict, stop when a repo that is here can't get to its commit."""
    missing = []
    for section in sections:
        path = REPOS / section.repo
        try:
            place(section.repo, section.commit)
        except Stop as problem:
            if strict and path.exists():
                raise
            missing.append(section.repo)
            print(f"! {problem}")
            if path.exists() and not changed_files(path):
                set_aside(path)  # it is not the version that was scanned
    listed = {str(REPOS / s.repo).lower() for s in sections}
    for path in list(REPOS.glob("[!.]*/*")):
        if path.is_dir() and str(path).lower() not in listed:
            set_aside(path)
    return missing


# --- the private copy on GitHub ----------------------------------------------

def is_public_project(address):
    return bool(re.search(r"(^|[/:])dimslaev/skills-index(\.git)?/*$", address, re.I | re.M))


def remote(name):
    """The address of a remote, without passwords."""
    return hide_password(git("remote", "get-url", name, check=False))


def pushes_to():
    """Where a push to origin goes, without passwords. It can be more than one address, on lines of their own."""
    return hide_password(git("remote", "get-url", "--push", "--all", "origin", check=False))


def backup_address():
    """Where changes are pushed to. Nothing if backup was never set up for the present origin."""
    origin = pushes_to()
    on = origin == git("config", "--local", "skill-index.backup", check=False)
    return origin if on and not is_public_project(origin) else ""


def behind():
    return git("rev-list", "--count", "origin/main..HEAD", check=False) != "0"


def gh(*args):
    return subprocess.run(["gh", *args], cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True, text=True)


def have_gh():
    return bool(shutil.which("gh")) and gh("auth", "status").returncode == 0


def is_private():
    """Whether a push to origin only goes to private GitHub repos. None if gh can't tell."""
    urls = [git("config", "--get-all", f"remote.origin.{key}", check=False) for key in ("pushurl", "url")]
    answers = []
    for url in (urls[0] or urls[1]).splitlines():
        found = re.search(r"(?:^|[/@.])github\.com(?::\d+)?[:/]([\w.-]+/[\w.-]+?)(?:\.git)?/*$", url, re.I)
        answers.append(gh("api", "--hostname", "github.com", f"repos/{found[1]}", "--jq", ".private").stdout.strip()
                       if found and have_gh() else "")
    return False if "false" in answers else True if set(answers) == {"true"} else None


def push():
    try:
        git("push", "-q", "origin", "HEAD:refs/heads/main")  # in full, or a first push without a branch fails
    except Stop as problem:
        if "[rejected]" not in str(problem):
            raise
        raise Stop(f"your private copy has changes from another computer. To combine them, run:\n"
                   f"  git -C '{ROOT}' pull --no-rebase origin main\n  '{ROOT / 'install.sh'}'\n"
                   f"  {SCRIPT} backup\nIf Git reports a conflict, run the last one to see what to do.") from problem


def start_backup(yes):
    """Push to origin from now on, if it is private."""
    origin = pushes_to()
    private = False if is_public_project(origin) else is_private()
    if private is False:
        raise Stop(f"{origin} is public, so your choices are not pushed to it. If it is your origin now, "
                   f"this lets you make a private copy instead:\n  git -C '{ROOT}' remote rename origin fork\n"
                   f"  {SCRIPT} backup")
    if private is None and not yes:
        raise Stop(f"GitHub's gh tool can't tell if {origin} is private, so nothing was pushed. Everyone "
                   f"who can read it could read your notes and choices. If you checked that it is private, run:\n"
                   f"  {SCRIPT} backup --yes")
    push()
    git("config", "--local", "skill-index.backup", origin)
    print(f"Backed up to {origin}. Every change is pushed there from now on.")


def guard():
    """Make it hard to push choices to the public project by hand, too."""
    origin = remote("origin")
    if origin and not is_public_project(origin) and not remote("upstream"):
        git("remote", "add", "upstream", PUBLIC)
    if is_public_project(remote("upstream")):
        git("remote", "set-url", "--push", "upstream", "never-push-your-choices-to-the-public-project")
    ours = ROOT / "hooks/pre-push"
    hook = ROOT / git("rev-parse", "--git-common-dir") / "hooks/pre-push"
    if git("config", "--get-all", "core.hooksPath").splitlines()[:-1]:  # the last one is our own option
        print("\n! You use core.hooksPath, so nothing stops a `git push` of your choices to the public project.")
    elif not hook.exists():
        hook.parent.mkdir(exist_ok=True)
        shutil.copy(ours, hook)
    elif hook.read_bytes() != ours.read_bytes():
        print(f"\n! {hook} already exists, so nothing stops a `git push` of your choices to the public project.")


def cmd_backup(args):
    load()
    origin = remote("origin")
    if backup_address():
        push()
        print(f"Backed up to {origin}. Every change is pushed there.")
        return
    if origin and not is_public_project(origin):  # a private copy on a new computer, or a fork
        if args.address:
            raise Stop(f"origin is {origin}. To use another repo, first run:\n  git -C '{ROOT}' remote rename origin old")
        start_backup(args.yes)
        guard()
        return
    if not args.address and not have_gh():
        print(f"GitHub's gh tool is not installed or not signed in. To back up by hand:\n"
              f"1. Create an empty private repo called {COPY} at https://github.com/new\n"
              f"2. Run: {SCRIPT} backup https://github.com/YOU/{COPY}.git --yes")
        return
    if not args.address and not args.yes:
        print(f"This creates a private GitHub repo called {COPY}: a copy of this project with your list of skills, notes "
              "and trusted authors. Every change is pushed to it. If the user says yes, run backup --yes.")
        return
    if origin:
        git("remote", "rename", "origin", "upstream")
    try:
        if args.address:
            git("remote", "add", "--", "origin", args.address)
        else:
            done = gh("repo", "create", COPY, "--private", "--source", str(ROOT), "--remote", "origin")
            if done.returncode:
                raise Stop(f"The private copy was not made:\n{done.stderr.strip()}\nIf {COPY} already exists and is "
                           "empty, run backup with its address. If it is from another computer, clone it and run its "
                           "install.sh instead.")
        start_backup(args.yes)
    except BaseException as problem:
        git("remote", "remove", "origin", check=False)
        if origin:
            git("remote", "rename", "upstream", "origin")
        if "another computer. To" in str(problem):
            raise Stop("that repo is not empty, so nothing was pushed. If it is your private copy from another computer, "
                       "clone it and run its install.sh instead.") from problem
        raise
    git("branch", "--set-upstream-to=origin/main", check=False)  # what a plain `git pull` uses
    guard()


# --- install -----------------------------------------------------------------

PARAGRAPH = ("Skills: most are not loaded. Before improvising a multi-step workflow, or in an area where you have "
             "no loaded skill, use skill-index. If nothing fits, carry on.")


def offer(question, changes, yes):
    """Show the changes, and ask before making them."""
    if not changes:
        return False
    print(f"\n{question}", *(f"  {change}" for change in changes), sep="\n")
    if yes:
        return True
    if not sys.stdin.isatty():
        print("  Skipped: run install.sh in a terminal to answer, or add --yes.")
        return False
    return input("Do this? [y/N] ").strip().lower() in ("y", "yes")


def link_skill(yes):
    target, todo = ROOT / "skill", {}
    for folder in (".claude/skills", ".agents/skills", ".freehand/skills"):
        link = Path.home() / folder / "skill-index"
        if link.exists() and not link.is_symlink():
            print(f"! {link} already exists and is not a link. Move it away and run this again.")
        elif link.resolve() != target:
            todo[link] = f"{link} → {target}" + (f" (now points to {os.readlink(link)})" if link.is_symlink() else "")
    if offer("Link the skill for Claude Code, OpenCode, Pi and Freehand?", todo.values(), yes):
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
    todo = {f: f"{f}{'' if f.exists() else ' (new)'}" for f in files if not f.exists() or PARAGRAPH not in f.read_text()}
    if offer(f"Tell your agents when to use it, by adding this paragraph to these files?\n\n{PARAGRAPH}\n", todo.values(), yes):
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
    if offer("Let Claude Code read the skills without asking each time?", [f"add {rule} to {file}"], yes):
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n")


def cmd_install(args):
    REPOS.mkdir(parents=True, exist_ok=True)
    gone = git("ls-files", "--deleted", "--", "personal").splitlines()
    if str(CATALOG.relative_to(ROOT)) in gone:
        git("checkout", "-q", "--", *gone)
        print("Your choices were deleted, but not committed that way, so they are back.")
    if not CATALOG.exists():
        shutil.copy(ROOT / "catalog.default.md", CATALOG)
    check_approvals()
    _, sections = load()
    if not AUTHORS.exists():
        shutil.copy(ROOT / "authors.default.md", AUTHORS)
    commit("edited by hand" if git("log", "-1", "--format=%h", "--", "personal", check=False) else "install")
    missing = match_repos(sections)
    guard()
    link_skill(args.yes)
    add_paragraph(args.yes)
    allow_reading(args.yes)
    origin = remote("origin")
    if not origin or is_public_project(origin):
        print('\nYour choices are only on this computer. To keep a private copy on GitHub, say "back up my skills".')
    elif not backup_address() and not is_private():
        print(f"\nYour changes are not pushed to {origin}. If it is private, run: {SCRIPT} backup")
    elif not backup_address() and offer("Push every change to your private copy?", [origin], args.yes):
        start_backup(False)
    if not args.yes and sys.stdin.isatty() and sys.stdout.isatty():
        try:
            cmd_choose(args)
        except Stop as problem:  # everything else is set up, so finish
            put_back()
            print(f"! {safe(str(problem), chr(10) + chr(9))}\nTo choose again, run: {SCRIPT} choose")
    print('\nReady. Start a new agent session and say "show my skills".')
    if missing:
        raise Stop(f"\nCould not download {', '.join(missing)}, so those skills can't be used yet. Run install.sh again "
                   f"later. If a repo is gone for good, run: {SCRIPT} remove OWNER/REPO")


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


def warn_needed(sections, gone):
    """Say which skills that are on need one that is now off or removed."""
    on = [s for section in sections for s in section.skills if s.on]
    for name in {s.name for s in gone} - {s.name for s in on}:
        for skill in (s for s in on if name in s.needs):
            print(f"! {skill.name} is on and needs {name}.")


def approve(name, reason):
    """Only a person can pass this. Nothing skips it: no flag, no environment variable."""
    if not sys.stdin.isatty():
        raise Stop(f"{reason}\nOnly a person can approve this, so nothing was changed. If you are an agent, don't "
                   f"answer it. Ask the user to run this in their own terminal:\n"
                   f"  {SCRIPT} {shlex.join(sys.argv[1:])}")
    print(reason)
    if input(f"Type {name} to approve, or press Enter to stop: ").strip() != name:
        raise Stop("Not approved. Nothing was changed.")


def repo_name(text):
    match = REPO.fullmatch(text.strip())
    if not match:
        raise Stop(f"{text} is not a GitHub repo. Write it as owner/repo.")
    return match[1]


def trusted(repo):
    """Is the author, the GitHub account that owns the repo, in authors.md?"""
    lines = AUTHORS.read_text().splitlines() if AUTHORS.exists() else []
    authors = [match[1].lower() for match in map(AUTHOR.fullmatch, map(str.strip, lines)) if match]
    return repo.split("/")[0].lower() in authors


def must_trust(repo):
    if not trusted(repo):
        author = repo.split("/")[0]
        raise Stop(f"{author} is not on your list of trusted authors, so nothing was downloaded. If the user trusts "
                   f"them again, add this line to {AUTHORS}:\n- github.com/{author}")


def ask_trust(repo, yes):
    """Ask about an author who is not on the list, before anything is downloaded. A yes puts them on it."""
    if trusted(repo):
        return
    author = repo.split("/")[0]
    question = (f"{author} is not on your list of trusted authors. Are you sure you want to add {repo}?\n"
                f"Check that you trust this author: https://github.com/{repo}\nFake repos copy familiar names.")
    if not yes:
        if not sys.stdin.isatty():
            raise Stop(f"{question}\nNothing was downloaded. Agents: ask the user this, and wait for the answer. "
                       f"Only if they say yes, run:\n  {SCRIPT} add {repo} --trust")
        print(question)
        if input("Add it? [y/N] ").strip().lower() not in ("y", "yes"):
            raise Stop("Nothing was downloaded.")
    text = AUTHORS.read_text().rstrip("\n") if AUTHORS.exists() else "# Authors I trust\n"
    put(AUTHORS, f"{text}\n- github.com/{author}\n")


def find_section(sections, repo):
    for section in sections:
        if section.repo.lower() == repo.lower():
            return section
    raise Stop(f"{repo} is not in your catalog. You have: {', '.join(s.repo for s in sections)}")


def scan_cache(repo, sha):
    """Scan results of a version, inside the clone's own Git folder. Also shows that the user saw that version."""
    return REPOS / repo / ".git" / f"scan-{sha}.json"


def read_version(section, sha, scan=True):
    """Make a section describe a version that was fetched, whatever is on disk now. Keeps what the user chose.
    Returns (scan results, warnings)."""
    repo, cache, old = section.repo, scan_cache(section.repo, sha), {s.name: s for s in section.skills}
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp).resolve() / "copy"
        git("worktree", "add", "-q", "--detach", str(copy), sha, cwd=REPOS / repo)
        try:
            folders = find_skills(copy)
            results = json.loads(cache.read_text()) if cache.exists() else {}
            todo = {n: f for n, f in folders.items() if n not in results}
            if scan and (todo or not cache.exists()):
                print(f"Scanning {len(todo)} skills in {repo}")
                results.update(scan_folders(todo, strict=False))
                # a scan that failed is not kept, so it is tried again next time
                cache.write_text(json.dumps({n: r for n, r in results.items()
                                             if not any(f.startswith(NOT_SCANNED) for f in r[1])}))
            warnings = repo_warnings(copy)
            section.skills = []
            for name, folder in folders.items():
                level = results.get(name, ("",))[0]
                file = folder / "SKILL.md"
                skill = old.get(name) or Skill(name, quote_author(front_matter(file)["description"]), "")
                skill.path = f"repos/{repo}/{file.relative_to(copy)}"
                skill.flag = level if level in SERIOUS else ""
                if skill.on and skill.flag:
                    skill.on = False
                    print(f"! {name} is flagged {level} in this version, so it is off now. Only you can turn it on again.")
                section.skills.append(skill)
        finally:
            git("worktree", "remove", "--force", str(copy), cwd=REPOS / repo)
    for name, skill in old.items():
        if skill.on and name not in folders:
            print(f"! {name} was on, but the author removed it.")
    review = [i for i in section.info if i.startswith("AI review: ") and section.commit == sha] or [NO_REVIEW]
    section.info = [scan_line(sha, results) if scan else f"commit {sha}, not scanned",
                    *([warning_line(warnings)] if warnings else []), *review]
    return results, warnings


def cmd_add(args):
    head, sections = load()
    repo = repo_name(args.repo)
    if any(s.repo.lower() == repo.lower() for s in sections):
        raise Stop(f"{repo} is already added. To get its newest version, use update.")
    ask_trust(repo, args.trust)
    scanner = have_scanner()
    if not scanner:
        approve(repo, f"SkillSpector is not installed, so {repo} can't be scanned. Install it with:\n  {SCANNER}")
    section = Section(repo)
    try:
        results, warnings = read_version(section, place(repo), scanner)
        if not section.skills:
            raise Stop(f"{repo} has no skills.")
    except BaseException:
        if (REPOS / repo).exists():
            set_aside(REPOS / repo)
        raise
    save(head, [*sections, section])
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
    warn_needed(sections, section.skills)
    save(head, sections)
    if (REPOS / section.repo).exists():
        set_aside(REPOS / section.repo)
    commit(f"remove: {section.repo}")
    print(f"Removed {section.repo}. Your notes for its skills are kept.")


def show_update(section, sha):
    path = REPOS / section.repo
    shown = Section(section.repo)
    show_scan(*read_version(shown, sha))

    def folder(skill):
        return str(Path(skill.path).parent.relative_to(f"repos/{section.repo}"))

    old, new = ({s.name: folder(s) for s in some} for some in (section.skills, shown.skills))
    for title, found in (("New skills", set(new) - set(old)), ("Removed skills", set(old) - set(new))):
        if found:
            print(f"{title}: {', '.join(sorted(found))}")
    print("\nAll changed files:\n" + safe(git(*DIFF, "--stat=100", section.commit, sha, cwd=path), "\n\t"))
    changes = []
    for skill in (s for s in section.skills if s.on):
        before = old[skill.name]
        after = new.get(skill.name, before)
        if after == before:
            changes.append(git(*DIFF, section.commit, sha, "--", before, cwd=path))
        else:
            trees = [f"{c}:{'' if f == '.' else f}" for c, f in ((section.commit, before), (sha, after))]
            changes.append(f"! {skill.name} moved from {before} to {after}\n" + git(*DIFF, *trees, cwd=path))
    print("\nChanges in skills that are on:\n" + (safe("\n".join(filter(None, changes)), "\n\t") or "none"))
    print(f"\nNothing has changed yet. Every change: git -C '{path}' {' '.join(DIFF)} {section.commit[:12]} {sha[:12]}"
          f"\nTo accept this version: {SCRIPT} update {section.repo} --accept {sha}")


def cmd_update(args):
    head, sections = load()
    if args.accept and len(args.repos) != 1:
        raise Stop("Accept one repo at a time: update owner/repo --accept COMMIT")
    chosen = [find_section(sections, repo_name(r)) for r in args.repos] or sections
    if args.accept:
        section, sha = chosen[0], args.accept
        must_trust(section.repo)
        if not re.fullmatch(r"[0-9a-f]{40}", sha) or not scan_cache(section.repo, sha).exists():
            raise Stop(f"{sha} was not shown yet. Run update {section.repo} first.")
        read_version(section, sha)
        save(head, sections)
        place(section.repo, sha)
        commit(f"update: {section.repo}")
        print(f"Updated {section.repo}. To go back to the old version, use undo.")
        return
    failed = []
    for section in chosen:
        if args.repos:
            must_trust(section.repo)
        elif not trusted(section.repo):
            print(f"! The author of {section.repo} is no longer on your list, so it was skipped.")
            continue
        try:
            place(section.repo, section.commit)
            sha = fetch(section.repo, REPOS / section.repo)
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
    to = backup_address()
    print(f"\nBackup: {to or 'not backed up'}"
          + (". The last changes are not backed up. Run backup to see why." if to and behind() else ""))


def cmd_on(args):
    head, sections = load()
    picked = [pick(sections, name) for name in args.skills]
    if all(skill.on for _, skill in with_needs(sections, picked)):
        print("Already on.")
        return
    switch(head, sections, picked, [])


def switch(head, sections, picked, gone):
    """Turn the picked skills on, with what they need, and the gone ones off, in one commit."""
    wanted = with_needs(sections, picked)
    turning = [(sec, sk) for sec, sk in wanted if not sk.on]
    for section in {id(sec): sec for sec, _ in turning}.values():
        place(section.repo, section.commit)
        changed = changed_files(REPOS / section.repo)
        if changed:
            raise Stop(f"files in {REPOS / section.repo} were changed, so its scan no longer counts. "
                       "Undo these changes first:\n  " + "\n  ".join(changed[:10]))
        if not section.scanned:
            show_scan(read_version(section, section.commit)[0], [])
            save(head, sections)  # kept even if the user approves nothing below
            commit(f"scan: {section.repo}")
    turning = [(sec, sk) for sec, sk in wanted if not sk.on]
    for section, skill in turning:
        if skill.flag:
            _, findings = scan_folders({skill.name: (PERSONAL / skill.path).parent})[skill.name]
            approve(skill.name, "\n  ".join([f"{skill.name} from {section.repo} is flagged {skill.flag}:", *findings]))
            skill.approved = section.commit[:12]
    for section, skill in turning:
        skill.on = True
        if section.info and skill.name in section.info[0].partition(BELOW)[2].split(", "):
            print(f"! The scan found something HIGH or CRITICAL in {skill.name}, but did not flag it. To see it, run:\n"
                  f"  {SCRIPT} scan '{(PERSONAL / skill.path).parent}'")
    for skill in gone:
        skill.on = False
    warn_needed(sections, gone)
    save(head, sections)
    done = [f"{word}: {', '.join(names)}" for word, names in
            (("on", [sk.name for _, sk in turning]), ("off", [sk.name for sk in gone])) if names]
    commit("; ".join(done))
    for line in done:
        print(line.capitalize())


def cmd_off(args):
    head, sections = load()
    picked = [pick(sections, name, prefer_on=True)[1] for name in args.skills]
    turning = [skill for skill in picked if skill.on]
    if not turning:
        print("Already off.")
        return
    for skill in turning:
        skill.on = False
    warn_needed(sections, turning)
    save(head, sections)
    names = ", ".join(s.name for s in turning)
    commit(f"off: {names}")
    print(f"Off: {names}")


def checklist(screen, sections):
    """Let a person tick skills on the whole screen. Returns the ids of the ticked ones, or None if they cancel."""
    import curses
    curses.raw()  # Ctrl-C comes in as a key
    try:
        curses.curs_set(0)
    except curses.error:
        pass  # some terminals can't hide the cursor
    skills = [s for section in sections for s in section.skills]
    ticked, find, typing, at, top = {id(s) for s in skills if s.on}, "", False, 0, 0

    def put_line(y, text, style=0):
        try:
            screen.addnstr(y, 0, text, max(0, width - 1), style)
        except curses.error:
            pass  # the window is too small for this line

    while True:
        rows = []
        for section in sections:
            shown = [s for s in section.skills if find.lower() in f"{section.repo} {s.name} {s.text}".lower()]
            rows += [(section, None), *((section, s) for s in shown)] if shown else []
        spots = [i for i, (_, skill) in enumerate(rows) if skill]
        at = max(0, min(at, len(spots) - 1))
        here = spots[at] if spots else 0
        height, width = screen.getmaxyx()
        room = max(1, height - 4)
        top = max(0, min(top, here - 1), here - room + 1)  # keeps the repo name above its first skill in view
        changes = sum((id(s) in ticked) != s.on for s in skills)

        screen.erase()
        put_line(0, f"Skills: {len(ticked)} of {len(skills)} on, {changes} changed", curses.A_BOLD)
        for y, (section, skill) in enumerate(rows[top:top + room], 1):
            if not skill:
                on = sum(id(s) in ticked for s in section.skills)
                put_line(y, f"{section.repo} ({on} of {len(section.skills)})", curses.A_BOLD)
                continue
            mark = "x" if id(skill) in ticked else " "
            flag = f"(flagged: {skill.flag}) " if skill.flag else ""
            text = re.sub(r" \[[^\[\]]*\]$", "", skill.text)
            put_line(y, safe(f"  [{mark}] {skill.name}: {flag}{text}"), curses.A_REVERSE if skill is rows[here][1] else 0)
        if not rows:
            put_line(1, "  No skill matches.")
        put_line(height - 2, f"Search: {find}{'_' if typing else ''}" if typing or find else "")
        put_line(height - 1, "type to search   enter done   esc clear" if typing else
                 "up/down move   space on/off   / search   enter save   q cancel", curses.A_DIM)

        key = screen.get_wch()
        if key == "\x03":
            return None
        if key in (curses.KEY_UP, curses.KEY_DOWN, curses.KEY_PPAGE, curses.KEY_NPAGE):
            at += {curses.KEY_UP: -1, curses.KEY_DOWN: 1, curses.KEY_PPAGE: -room, curses.KEY_NPAGE: room}[key]
        elif key == "\x1b":
            find, typing = "", False
        elif typing:
            if key in ("\n", "\r", curses.KEY_ENTER):
                typing = False
            elif key in ("\x7f", "\b", curses.KEY_BACKSPACE):
                find = find[:-1]
            elif isinstance(key, str) and key.isprintable():
                find, at = find + key, 0
        elif key == "/":
            typing = True
        elif key == " " and spots:
            ticked ^= {id(rows[here][1])}
        elif key in ("\n", "\r", curses.KEY_ENTER):
            return ticked
        elif key == "q":
            return None


def cmd_choose(args):
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        raise Stop(f"The checklist needs a terminal. Ask the user to run this in their own:\n  {SCRIPT} choose")
    import curses
    head, sections = load()
    curses.set_escdelay(25)
    try:
        ticked = curses.wrapper(checklist, sections)
    except curses.error as error:
        raise Stop(f"this terminal can't show the checklist ({error}). Use `on` and `off` instead.") from error
    every = [(section, skill) for section in sections for skill in section.skills]
    changed = [] if ticked is None else [(sec, sk) for sec, sk in every if (id(sk) in ticked) != sk.on]
    if not changed:
        print("Nothing was changed.")
        return
    switch(head, sections, [(sec, sk) for sec, sk in changed if not sk.on], [sk for _, sk in changed if sk.on])


def cmd_note(args):
    _, sections = load()
    name = pick(sections, args.skill, prefer_on=True)[1].name
    file = PERSONAL / "notes" / f"{name}.md"
    old = file.read_text().rstrip() if file.exists() else f"# My notes for {name}\n"
    put(file, f"{old}\n- {' '.join(' '.join(args.text).split())}\n")
    commit(f"note: {name}")
    print(f"Noted for {name}. All notes for it:\n{file.read_text()}")


def last_change():
    """The newest commit that can be undone, as (commit, message), or nothing."""
    undone = re.findall(r"^undo (\w{40}) ", git("log", "--format=%s"), re.M)
    changes = git("log", "--no-merges", "--date-order", "--format=%H %s", "--", *CHOICES).splitlines()
    for line in changes[:-1]:  # the oldest one is the first install
        sha, _, subject = line.partition(" ")
        if sha not in undone and subject != "install" and not subject.startswith("undo "):
            return sha, subject
    return None


def take_back(now, after, before):
    """`now` without the change from `before` to `after`. What was changed again since then stays."""
    if now == after:
        return before
    if not all(isinstance(part, dict) for part in (now, after, before)):
        return now
    parts = {key: take_back(now.get(key), after.get(key), before.get(key)) for key in {**before, **now}}
    return {key: part for key, part in parts.items() if part is not None}


def as_dict(sections):
    return {s.repo: {"": s.info, **{skill.name: skill for skill in s.skills}} for s in sections}


def undo_catalog(head, sections, after, before):
    """Take one change out of the catalog. This never turns on a flagged skill: only a person can."""
    approved = [(s.repo, s.commit, k.name) for s in sections for k in s.skills if k.on and k.flag]
    old = take_back(*map(as_dict, (sections, parse(after)[1], parse(before)[1])))
    sections = [Section(repo, part.pop(""), list(part.values())) for repo, part in old.items()]
    for section, skill in ((s, k) for s in sections for k in s.skills if k.on and k.flag):
        if (section.repo, section.commit, skill.name) not in approved:
            skill.on = False
            print(f"! {skill.name} is flagged {skill.flag}, so it stays off. Only you can turn it on again.")
    save(head, sections)
    match_repos(sections, strict=True)


def cmd_undo(args):
    head, sections = load()
    change = last_change()
    if not change:
        print("There is nothing to undo.")
        return
    sha, subject = change
    for name in git("diff", "--name-only", "--no-renames", f"{sha}^", sha, "--", *CHOICES).splitlines():
        file = ROOT / name
        after, before = (git("show", f"{version}:{name}", check=False) for version in (sha, f"{sha}^"))
        if file == CATALOG:
            undo_catalog(head, sections, after, before)
        elif (file.read_text().strip() if file.exists() else "") == after:
            put(file, before and f"{before}\n")
        else:
            print(f"! {name} was changed again later, so it is left as it is.")
    if subject.startswith("add: ") and AUTHORS.exists():
        after, before = (git("show", f"{v}:personal/authors.md", check=False).splitlines() for v in (sha, f"{sha}^"))
        lines = AUTHORS.read_text().splitlines(keepends=True)
        put(AUTHORS, "".join(line for line in lines if line.strip() not in set(after) - set(before)))
    commit(f"undo {sha} ({subject})", empty=True)
    print(f"Undone: {subject}")


def clean(text):
    """One line that can't be mistaken for another part of a catalog line."""
    return safe(re.sub(r"`|\((?:needs|flagged):? [^)]*\)", "", " ".join(text.split())).strip())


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
        sub.set_defaults(run=run)

    command("list", cmd_list, "show all skills by repo, and which are on")
    command("on", cmd_on, "turn skills on, with what they need", SKILLS)
    command("off", cmd_off, "turn skills off", SKILLS)
    command("choose", cmd_choose, "tick skills on and off in a list")
    command("note", cmd_note, "remember a rule for a skill",
            (["skill"], {}), (["text"], {"nargs": "+", "help": "the rule, in the user's words"}))
    command("undo", cmd_undo, "undo the last change")
    # main() already commits and pushes what was edited by hand, before and after every command
    command("save", lambda _: print("Everything is saved."), "save and back up what was edited by hand, such as a note")
    command("describe", cmd_describe, "write a skill's catalog line",
            (["skill"], {}), (["text"], {"nargs": "+", "help": "what it does. [search, words]"}),
            (["--needs"], {"metavar": "NAMES", "help": "skills it can't work without, or an empty text for none"}))
    command("add", cmd_add, "add a repo, with all its skills off", (["repo"], {"help": "owner/repo"}),
            (["--trust"], {"action": "store_true", "help": "the user said yes to an author who is not on their list"}))
    command("remove", cmd_remove, "remove a repo, but keep your notes", (["repo"], {"help": "owner/repo"}))
    command("update", cmd_update, "show what changed in your repos, or accept a version you were shown",
            (["repos"], {"nargs": "*", "metavar": "repo", "help": "owner/repo, or nothing for all"}),
            (["--check"], {"action": "store_true", "help": "only say which repos have a new version"}),
            (["--accept"], {"metavar": "COMMIT", "help": "use this version"}))
    command("review", cmd_review, "record what the AI review of a repo found",
            (["repo"], {}), (["text"], {"nargs": "+"}))
    command("scan", cmd_scan, "scan the skills in a local folder", (["folder"], {}))
    command("install", cmd_install, "set everything up, safe to run again",
            (["--yes"], {"action": "store_true", "help": "answer yes to every question"}))
    command("backup", cmd_backup, "keep a private copy on GitHub, and push every change to it",
            (["address"], {"nargs": "?", "help": "an empty private repo you made yourself"}),
            (["--yes"], {"action": "store_true", "help": "the user said yes, and an address they gave is private"}))
    args = parser.parse_args(argv)
    try:
        if args.command not in ("list", "scan"):
            only_one()
            signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))  # so a stopped command is put back too
        if args.command != "scan":
            check_project()
        if args.command in ("list", "scan"):
            args.run(args)
            return 0
        if args.command != "install" and CATALOG.exists():
            check_approvals()  # also stops here if the catalog can't be read, so that is never committed
            commit("edited by hand")  # keep it out of this command's own commit
        try:
            args.run(args)
        except BaseException:
            if args.command != "install":
                put_back()
            raise
        if backup_address() and behind():
            try:
                push()
            except Stop as problem:
                print(f"! Saved here, but not backed up: {problem}")
    except Stop as problem:
        print(safe(str(problem), "\n\t"), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
