import json
import os
import requests

SYSTEM = (
    "You triage a person's email. Decide if it needs their personal attention "
    "(real person writing to them, deadlines, meetings, payments, jobs, bills, "
    "account/security alerts, delivery problems). Marketing, newsletters, "
    "automated notifications and social updates are NOT important. "
    'Reply with ONLY JSON: {"important": true|false, "summary": "<=20 words, plain language"}'
)


def classify(email):
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    prompt = f"From: {email['from']}\nSubject: {email['subject']}\n\n{email['body'] or email['snippet']}"
    try:
        r = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]},
            json={
                "system_instruction": {"parts": [{"text": SYSTEM}]},
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"responseMimeType": "application/json", "maxOutputTokens": 200},
            },
            timeout=30,
        )
        r.raise_for_status()
        text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
        data = json.loads(text.strip().replace("```json", "").replace("```", ""))
        return bool(data.get("important")), str(data.get("summary", email["subject"]))
    except Exception as e:
        print("classifier error, defaulting to important:", e)
        return True, email["subject"]
