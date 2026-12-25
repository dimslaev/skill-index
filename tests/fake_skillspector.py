#!/usr/bin/env python3
"""Stands in for SkillSpector: a file containing EVIL is CRITICAL, IFFY is LOW with a finding,
and SNEAKY is LOW overall with a HIGH finding, as the real one often reports."""
import json
import sys
from pathlib import Path

folder, report = Path(sys.argv[2]), Path(sys.argv[sys.argv.index("--output") + 1])
text = "".join(f.read_text(errors="replace") for f in sorted(folder.rglob("*")) if f.is_file())
if "BREAKS-SCANNER" in text:
    sys.exit("scanner crashed")
level = "CRITICAL" if "EVIL" in text else "LOW"
issues = [{"id": "T1", "severity": "HIGH" if "SNEAKY" in text else level, "explanation": "test finding", "location": {"file": "SKILL.md"}}] \
    if "EVIL" in text or "IFFY" in text or "SNEAKY" in text else []
report.write_text(json.dumps(
    {"risk_assessment": {"severity": level}, "issues": issues, "execution_successful": True}))
sys.exit(1 if level == "CRITICAL" else 0)
