import os
import pty
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def skill(folder, name, body="Do it.", description="Use for tests."):
    return write(Path(folder, "SKILL.md"), f"---\nname: {name}\ndescription: {description}\n---\n\n{body}\n")


class TempCase(unittest.TestCase):
    """A temporary folder, with the fake scanner first on PATH."""

    def setUp(self):
        self.tmp = self.folder()
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        (self.bin / "skillspector").symlink_to(ROOT / "tests/fake_skillspector.py")
        old = os.environ["PATH"]
        os.environ["PATH"] = f"{self.bin}:{old}"
        self.addCleanup(os.environ.__setitem__, "PATH", old)

    def folder(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return Path(tmp.name).resolve()


def run(*command, cwd=None, env=None, check=True, stdin=subprocess.DEVNULL):
    done = subprocess.run([str(c) for c in command], cwd=cwd, env=env, stdin=stdin, text=True, capture_output=True)
    if check and done.returncode:
        raise AssertionError(f"{command} failed:\n{done.stdout}{done.stderr}")
    return done


PUBLIC = "dimslaev/skills-index"
FAKE_GH = """#!/bin/sh
# Stands in for GitHub. GH holds: signed-in, and whether repos/<owner>/<repo> is private.
echo "$@" >> "$GH/log"
[ -e "$GH/signed-in" ] || exit 1
case "$1 $2" in
  "repo create")
    [ "$4 $5" = "--private --source" ] || exit 2
    [ ! -e "$GH/create-fails" ] || { echo "Name already exists on this account" >&2; exit 1; }
    git init -q --bare -b main "$REMOTES/me/$3" && mkdir -p "$GH/repos/me" && echo true > "$GH/repos/me/$3"
    git -C "$6" remote add "$8" "https://github.com/me/$3";;
  "api --hostname") cat "$GH/$4";;
esac
"""


SHARED = tempfile.TemporaryDirectory()  # deleted when the tests end


class ProjectCase(TempCase):
    """A clone of the public project and a home folder, with local repos standing in for GitHub.
    Built once, then copied for each test. Always to the same path, because the setup has full paths in it."""

    def folder(self):
        world = Path(SHARED.name).resolve() / "world"
        world.mkdir()
        self.addCleanup(shutil.rmtree, world)
        return world

    def once(self, name, build):
        """Build a state of the whole folder the first time, and copy it after that."""
        kept = self.tmp.with_name(name)
        if kept.exists():
            shutil.rmtree(self.tmp)
            shutil.copytree(kept, self.tmp, symlinks=True)
        else:
            build()
            shutil.copytree(self.tmp, kept, symlinks=True)

    def installed(self):
        """Start from a finished install. Only as the first step of a test: it replaces the whole folder."""
        self.once("installed", self.install)

    def setUp(self):
        super().setUp()
        self.home, self.remotes, self.project = self.tmp / "home", self.tmp / "remotes", self.tmp / "project"
        self.personal = self.project / "personal"
        self.gh = self.tmp / "gh"
        settings = {f"url.{self.remotes}/.insteadOf": "https://github.com/",
                    "user.name": "Test", "user.email": "test@example.com", "init.defaultBranch": "main"}
        self.env = {"HOME": str(self.home), "PATH": os.environ["PATH"], "GIT_CONFIG_NOSYSTEM": "1",
                    # Apple's Python keeps compiled files in the home folder, so each new home would start slowly
                    "PYTHONPYCACHEPREFIX": str(self.tmp.with_name("pycache")),
                    "GH": str(self.gh), "REMOTES": str(self.remotes), "GIT_CONFIG_COUNT": str(len(settings))}
        for i, (key, value) in enumerate(settings.items()):
            self.env.update({f"GIT_CONFIG_KEY_{i}": key, f"GIT_CONFIG_VALUE_{i}": value})
        self.once("fresh", self.build)
        self.addCleanup(self.assert_nothing_public)

    def build(self):
        self.home.mkdir()
        self.gh.mkdir()
        write(self.bin / "gh", FAKE_GH).chmod(0o755)
        good = self.remote("good/tools", {"tidy": "Tidy up.", "plan": "Make a plan. Use the **ask** skill.", "ask": "Ask."})
        words = self.remote("fine/words", {"prose": "Fix prose."})
        files = {name: (ROOT / name).read_text() for name in ("index.py", "install.sh", ".gitignore", "skill/SKILL.md", "hooks/pre-push")}
        self.publish({**files, "README.md": "# The project\n",
                      "authors.default.md": "# Authors I trust\n\n- github.com/good\n- github.com/fine\n", "catalog.default.md": f"""# Skills

## good/tools
commit {good}, scanned 2026-12-25, nothing serious
AI review: fine.

- [ ] ask: ask questions. [question] → repos/good/tools/skills/ask/SKILL.md
- [ ] plan: make a plan. [plan] (needs ask) → repos/good/tools/skills/plan/SKILL.md
- [x] tidy: tidy code. [clean] → repos/good/tools/skills/tidy/SKILL.md

## fine/words
commit {words}, scanned 2026-12-25, nothing serious
AI review: fine.

- [ ] prose: fix prose. [writing] → repos/fine/words/skills/prose/SKILL.md
"""})
        self.clone(PUBLIC)

    def publish(self, files):
        """Commit a new version of the public project, a bare repo like on GitHub."""
        bare, work = self.remotes / PUBLIC, self.tmp / "author"
        if not bare.exists():
            run("git", "init", "-q", "--bare", "-b", "main", bare, env=self.env)
            run("git", "clone", "-q", bare, work, env=self.env)
        for name, text in files.items():
            write(work / name, text)
        for name in ("install.sh", "hooks/pre-push"):
            (work / name).chmod(0o755)
        for command in (("add", "-A"), ("commit", "-qm", "project"), ("push", "-q", "origin", "HEAD:main")):
            run("git", *command, cwd=work, env=self.env)

    def clone(self, repo):
        run("git", "clone", "-q", f"https://github.com/{repo}", self.project, env=self.env)

    def new_computer(self, repo="me/my-skill-index"):
        """The private copy cloned on a computer with an empty home folder. Returns the old project."""
        old = self.tmp / f"old-{len(list(self.tmp.iterdir()))}"
        self.project.rename(old)
        self.home = old.with_name(f"{old.name}-home")
        self.home.mkdir()
        self.env["HOME"] = str(self.home)
        self.clone(repo)
        return old

    def assert_nothing_public(self):
        """No test may ever send choices to the public project."""
        found = run("git", "log", "--all", "--full-history", "--oneline", "--", "personal",
                    cwd=self.remotes / PUBLIC, env=self.env).stdout
        self.assertEqual(found, "")

    def private_copy(self):
        write(self.gh / "signed-in", "")
        return self.index("backup", "--yes")

    def pushed(self, repo="me/my-skill-index"):
        return run("git", "rev-parse", "main", cwd=self.remotes / repo, env=self.env).stdout.strip()

    def trust(self, repo):
        with open(self.personal / "authors.md", "a") as file:
            file.write(f"- github.com/{repo.split('/')[0]}\n")

    def remote(self, repo, skills, extra=None):
        """Create a repo, or commit a new version of it. Returns the commit."""
        path = self.remotes / repo
        if not path.exists():
            path.mkdir(parents=True)
            run("git", "init", "-q", cwd=path, env=self.env)
            run("git", "config", "uploadpack.allowAnySHA1InWant", "true", cwd=path, env=self.env)
        for name, body in skills.items():
            skill(path / "skills" / name, name, body)
        for name, text in (extra or {}).items():
            write(path / name, text)
        run("git", "add", "-A", "-f", cwd=path, env=self.env)
        run("git", "commit", "-qm", "version", cwd=path, env=self.env)
        return run("git", "rev-parse", "HEAD", cwd=path, env=self.env).stdout.strip()

    def install(self, *args, check=True):
        return run(self.project / "install.sh", *(args or ["--yes"]), env=self.env, check=check)

    def index(self, *args, check=True, stdin=subprocess.DEVNULL):
        return run(sys.executable, self.project / "index.py", *args, env=self.env, check=check, stdin=stdin)

    def remove_scanner(self):
        """Hide the fake scanner, and a real one if this computer has it."""
        (self.bin / "skillspector").unlink()
        folders = [f for f in self.env["PATH"].split(":") if not Path(f, "skillspector").exists()]
        self.env["PATH"] = ":".join(folders)

    def break_git(self, pattern):
        """Make Git fail for commands that match a shell pattern. Returns the way to repair it."""
        fake = write(self.bin / "git", f'#!/bin/sh\ncase "$*" in {pattern}) echo "no luck" >&2; exit 1;; esac\n'
                                       f'exec {shutil.which("git")} "$@"\n')
        fake.chmod(0o755)
        return fake.unlink

    def add_unscanned(self, repo, skills):
        """Add a repo on a computer without the scanner, which then gets one."""
        self.remote(repo, skills)
        self.trust(repo)
        with_scanner = self.env["PATH"]
        self.remove_scanner()
        self.person("add", repo, types=repo)
        (self.bin / "skillspector").symlink_to(ROOT / "tests/fake_skillspector.py")
        self.env["PATH"] = with_scanner

    def person(self, *args, types):
        """Run index.py in a terminal and type an answer, like a person would."""
        ours, theirs = pty.openpty()
        os.write(ours, f"{types}\n".encode())
        try:
            return self.index(*args, check=False, stdin=theirs)
        finally:
            os.close(ours)
            os.close(theirs)

    def piped(self, *args, text):
        return subprocess.run([sys.executable, self.project / "index.py", *args], env=self.env, input=text,
                              text=True, capture_output=True)

    def is_on(self, name):
        return f"- [x] {name}: " in self.catalog()

    def catalog(self):
        return (self.personal / "catalog.md").read_text()

    def git(self, *args):
        return run("git", *args, cwd=self.project, env=self.env).stdout.strip()

    def snapshot(self):
        """Every file and link outside Git's own folders and the repos that were set aside."""
        found = {}
        for base in (self.home, self.project):
            for path in sorted(base.rglob("*")):
                if {".git", ".removed", "__pycache__"} & set(path.parts):
                    continue
                if path.is_symlink() or path.is_file():
                    found[str(path)] = os.readlink(path) if path.is_symlink() else path.read_bytes()
        return found
