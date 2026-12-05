"""Telegram commands: /vip /unvip /block /unblock /list /pause /resume /quiet /digest /status /help"""
import os
import requests
import notifier

HELP = (
    "Commands:\n/vip email  - always alert from this sender\n/unvip email\n"
    "/block email - never alert from this sender\n/unblock email\n/list - show lists\n"
    "/pause  /resume\n/quiet 23 7 - hold alerts between hours (or /quiet off)\n"
    "/digest - send skipped-mail digest now\n/status"
)


def handle(text, state, send_digest):
    parts = text.strip().split()
    if not parts:
        return None
    cmd, args = parts[0].lower().split("@")[0], [a.lower() for a in parts[1:]]
    key = {"/vip": "vip", "/unvip": "vip", "/block": "blocked", "/unblock": "blocked"}.get(cmd)

    if key and args:
        item = args[0]
        if cmd in ("/vip", "/block"):
            if item not in state[key]:
                state[key].append(item)
            return f"✅ Added {item} to {key} list"
        if item in state[key]:
            state[key].remove(item)
        return f"✅ Removed {item} from {key} list"
    if cmd == "/list":
        return f"VIP: {', '.join(state['vip']) or '-'}\nBlocked: {', '.join(state['blocked']) or '-'}"
    if cmd == "/pause":
        state["paused"] = True
        return "⏸ Paused. Send /resume to continue."
    if cmd == "/resume":
        state["paused"] = False
        return "▶️ Resumed."
    if cmd == "/quiet":
        if args and args[0] == "off":
            state["quiet"] = []
            return "Quiet hours off."
        if len(args) == 2 and all(a.isdigit() and 0 <= int(a) <= 23 for a in args):
            state["quiet"] = [int(args[0]), int(args[1])]
            return f"🌙 Quiet hours {args[0]}:00 to {args[1]}:00"
        return "Use: /quiet 23 7  or  /quiet off"
    if cmd == "/digest":
        send_digest(state)
        return None
    if cmd == "/status":
        return (f"{'⏸ paused' if state['paused'] else '▶️ running'}\n"
                f"VIP: {len(state['vip'])}, blocked: {len(state['blocked'])}\n"
                f"Skipped waiting for digest: {len(state['skipped'])}\nHeld (quiet hours): {len(state['held'])}")
    if cmd in ("/start", "/help"):
        return HELP
    if cmd.startswith("/"):
        return "Unknown command or missing email.\n" + HELP
    return None


def poll(state, send_digest):
    token, chat = os.getenv("TELEGRAM_BOT_TOKEN"), os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat:
        return
    r = requests.get(f"https://api.telegram.org/bot{token}/getUpdates",
                     params={"offset": state["offset"], "timeout": 0}, timeout=15)
    r.raise_for_status()
    for u in r.json().get("result", []):
        state["offset"] = u["update_id"] + 1
        msg = u.get("message") or {}
        if str(msg.get("chat", {}).get("id")) != str(chat):
            continue  # ignore anyone who is not you
        reply = handle(msg.get("text", ""), state, send_digest)
        if reply:
            notifier.tg(reply)
