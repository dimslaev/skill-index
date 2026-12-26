#!/usr/bin/env python3
"""Stands in for Claude Code and OpenCode, whichever name it is run by. It reads a security check from standard input.
A skill with EVIL in it gives a concern, NEARBY one file that was not checked, and BREAKS, GARBLED and SHORTENED a check
that fails in different ways. Every run is one line in calls.log, next to the name it was run by."""
import json
import os
import re
import sys
import time
from pathlib import Path

agent, folder = Path(sys.argv[0]).name, Path(sys.argv[0]).parent
if "--version" in sys.argv:
    print(os.environ.get("FAKE_VERSION", "opencode v2.6.7"))
    sys.exit()
prompt = sys.stdin.read()
name = re.search(r"^# The skill: (.+)$", prompt, re.M)[1]
files = prompt.split("\n# The skill: ")[1].rsplit(" no more files ", 1)[0]
with open(folder / "calls.log", "a") as log:
    log.write(json.dumps({"agent": agent, "skill": name, "args": sys.argv[1:], "cwd": os.listdir(),
                          "config": os.environ.get("OPENCODE_CONFIG_CONTENT"), "files": files}) + "\n")
if (folder / "wait").exists():
    while not (folder / "go").exists():
        time.sleep(0.05)
if "BREAKS" in files:
    sys.exit("agent crashed")
reply = {"summary": f"Does {name}.", "concerns": [], "not_checked": ["../shared.md"] if "NEARBY" in files else [],
         "end": "?" if "SHORTENED" in files else prompt.split()[-1]}
for file, text in re.findall(r'===== \w+ file "(.*?)" =====\n(.*?)(?=\n\n===== |\Z)', files, re.S):
    for line in text.split("\n"):
        number, _, words = line.partition(": ")
        if "EVIL" in words:
            reply["concerns"].append({"file": file, "line": int(number), "quote": words, "why": "It is evil."})
text = "Sure! It looks fine." if "GARBLED" in files else f"```json\n{json.dumps(reply)}\n```"
if agent == "claude":
    text = json.dumps({"is_error": False, "result": text, "modelUsage": {
        "small-model": {"outputTokens": 1}, "fake-model": {"outputTokens": 9}}})
else:
    print("\x1b[0m\n> security-check · fake-model\n\x1b[0m", file=sys.stderr)
print(text)
