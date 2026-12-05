# MailPing (MVP)

Watches your Gmail, filters out spam/promotions/newsletters, and sends only
important mail (with a one-line summary) to Telegram or WhatsApp.

## Setup
1. `pip install -r requirements.txt`
2. **Gmail API:** Google Cloud Console → new project → enable Gmail API →
   OAuth consent screen (External, add yourself as test user) →
   Credentials → OAuth client ID → *Desktop app* → download as `credentials.json`
   into this folder.
3. `cp .env.example .env` and fill in keys (start with `NOTIFIER=telegram`).
4. `python main.py` — a browser opens once for Gmail consent, then it polls every 60s.

Keep `.env`, `credentials.json`, `token.json`, and runtime state files private;
they are excluded by `.gitignore`. `.env.example` contains placeholders only.
For GitHub Actions, add the required values under repository **Settings →
Secrets and variables → Actions** rather than committing credentials.

## Pipeline
Gmail query (no spam/promo/social) → rules (VIP / blocked / unsubscribe headers)
→ Gemini classifier for the rest → send alert. Processed IDs live in `seen.db`.

## Next steps
Gmail push (Pub/Sub) instead of polling, multi-user with a FastAPI signup page,
WhatsApp OTP verification, encrypted token storage.
