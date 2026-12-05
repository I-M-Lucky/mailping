import os
import requests


def tg(text):
    token, chat = os.environ["TELEGRAM_BOT_TOKEN"], os.environ["TELEGRAM_CHAT_ID"]
    r = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={"chat_id": chat, "text": text[:4000], "disable_web_page_preview": True},
        timeout=15,
    )
    r.raise_for_status()


def _wa(body):
    url = f"https://graph.facebook.com/v21.0/{os.environ['WHATSAPP_PHONE_NUMBER_ID']}/messages"
    r = requests.post(url, headers={"Authorization": f"Bearer {os.environ['WHATSAPP_TOKEN']}"},
                      json={"messaging_product": "whatsapp", "to": os.environ["WHATSAPP_TO"], **body}, timeout=15)
    r.raise_for_status()


def send_text(text):
    if os.getenv("NOTIFIER", "telegram").lower() == "whatsapp":
        _wa({"type": "text", "text": {"body": text}})
    else:
        tg(text)


def send_alert(sender, text):
    """One email alert. Uses an approved template on WhatsApp if configured."""
    template = os.getenv("WHATSAPP_TEMPLATE")
    if os.getenv("NOTIFIER", "telegram").lower() == "whatsapp" and template:
        flat = text.replace("\n", " - ")[:300]
        _wa({"type": "template", "template": {
            "name": template,
            "language": {"code": os.getenv("WHATSAPP_TEMPLATE_LANG", "en")},
            "components": [{"type": "body", "parameters": [
                {"type": "text", "text": sender[:60]}, {"type": "text", "text": flat}]}],
        }})
    else:
        send_text(f"📧 {sender}\n{text}")
