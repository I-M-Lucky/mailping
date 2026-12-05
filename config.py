import os
from dotenv import load_dotenv

load_dotenv()


def _list(name):
    return [x.strip().lower() for x in os.getenv(name, "").split(",") if x.strip()]


def _quiet(v):
    try:
        a, b = v.split("-")
        return [int(a), int(b)]
    except Exception:
        return []


TZ = os.getenv("TZ", "Asia/Kolkata")
POLL_SECONDS = int(os.getenv("POLL_SECONDS", "60"))
DIGEST_HOUR = int(os.getenv("DIGEST_HOUR", "21"))
QUIET = _quiet(os.getenv("QUIET_HOURS", ""))

VIP_SENDERS = _list("VIP_SENDERS")
BLOCKED_SENDERS = _list("BLOCKED_SENDERS")
BLOCKED_KEYWORDS = _list("BLOCKED_KEYWORDS")
