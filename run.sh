#!/usr/bin/env bash
# Daily run for macOS / Linux. Schedule it on weekdays (see README).
set -uo pipefail
cd "$(dirname "$0")"
export PATH="$HOME/.local/bin:$HOME/.claude/local:/opt/homebrew/bin:/usr/local/bin:$PATH"
mkdir -p logs
exec >>"logs/run-$(date +%Y-%m).log" 2>&1
echo "== $(date)"

# Optional long-lived Claude login for scheduled runs (CLAUDE_CODE_OAUTH_TOKEN in .env).
if [ -f .env ]; then
  tok=$(grep -E '^CLAUDE_CODE_OAUTH_TOKEN=' .env | cut -d= -f2-)
  [ -n "$tok" ] && export CLAUDE_CODE_OAUTH_TOKEN="$tok"
fi

PY=python3
git pull --ff-only -q || echo "git pull failed; continuing with the local copy"

status=$($PY tools/card.py status)
if [ "$status" = "SENT" ]; then echo "Already sent today."; exit 0; fi

if [ "$status" = "NEED_CARD" ]; then
  claude -p "Write today's Network Governance card. Follow CLAUDE.md exactly." \
    --allowedTools "Read,Write,Edit,WebSearch,WebFetch,Bash(python3 tools/card.py *),Bash(python tools/card.py *)" \
    --permission-prompts none || { echo "Claude run failed"; exit 1; }
fi

$PY tools/card.py send || exit 1
git add cards plan.json
git commit -qm "Card $(date +%F)" && git push -q || echo "Commit/push skipped or failed"
