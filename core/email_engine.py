import os
import base64
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
]
TOKEN_PATH = os.path.join(os.path.dirname(__file__), "..", "token.json")
CREDENTIALS_PATH = os.path.join(os.path.dirname(__file__), "..", "credentials.json")


def get_gmail_service():
    creds = None

    if os.path.exists(TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CREDENTIALS_PATH):
                raise FileNotFoundError(
                    "credentials.json not found. "
                    "Please create a Google Cloud project, enable the Gmail API, "
                    "generate OAuth credentials, and upload credentials.json to the vi360-command-layer/ directory."
                )
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_PATH, SCOPES)
            creds = flow.run_local_server(port=0)

        with open(TOKEN_PATH, "w") as token_file:
            token_file.write(creds.to_json())

    service = build("gmail", "v1", credentials=creds)
    return service


def send_email_report(service, report, recipient):
    from email.mime.text import MIMEText

    message = MIMEText(report)
    message["to"] = recipient
    message["subject"] = "VI360 Daily Report – Altin Biosciences"

    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()

    service.users().messages().send(
        userId="me",
        body={"raw": raw}
    ).execute()

    print(f"Report sent to {recipient}")


def fetch_emails(max_results=20):
    service = get_gmail_service()

    results = service.users().messages().list(
        userId="me",
        maxResults=max_results,
        labelIds=["INBOX"]
    ).execute()

    messages = results.get("messages", [])

    if not messages:
        return []

    emails = []
    for msg in messages:
        msg_detail = service.users().messages().get(
            userId="me",
            id=msg["id"],
            format="metadata",
            metadataHeaders=["From", "Subject"]
        ).execute()

        headers = msg_detail.get("payload", {}).get("headers", [])
        header_map = {h["name"]: h["value"] for h in headers}

        email_entry = {
            "sender": header_map.get("From", "(no sender)"),
            "subject": header_map.get("Subject", "(no subject)"),
            "snippet": msg_detail.get("snippet", "")
        }
        emails.append(email_entry)

    return emails
