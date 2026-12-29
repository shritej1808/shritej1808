#!/usr/bin/env bash
# Commit generated files and push, retrying on races with other profile workflows.
set -euo pipefail
msg=${1:-"chore: refresh profile"}
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git add -A assets data README.md
git diff --cached --quiet && { echo "nothing changed"; exit 0; }
git commit -q -m "$msg"
for i in 1 2 3 4 5; do
  git pull -q --rebase -X theirs origin main && git push -q origin HEAD:main && exit 0
  sleep $((i * 3))
done
echo "push failed after retries" >&2; exit 1
