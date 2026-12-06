#!/bin/sh
set -eu

pattern='(sk-[A-Za-z0-9]{16,}|gsk_[A-Za-z0-9]{16,}|AIza[0-9A-Za-z_-]{20,}|LLM_'API_KEY'=.+)'
if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    echo "Run this check inside the project Git repository."
    exit 2
fi

if git grep -nIE "$pattern" -- . ':!*.md' ':!scripts/check_secrets.sh'; then
    echo "Possible credential found in tracked working-tree files."
    exit 1
fi

if git diff --cached --text | grep -nIE "$pattern"; then
    echo "Possible credential found in staged changes."
    exit 1
fi

echo "No credentials found in tracked or staged files."