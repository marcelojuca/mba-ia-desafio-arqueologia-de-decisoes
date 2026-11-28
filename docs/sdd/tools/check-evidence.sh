#!/usr/bin/env bash
# Usage: check-evidence.sh <repo-dir> <file>...
# Verifies every commit hash (7-40 hex with a digit and a letter) and every
# backticked path-like token in the given files, the way the course grader does.
set -u
repo=$1; shift
fail=0; flag=$(mktemp); rm -f "$flag"
for f in "$@"; do
  for h in $(grep -oE '\b[0-9a-f]{7,40}\b' "$f" | grep -E '[0-9]' | grep -E '[a-f]' | sort -u); do
    git -C "$repo" cat-file -e "$h^{commit}" 2>/dev/null || { echo "BAD HASH  $f: $h"; fail=1; }
  done
  # backticked tokens that look like repo paths (contain / or end with a file extension)
  grep -oE '`[^` ]+`' "$f" | tr -d '`' | sort -u | while read -r p; do
    case "$p" in
      http*|*://*|-*|*'*'*) continue;;
    esac
    if [[ "$p" == */* || "$p" =~ \.(php|md|yml|yaml|json|xml|sh|conf|puml|ini|sql|example)$ ]]; then
      [[ "$p" == /* ]] && { echo "BAD PATH  $f: $p (absolute/route-like)"; echo x >> "$flag"; continue; }
      clean=${p%/}
      out=$(git -C "$repo" log main --oneline -- "$clean" 2>/dev/null | head -1)
      [ -n "$out" ] || { echo "BAD PATH  $f: $p"; echo x >> "$flag"; }
    fi
  done
done
[ -f "$flag" ] && { rm -f "$flag"; fail=1; }
[ $fail = 0 ] && echo "evidence OK"
exit $fail
