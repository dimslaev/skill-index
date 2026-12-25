#!/bin/sh
# Lists and applies fixtures/reply.json in a scratch repo; prints "ok" or a diff.
# Needs typescript resolvable: run from a project that has it, or set NODE_PATH to a node_modules that does.
set -e
F=$(cd "$(dirname "$0")" && pwd)
T=$(mktemp -d "${TMPDIR:-/tmp}/uncomment.XXXXXX")
cp "$F/fixture.py" "$F/fixture.tsx" "$T"
cd "$T" && git init -q
python3 "$F/../comments.py" list fixture.py fixture.tsx >list.txt 2>/dev/null
diff list.txt "$F/expected-list.txt"
python3 "$F/../comments.py" apply "$F/reply.json" >/dev/null
diff fixture.py "$F/expected.py"
diff fixture.tsx "$F/expected.tsx"
rm -rf "$T"
echo ok
