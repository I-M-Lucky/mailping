"""All memory lives in one JSON file (state.json)."""
import json
import os

PATH = os.getenv("STATE_PATH", "state.json")
DEFAULT = {
    "init": False, "seen": [], "vip": [], "blocked": [], "paused": False,
    "offset": 0, "skipped": [], "held": [], "last_digest": "", "quiet": None,
}


def load():
    s = json.loads(json.dumps(DEFAULT))
    if os.path.exists(PATH):
        try:
            with open(PATH) as f:
                s.update(json.load(f))
        except Exception as e:
            print("state load error:", e)
    return s


def save(s):
    s["seen"] = s["seen"][-1000:]
    s["skipped"] = s["skipped"][-200:]
    with open(PATH, "w") as f:
        json.dump(s, f)
