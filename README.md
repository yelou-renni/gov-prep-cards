# Network Governance Prep cards

One study card per weekday, written by Claude Code on your computer and sent to Telegram as an image
with its source link. Topics come from `plan.json`, a queue: each run uses the first topic that
hasn't been sent. When the queue runs out, Claude adds five new topics itself.

A run only happens when the computer is on. If a weekday is missed, nothing is lost: the next run
picks up the next topic.

## One-time setup

1. **Install** Git, Python 3 and Claude Code, then sign in once by running `claude` in a terminal
   with the new Claude account.
2. **Get the repo:** `git clone https://github.com/<new-account>/gov-prep-cards` and open that folder.
3. **Image renderer** (optional; without it cards are sent as text):
   `pip install playwright` then `python -m playwright install chromium`
   (on macOS use `pip3` / `python3`).
4. **Settings:** copy `.env.example` to `.env` and fill in the Telegram bot token, your chat ID and
   the names to block.
5. **Test Telegram:** `python tools/card.py test-telegram` (macOS: `python3`).
6. **First real run:** `./run.sh` (macOS) or `powershell -ExecutionPolicy Bypass -File run.ps1`
   (Windows). Check `logs/` if nothing arrives.

## Scheduling (weekdays only)

**Windows, Task Scheduler:** Create Task → Triggers: Weekly, Mon–Fri, your time →
Actions: Program `powershell.exe`, Arguments
`-ExecutionPolicy Bypass -File "C:\path\to\gov-prep-cards\run.ps1"` →
Settings: tick "Run task as soon as possible after a scheduled start is missed".

**macOS:** `crontab -e`, then add (07:30 Mon–Fri as an example):
`30 7 * * 1-5 /bin/bash /Users/<you>/gov-prep-cards/run.sh`
If the run can't sign in to Claude from cron, run `claude setup-token` and put the token in `.env`
as `CLAUDE_CODE_OAUTH_TOKEN`.

Running it twice on the same day is safe: the second run sees the card was sent and stops.

## Files

- `CLAUDE.md`: what Claude does in each run (research rules, card format, privacy, adding topics).
- `plan.json`: the topic queue. Edit it to add, reorder or remove upcoming topics.
- `tools/card.py`: the fixed steps (next topic, checks, image, Telegram).
- `cards/`: every card sent so far (JSON, text and image).
