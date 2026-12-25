#!/bin/sh
# Runs every test, including the check that doc links work.
cd "$(dirname "$0")" || exit 1
exec python3 -m unittest discover -s tests "$@"
