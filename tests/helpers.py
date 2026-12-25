import os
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
