"""Rules. Returns (verdict, reason): verdict is 'send', 'skip' or 'ask' (let AI decide)."""
import config


def rule_check(email, state):
    sender = email["from"].lower()
    text = f'{email["subject"]} {email["snippet"]}'.lower()
    h = email["headers"]
    vip = config.VIP_SENDERS + state["vip"]
    blocked = config.BLOCKED_SENDERS + state["blocked"]

    if any(v in sender for v in vip):
        return "send", "VIP"
    if any(b in sender for b in blocked):
        return "skip", "blocked sender"
    if any(k in text for k in config.BLOCKED_KEYWORDS):
        return "skip", "blocked keyword"
    if "SPAM" in email["labels"] or "TRASH" in email["labels"]:
        return "skip", "spam"
    if "list-unsubscribe" in h or h.get("precedence", "").lower() in ("bulk", "list", "junk"):
        return "skip", "newsletter"
    if any(x in sender for x in ("noreply", "no-reply", "donotreply", "newsletter")):
        return "skip", "automated"
    return "ask", ""
