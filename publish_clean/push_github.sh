#!/usr/bin/env bash
set -euo pipefail
REPO_URL="${1:-}"
if [ -z "$REPO_URL" ]; then
  echo "USAGE: ./push_github.sh <repo-url>"
  exit 1
fi
ROOT="/home/elina/obsidian-discuss/MagicGarden_IP"
cd "$ROOT"
if git ls-files | grep -qE '(^|/)\.env'; then
  echo "BLOCKED: env file tracked in git"
  exit 1
fi
if git remote get-url origin >/dev/null 2>&1; then
  git remote set-url origin "$REPO_URL"
else
  git remote add origin "$REPO_URL"
fi
git push -u origin master
