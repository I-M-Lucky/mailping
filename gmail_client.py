import base64
import os
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]


def get_service():
    # On GitHub Actions the login comes from a secret instead of a local file.
    if os.getenv("GMAIL_TOKEN_JSON") and not os.path.exists("token.json"):
        with open("token.json", "w") as f:
            f.write(os.environ["GMAIL_TOKEN_JSON"])
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.json", "w") as f:
            f.write(creds.to_json())
    return build("gmail", "v1", credentials=creds, cache_discovery=False)


def list_new_ids(service):
    q = "is:unread in:inbox newer_than:1d -category:promotions -category:social -category:forums"
    res = service.users().messages().list(userId="me", q=q, maxResults=25).execute()
    return [m["id"] for m in res.get("messages", [])]


def _body_text(payload):
    if payload.get("mimeType") == "text/plain" and payload.get("body", {}).get("data"):
        return base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8", "ignore")
    for part in payload.get("parts", []) or []:
        text = _body_text(part)
        if text:
            return text
    return ""


def fetch_email(service, msg_id):
    msg = service.users().messages().get(userId="me", id=msg_id, format="full").execute()
    headers = {h["name"].lower(): h["value"] for h in msg["payload"].get("headers", [])}
    return {
        "id": msg_id,
        "link": f"https://mail.google.com/mail/u/0/#all/{msg_id}",
        "from": headers.get("from", ""),
        "subject": headers.get("subject", "(no subject)"),
        "headers": headers,
        "labels": msg.get("labelIds", []),
        "snippet": msg.get("snippet", ""),
        "body": _body_text(msg["payload"])[:1500],
    }
