#!/bin/sh
# Runs every test, including the check that doc links work. The files run side by side, the longest first: each one has
# its own temporary folder. Extra words go to unittest, such as `./check.sh -k undo`.
cd "$(dirname "$0")/tests" || exit 1
ls -S test_*.py | xargs -P "$(getconf _NPROCESSORS_ONLN)" -I{} sh -c '
  file=$1; shift
  out=$(python3 -m unittest "$@" "$file" 2>&1); code=$?
  case $code in
    0 | 5) echo "ok    $file: $(echo "$out" | grep "^Ran ")" ;;  # 5 is how newer Pythons say that -k matched nothing here
    *) printf "FAIL  %s\n%s\n" "$file" "$out"; exit 1 ;;
  esac' sh {} "$@" || { echo "Some tests failed."; exit 1; }
echo "All tests passed."
