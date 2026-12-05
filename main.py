import sys
import time
from datetime import datetime
from zoneinfo import ZoneInfo

import commands
import config
import gmail_client
import notifier
import state as st
from classifier import classify
from filters import rule_check


def now():
    return datetime.now(ZoneInfo(config.TZ))


def in_quiet(state, t):
    q = state["quiet"] if state["quiet"] is not None else config.QUIET
    if not q:
        return False
    s, e = q
    return (t.hour >= s or t.hour < e) if s > e else (s <= t.hour < e)


def send_digest(state):
    items = state["skipped"]
    if not items:
        notifier.tg("📭 Nothing was skipped.")
        return
    lines = [f"• {i['from'][:40]} - {i['subject'][:60]} ({i['why']})" for i in items[-30:]]
    notifier.tg(f"🗂 Skipped mail ({len(items)}):\n" + "\n".join(lines))
    state["skipped"] = []


def send_held(state):
    items = state["held"]
    lines = [f"• {i['from'][:35]}: {i['subject'][:50]} - {i['summary']}\n  {i['link']}" for i in items]
    notifier.send_text(f"🌙 {len(items)} important while you were away:\n" + "\n".join(lines))
    state["held"] = []


def process(service, state):
    ids = gmail_client.list_new_ids(service)

    if not state["init"]:  # first run: do not flood you with old unread mail
        state["seen"] += ids
        state["init"] = True
        notifier.send_text("✅ MailPing is on. Send /help to see commands.")
        return

    t = now()
    for mid in ids:
        if mid in state["seen"]:
            continue
        email = gmail_client.fetch_email(service, mid)
        verdict, why = rule_check(email, state)
        important, summary = False, ""
        if verdict == "send":
            important, summary = True, email["snippet"][:120]
        elif verdict == "ask":
            important, summary = classify(email)
            why = "AI"

        if important:
            if in_quiet(state, t):
                state["held"].append({"from": email["from"], "subject": email["subject"],
                                      "summary": summary, "link": email["link"]})
            else:
                notifier.send_alert(email["from"], f"{email['subject']}\n{summary}\n{email['link']}")
            print("important:", email["subject"][:60])
        else:
            state["skipped"].append({"from": email["from"], "subject": email["subject"], "why": why})
            print(f"skip ({why}):", email["subject"][:60])
        state["seen"].append(mid)

    if state["held"] and not in_quiet(state, t):
        send_held(state)

    today = t.strftime("%Y-%m-%d")
    if t.hour >= config.DIGEST_HOUR and state["last_digest"] != today:
        if state["skipped"]:
            send_digest(state)
        state["last_digest"] = today


def cycle(service, state):
    commands.poll(state, send_digest)
    if not state["paused"]:
        process(service, state)
    st.save(state)


if __name__ == "__main__":
    service = gmail_client.get_service()
    state = st.load()
    if "--once" in sys.argv:  # used by GitHub Actions
        cycle(service, state)
    else:
        print("Watching inbox... Ctrl+C to stop")
        while True:
            try:
                cycle(service, state)
            except Exception as e:
                print("loop error:", e)
            time.sleep(config.POLL_SECONDS)
