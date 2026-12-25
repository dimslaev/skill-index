import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
CODE = re.compile(r"```.*?```|`[^`\n]*`", re.S)


def anchors(path):
    text = re.sub(r"```.*?```", "", path.read_text(), flags=re.S)
    heads = re.findall(r"^#+ (.+)$", text, re.M)
    return {re.sub(r"[^\w\- ]", "", h.lower()).strip().replace(" ", "-") for h in heads}


def broken_links(files):
    broken = []
    for file in files:
        for link in LINK.findall(CODE.sub("", file.read_text())):
            if re.match(r"[a-z]+:", link):
                continue
            name, _, anchor = link.partition("#")
            target = (file.parent / name) if name else file
            if not target.exists() or (anchor and target.suffix == ".md" and anchor not in anchors(target)):
                broken.append(f"{file}: {link}")
    return broken


class Docs(unittest.TestCase):
    def test_project_links_work(self):
        out = subprocess.run(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "*.md"],
            cwd=ROOT, capture_output=True, text=True, check=True).stdout
        files = [ROOT / f for f in out.split("\0") if f and (ROOT / f).exists()]
        self.assertTrue(files)
        self.assertEqual(broken_links(files), [])

    def test_a_broken_link_is_found(self):
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "a.md"
            doc.write_text("# Real title\n[ok](#real-title) [bad](#nope) [gone](b.md) `[code](c.md)` [web](https://x.y)")
            self.assertEqual([b.split(": ")[1] for b in broken_links([doc])], ["#nope", "b.md"])


if __name__ == "__main__":
    unittest.main()
