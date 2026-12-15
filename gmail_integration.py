import os

from dotenv import load_dotenv

load_dotenv()

import base64

from email.message import EmailMessage
from email.utils import parseaddr

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


# ====================================
# GMAIL CONFIGURATION
# ====================================

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send"
]

ALLOWED_TEST_RECIPIENTS = {
    address.strip().lower()
    for address in os.getenv(
        "ALLOWED_TEST_RECIPIENTS", ""
    ).split(",")
    if address.strip()
}

# ====================================
# GMAIL AUTHENTICATION
# ====================================

def get_gmail_service():

    creds = None

    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file(
            "token.json",
            SCOPES
        )

    if not creds or not creds.valid:

        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())

        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json",
                SCOPES
            )

            creds = flow.run_local_server(port=0)

        with open("token.json", "w") as token:
            token.write(creds.to_json())

    service = build(
        "gmail",
        "v1",
        credentials=creds
    )

    return service


# ====================================
# GMAIL LABEL RETRIEVAL
# ====================================

def get_label_id(service, label_name):

    response = service.users().labels().list(
        userId="me"
    ).execute()

    labels = response.get("labels", [])

    for label in labels:

        if label["name"] == label_name:
            return label["id"]

    return None


# ====================================
# GMAIL MESSAGE RETRIEVAL
# ====================================

def get_message_ids(service):

    label_id = get_label_id(
        service,
        "InboxIQ-Test"
    )

    if label_id is None:
        print("Test label not found.")
        return []

    response = service.users().messages().list(
        userId="me",
        labelIds=[label_id],
        maxResults=10
    ).execute()

    messages = response.get("messages", [])

    return messages


# ====================================
# EMAIL BODY DECODING
# ====================================

def extract_body(payload):

    if payload.get("mimeType") == "text/plain":

        data = payload.get("body", {}).get("data")

        if data:
            return base64.urlsafe_b64decode(
                data
            ).decode("utf-8", errors="replace")

    for part in payload.get("parts", []):

        body = extract_body(part)

        if body:
            return body

    return ""


# ====================================
# EMAIL CONTENT RETRIEVAL
# ====================================

def get_email_details(service, message_id):

    message = service.users().messages().get(
        userId="me",
        id=message_id,
        format="full"
    ).execute()

    payload = message["payload"]

    headers = payload.get("headers", [])

    sender = ""
    subject = ""

    for header in headers:

        if header["name"].lower() == "from":
            sender = header["value"]

        elif header["name"].lower() == "subject":
            subject = header["value"]

    body = extract_body(payload)

    email = {
        "gmail_message_id": message_id,
        "sender": sender,
        "subject": subject,
        "body": body
    }

    return email

# ====================================
# EMAIL REPLY CONSTRUCTION
# ====================================

def build_email_reply(service, message_id, response_text):

    original = service.users().messages().get(
        userId="me",
        id=message_id,
        format="metadata"
    ).execute()

    headers = {}

    for header in original["payload"].get("headers", []):

        headers[header["name"].lower()] = header["value"]

    recipient = parseaddr(
        headers.get("from", "")
    )[1].lower()

    if recipient not in ALLOWED_TEST_RECIPIENTS:

        raise ValueError("Recipient is not an approved test account.")

    subject = headers.get("subject", "")

    if not subject.lower().startswith("re:"):

        subject = f"Re: {subject}"

    original_message_id = headers.get("message-id")

    if not original_message_id:

        raise ValueError("Original Message-ID is missing.")

    message = EmailMessage()

    message["To"] = recipient

    message["Subject"] = subject

    message["In-Reply-To"] = original_message_id

    references = headers.get("references", "")

    message["References"] = (
        f"{references} {original_message_id}".strip()
    )

    message.set_content(response_text)

    encoded_message = base64.urlsafe_b64encode(
        message.as_bytes()
    ).decode("utf-8")

    return {
        "raw": encoded_message,
        "threadId": original["threadId"]
    }

# ====================================
# EMAIL RESPONSE DELIVERY
# ====================================

def send_email_reply(service, reply):

    sent_message = service.users().messages().send(
        userId="me",
        body=reply
    ).execute(num_retries=0)

    return sent_message["id"]

