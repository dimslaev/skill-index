#!/bin/sh
# Sets up skill-index for every agent. Safe to run again. --yes answers yes to every question.
# --restore gets your choices back from your backup first.
for tool in git python3; do
  command -v "$tool" >/dev/null || { echo "Please install $tool first." >&2; exit 1; }
done
python3 -c 'import sys; sys.exit(sys.version_info < (3, 9))' || { echo "Python 3.9 or newer is needed." >&2; exit 1; }
exec python3 "$(cd "$(dirname "$0")" && pwd)/index.py" install "$@"
