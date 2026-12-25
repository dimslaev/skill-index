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
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        (self.bin / "skillspector").symlink_to(ROOT / "tests/fake_skillspector.py")
        old = os.environ["PATH"]
        os.environ["PATH"] = f"{self.bin}:{old}"
        self.addCleanup(os.environ.__setitem__, "PATH", old)


def run(*command, cwd=None, env=None, check=True, stdin=subprocess.DEVNULL):
    done = subprocess.run([str(c) for c in command], cwd=cwd, env=env, stdin=stdin, text=True, capture_output=True)
    if check and done.returncode:
        raise AssertionError(f"{command} failed:\n{done.stdout}{done.stderr}")
    return done


class ProjectCase(TempCase):
    """A copy of the project and a home folder, with local repos standing in for GitHub."""

    def setUp(self):
        super().setUp()
        self.home, self.remotes, self.project = self.tmp / "home", self.tmp / "remotes", self.tmp / "project"
        self.home.mkdir()
        self.project.mkdir()
        self.personal = self.project / "personal"
        for name in ("index.py", "install.sh"):
            shutil.copy(ROOT / name, self.project)
        shutil.copytree(ROOT / "skill", self.project / "skill")
        settings = {f"url.{self.remotes}/.insteadOf": "https://github.com/", "protocol.file.allow": "always",
                    "user.name": "Test", "user.email": "test@example.com", "init.defaultBranch": "main"}
        self.env = {"HOME": str(self.home), "PATH": os.environ["PATH"], "GIT_CONFIG_NOSYSTEM": "1",
                    "GIT_CONFIG_COUNT": str(len(settings))}
        for i, (key, value) in enumerate(settings.items()):
            self.env.update({f"GIT_CONFIG_KEY_{i}": key, f"GIT_CONFIG_VALUE_{i}": value})
        good = self.remote("good/tools", {"tidy": "Tidy up.", "plan": "Make a plan. Use the **ask** skill.", "ask": "Ask."})
        words = self.remote("fine/words", {"prose": "Fix prose."})
        write(self.project / "catalog.default.md", f"""# Skills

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
""")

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

    def install(self, *args):
        return run(self.project / "install.sh", *(args or ["--yes"]), env=self.env)

    def index(self, *args, check=True, stdin=subprocess.DEVNULL):
        return run(sys.executable, self.project / "index.py", *args, env=self.env, check=check, stdin=stdin)

    def remove_scanner(self):
        """Hide the fake scanner, and a real one if this computer has it."""
        (self.bin / "skillspector").unlink()
        folders = [f for f in self.env["PATH"].split(":") if not Path(f, "skillspector").exists()]
        self.env["PATH"] = ":".join(folders)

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
        return run("git", *args, cwd=self.personal, env=self.env).stdout.strip()

    def snapshot(self):
        """Every file and link outside Git's own folders."""
        found = {}
        for base in (self.home, self.project):
            for path in sorted(base.rglob("*")):
                if ".git" in path.parts or "__pycache__" in path.parts:
                    continue
                found[str(path)] = os.readlink(path) if path.is_symlink() else path.is_file() and path.read_bytes()
        return found
