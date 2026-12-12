"""Helper for the Network Governance Prep cards.

Claude Code writes the card text; this script does the fixed steps.

  python tools/card.py status         -> prints SENT, READY or NEED_CARD for today
  python tools/card.py next           -> the next topic in plan.json (JSON)
  python tools/card.py check FILE     -> validates a card file
  python tools/card.py send           -> renders today's card, sends it to Telegram, marks it sent
  python tools/card.py test-telegram  -> sends a short test message

Settings come from the .env file next to this repo's README (never committed):
  TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, optional BLOCKED_NAMES (comma-separated).
"""
import datetime
import html
import json
import os
import pathlib
import re
import sys
import urllib.parse
import urllib.request
import uuid

ROOT = pathlib.Path(__file__).resolve().parent.parent
CARDS = ROOT / "cards"
PLAN = ROOT / "plan.json"
TZ_OFFSET = datetime.timezone(datetime.timedelta(hours=7))  # Asia/Jakarta

FIELDS = ["title", "concept", "terms", "why", "question", "source_label", "source_url", "verified", "track"]
LIMITS = {"title": 8, "concept": 100, "why": 60, "question": 35}  # max words


def load_env():
    env = {}
    f = ROOT / ".env"
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    env.update({k: v for k, v in os.environ.items() if k.startswith(("TELEGRAM_", "BLOCKED_"))})
    return env


ENV = load_env()


def today():
    return os.environ.get("CARD_DATE") or datetime.datetime.now(TZ_OFFSET).strftime("%Y-%m-%d")


def read_plan():
    return json.loads(PLAN.read_text(encoding="utf-8"))


def write_plan(plan):
    PLAN.write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def day_number(plan):
    days = [json.loads(f.read_text(encoding="utf-8")).get("day", 0) for f in CARDS.glob("*.json")]
    sent = sum(1 for s in plan["slots"] if "sent" in s)
    return max(days + [sent]) + 1


def next_slot(plan):
    for i, s in enumerate(plan["slots"]):
        if "sent" not in s:
            return i, s
    return None, None


def blocked_names():
    return [n.strip() for n in ENV.get("BLOCKED_NAMES", "").split(",") if n.strip()]


def text_values(card):
    vals = [str(card.get(k, "")) for k in ("title", "concept", "why", "question", "source_label")]
    return vals + [str(t) for t in card.get("terms", [])]


def problems(card):
    out = []
    for k in FIELDS:
        if k not in card:
            out.append(f"missing field: {k}")
    for k, n in LIMITS.items():
        words = len(str(card.get(k, "")).split())
        if words > n:
            out.append(f"{k} has {words} words (max {n})")
    terms = card.get("terms", [])
    if not isinstance(terms, list) or not 3 <= len(terms) <= 5:
        out.append("terms must be a list of 3-5 items")
    if not str(card.get("source_url", "")).startswith("http"):
        out.append("source_url must be a full http(s) link")
    if not isinstance(card.get("verified"), bool):
        out.append("verified must be true or false")
    joined = " ".join(text_values(card))
    for name in blocked_names():
        if re.search(rf"\b{re.escape(name)}\b", joined, re.I):
            out.append(f"contains a blocked name: {name}")
    if re.search(r"<[a-zA-Z/][^>]*>|\[\d+\]|\*\*", joined):
        out.append("remove tags, citation markers or markdown from the text")
    return out


def render_png(card, path):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("Playwright not installed; sending as text.")
        return False
    e = html.escape
    terms = "".join(f"<span class='chip'>{e(t)}</span>" for t in card["terms"])
    page = f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap" rel="stylesheet">
<style>
*{{box-sizing:border-box;margin:0}}
body{{width:1080px;background:#eef1f4;font-family:Inter,Arial,sans-serif;color:#1c2430}}
.card{{background:#f7f8fa;border-left:22px solid #1f5f8b;padding:70px 80px 60px;position:relative;overflow:hidden}}
.blob{{position:absolute;right:-120px;top:-120px;width:380px;height:380px;border-radius:50%;background:#dce8f1}}
.top{{display:flex;justify-content:space-between;align-items:center;position:relative}}
.track{{background:#1f5f8b;color:#fff;font-weight:600;font-size:28px;padding:10px 26px;border-radius:40px}}
.day{{font-weight:600;letter-spacing:3px;color:#5b6675;font-size:26px}}
h1{{font-size:68px;line-height:1.08;font-weight:800;margin:56px 0 34px;position:relative}}
.concept{{font-size:33px;line-height:1.5;color:#2b3442}}
.label{{font-size:24px;letter-spacing:3px;font-weight:700;color:#1f5f8b;margin:44px 0 16px}}
.chips{{display:flex;flex-wrap:wrap;gap:14px}}
.chip{{background:#e3ebf2;color:#1c3d57;font-size:27px;font-weight:600;padding:10px 22px;border-radius:12px}}
.why{{font-size:30px;line-height:1.5;color:#2b3442}}
.q{{border-left:8px solid #1f5f8b;padding:6px 0 6px 30px;font-size:33px;font-weight:600;line-height:1.4;margin-top:48px}}
.foot{{display:flex;justify-content:space-between;gap:30px;margin-top:56px;font-size:22px;color:#7a8594}}
</style></head><body><div class="card"><div class="blob"></div>
<div class="top"><span class="track">{e(card['track'])}</span><span class="day">DAY {card['day']} · {e(card['dow'].upper())}</span></div>
<h1>{e(card['title'])}</h1>
<p class="concept">{e(card['concept'])}</p>
<div class="label">KEY TERMS</div><div class="chips">{terms}</div>
<div class="label">WHY IT MATTERS</div><p class="why">{e(card['why'])}</p>
<div class="q">{e(card['question'])}</div>
<div class="foot"><span>{e(card['source_label'])}{' · checked' if card['verified'] else ' · verify before quoting'}</span><span style='white-space:nowrap'>{e(card['date_label'])}</span></div>
</div></body></html>"""
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": 1080, "height": 1350})
            pg.set_content(page, wait_until="networkidle")
            pg.locator(".card").screenshot(path=str(path))
            b.close()
        return True
    except Exception as ex:
        print("Image rendering failed, sending as text:", ex)
        return False


def as_text(c):
    return (
        f"Network Governance Prep — Day {c['day']} · {c['date_label']}\nTrack: {c['track']}\n\n"
        f"{c['title']}\n\nTHE IDEA\n{c['concept']}\n\nKEY TERMS\n{' · '.join(c['terms'])}\n\n"
        f"WHY IT MATTERS\n{c['why']}\n\nTHINK ABOUT\n{c['question']}\n\n"
        f"Source: {c['source_label']} — {c['source_url']}\n"
        + ("Checked against source" if c["verified"] else "Summary — verify before quoting") + "\n"
    )


def tg(method, fields, photo=None):
    token = ENV.get("TELEGRAM_BOT_TOKEN")
    if not token or not ENV.get("TELEGRAM_CHAT_ID"):
        sys.exit("TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID must be set in .env")
    url = f"https://api.telegram.org/bot{token}/{method}"
    if photo:
        boundary = uuid.uuid4().hex
        body = b""
        for k, v in fields.items():
            body += f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode()
        body += (f"--{boundary}\r\nContent-Disposition: form-data; name=\"photo\"; filename=\"{photo.name}\"\r\n"
                 "Content-Type: image/png\r\n\r\n").encode() + photo.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
        req = urllib.request.Request(url, data=body, headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    else:
        req = urllib.request.Request(url, data=urllib.parse.urlencode(fields).encode())
    with urllib.request.urlopen(req, timeout=60) as r:
        if json.load(r).get("ok") is not True:
            sys.exit("Telegram refused the message")


def cmd_status():
    t = today()
    plan = read_plan()
    if any(s.get("sent") == t for s in plan["slots"]):
        print("SENT")
    elif (CARDS / f"{t}.json").exists():
        print("READY")
    else:
        print("NEED_CARD")


def cmd_next():
    plan = read_plan()
    i, s = next_slot(plan)
    recent = [json.loads(p.read_text(encoding="utf-8")).get("title", "")
              for p in sorted(CARDS.glob("*.json"))[-8:]]
    if s is None:
        print(json.dumps({"empty": True, "recent_titles": recent,
                          "all_topics": [x["topic"] for x in plan["slots"]]}, indent=2, ensure_ascii=False))
    else:
        print(json.dumps({"slot": i, "day": day_number(plan), "track": s["track"], "topic": s["topic"],
                          "note": s.get("reason", ""), "today": today(), "card_file": f"cards/{today()}.json",
                          "recent_titles": recent}, indent=2, ensure_ascii=False))


def cmd_check(path):
    card = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    errs = problems(card)
    if errs:
        print("NOT OK:\n- " + "\n- ".join(errs))
        sys.exit(1)
    print("OK")


def cmd_send():
    t = today()
    f = CARDS / f"{t}.json"
    if not f.exists():
        sys.exit(f"No card file {f.name}; nothing to send.")
    plan = read_plan()
    if any(s.get("sent") == t for s in plan["slots"]):
        print("Already sent today.")
        return
    c = json.loads(f.read_text(encoding="utf-8"))
    errs = problems(c)
    if errs:
        sys.exit("Card failed checks:\n- " + "\n- ".join(errs))
    i, s = next_slot(plan)
    if s is None:
        sys.exit("plan.json has no unsent slot for this card.")
    d = datetime.date.fromisoformat(t)
    c.update(day=day_number(plan), track=s["track"], date=t, dow=d.strftime("%a"),
             date_label=f"{d.strftime('%a')} {d.day} {d.strftime('%b')} {d.year}")
    f.write_text(json.dumps(c, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (CARDS / f"{t}.txt").write_text(as_text(c), encoding="utf-8")
    png = CARDS / f"{t}.png"
    chat = ENV.get("TELEGRAM_CHAT_ID")
    if png.exists() or render_png(c, png):
        tg("sendPhoto", {"chat_id": chat, "caption": f"{c['title']}\nSource: {c['source_url']}"[:1000]}, png)
    else:
        tg("sendMessage", {"chat_id": chat, "text": as_text(c), "disable_web_page_preview": "true"})
    s["sent"] = t
    write_plan(plan)
    print(f"Sent Day {c['day']}: {c['title']}")


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    cmd = args[0]
    if cmd == "status":
        cmd_status()
    elif cmd == "next":
        cmd_next()
    elif cmd == "check" and len(args) == 2:
        cmd_check(args[1])
    elif cmd == "send":
        cmd_send()
    elif cmd == "test-telegram":
        tg("sendMessage", {"chat_id": ENV.get("TELEGRAM_CHAT_ID"), "text": "Network Governance Prep: test message. Setup works."})
        print("Test message sent.")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
