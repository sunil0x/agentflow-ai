"""Run the app on made-up emails, in its own database: py demo.py [reset]

The emails are invented, but the LLM really classifies them. A stand-in inbox replaces
Gmail and hands over one more email on each sync.
"""

import os
import sys
from datetime import datetime, timedelta, timezone

import psycopg
from dotenv import dotenv_values

DB = "agentflow_demo"
PORT = 8001
ME = "Alex Demo <alex@example.com>"

env = dotenv_values("../.env")
with psycopg.connect(
    dbname=env["DB_NAME"], user=env["DB_USER"], password=env["DB_PASSWORD"],
    host=env.get("DB_HOST") or None, port=env["DB_PORT"], autocommit=True,
) as conn:
    if "reset" in sys.argv:
        conn.execute(f"DROP DATABASE IF EXISTS {DB} WITH (FORCE)")
    if not conn.execute("SELECT 1 FROM pg_database WHERE datname = %s", (DB,)).fetchone():
        conn.execute(f"CREATE DATABASE {DB}")

# Set before the app is imported, so they win over .env. No API key means no sign-in,
# which is fine for made-up emails on this computer only.
os.environ.update(
    DB_NAME=DB, APP_API_KEY="", LLM_PROVIDER="ollama", SYNC_INTERVAL_MINUTES="",
    REVIEW_THRESHOLD="0.85", GOOGLE_CLIENT_ID="",
)

import uvicorn

from app.database.gmail import get_account, save_account
from app.database.migrate import migrate
from app.main import app
from app.services import gmail_sync

PDF = "application/pdf"
# (hours ago, sender, subject, body, attachments), newest first.
WAITING = [
    (0, "Priya Shah <priya@northwind.example>", "Can you join the client call at 4 PM today?",
     "Hi Alex,\n\nThe client moved the review forward to 4 PM today and asked for you to walk "
     "them through the API changes. Can you confirm in the next hour?\n\nThanks,\nPriya", []),
    (0, "Account Security <alert@secure-bank-login.example>", "Your account will be closed in 24 hours",
     "Dear customer,\n\nWe noticed unusual activity. Verify your password and card number at "
     "http://secure-bank-login.example/verify within 24 hours or your account will be closed "
     "permanently.", []),
    (0, "Maya <maya@mail.example>", "Trek photos are up!",
     "Hey! I finally uploaded the photos from the trek. The sunrise ones came out great. "
     "Are you free for momo on Saturday?\n\nMaya", []),
]
INBOX = [
    (1, "Daniel Reyes <daniel@northwind.example>", "Production API errors since 9 AM",
     "Alex,\n\nThe payments endpoint has been returning 500 errors since 9 AM and customers "
     "can't check out. Can you look at this right away? Logs are attached.\n\nDaniel",
     [("api-errors.log", "text/plain", 48_200)]),
    (3, "Hannah Cole <hannah@brightpath.example>", "Interview invitation: Junior AI Engineer",
     "Hi Alex,\n\nThank you for applying. We would like to invite you to a 45-minute technical "
     "interview on Tuesday at 11 AM. Please reply to confirm, or suggest another time.\n\n"
     "Best regards,\nHannah Cole\nBrightpath", [("job-description.pdf", PDF, 184_000)]),
    (5, "Trailhead Outdoor <news@trailhead.example>", "Winter sale: 40% off jackets",
     "Our winter sale is on. Take 40% off all down jackets and hiking boots until Sunday. "
     "Free delivery on orders over $50.\n\nUnsubscribe at any time.", []),
    (8, "Mom <mom@mail.example>", "Dinner on Sunday?",
     "Hi dear, are you coming home on Sunday? Your cousin will be here too. I'm making your "
     "favourite. Let me know so I can plan.\n\nLove, Mom", []),
    (11, "Prize Department <winner@lucky-draw.example>", "Congratulations! You won $1,000,000",
     "You have been selected as the winner of our international lottery. To receive your "
     "$1,000,000, send your bank details and a $200 processing fee today.", []),
    (20, "Prof. Lena Ortiz <l.ortiz@university.example>", "Project report due Friday",
     "Dear students,\n\nA reminder that the final project report is due on Friday at 5 PM. "
     "Upload it to the course portal as a PDF. Late reports lose 10% per day.", []),
    (24, "CodeCamp <hello@codecamp.example>", "New course: Build APIs with FastAPI",
     "Our newest course is live. Learn to build and deploy APIs with FastAPI in 6 weeks. "
     "Enrol this week and get 25% off.", []),
    (28, "Sam <sam@mail.example>", "Football tomorrow evening",
     "We're two players short for tomorrow at 6. Are you in? We can grab food after.\n\nSam", []),
    (33, "Finance Team <finance@northwind.example>", "Invoice 2043 needs your approval",
     "Hi Alex,\n\nPlease review and approve invoice 2043 from CloudHost for $1,240. It is due "
     "next Wednesday.\n\nFinance Team", [("invoice-2043.pdf", PDF, 96_500)]),
    (47, "Streamly <offers@streamly.example>", "3 months for the price of 1",
     "Come back to Streamly. Get 3 months for the price of 1 on any plan. The offer ends "
     "on Monday.", []),
    (52, "IT Helpdesk <helpdesk@mail-upgrade.example>", "Mailbox full: act now",
     "Your mailbox storage is full and incoming mail is blocked. Reply with your username and "
     "password so that we can upgrade your mailbox.", []),
    (57, "Priya Shah <priya@northwind.example>", "Notes from Monday's planning",
     "Hi all,\n\nNotes from Monday: search ships on the 15th, Alex owns the API, and I'll "
     "prepare the release notes. No action needed if this looks right.\n\nPriya", []),
    (75, "Tech Weekly <digest@techweekly.example>", "This week: small models get faster",
     "In this issue: running small language models on a laptop, a guide to PostgreSQL "
     "indexes, and five open-source projects to watch.", []),
    (80, "Ravi <ravi@mail.example>", "Happy birthday!",
     "Happy birthday, Alex! Hope you have a great day. Let's celebrate this weekend, "
     "my treat.\n\nRavi", []),
    (98, "Quick Earnings <join@easy-money.example>", "Earn $5,000 a week from home",
     "No skills needed. Our secret system earns $5,000 a week, guaranteed. Send $99 to "
     "unlock it. Only 3 places left!", []),
    (104, "Community Meetup <events@pydevs.example>", "You're invited: Python meetup",
     "Join us on Thursday at 6 PM for two talks on testing and async Python. Entry is free, "
     "but places are limited.", []),
]
start = datetime.now(timezone.utc)


def as_message(index, email):
    hours, sender, subject, body, files = email
    received = start - timedelta(hours=hours) if hours else datetime.now(timezone.utc)
    return {
        "id": f"demo-{index}",
        "sender": sender,
        "recipient": ME,
        "subject": subject,
        "date": "",
        "body": body,
        "attachments": [{"name": n, "type": t, "size": s} for n, t, s in files],
        "received_at": received.astimezone(),
    }


def demo_messages(limit, skip, since=None):
    """Stand in for Gmail: the inbox first, then one waiting email per sync."""
    everything = [as_message(i, email) for i, email in enumerate(WAITING + INBOX)]
    known = skip([message["id"] for message in everything])
    waiting, inbox = everything[: len(WAITING)], everything[len(WAITING):]
    new = [message for message in inbox if message["id"] not in known]
    return new or [message for message in waiting if message["id"] not in known][-1:]


gmail_sync.list_messages = demo_messages

if __name__ == "__main__":
    migrate()
    if get_account() is None:
        save_account("alex@example.com", b"demo")
        print(f"Classifying {len(INBOX)} made-up emails with Ollama. This takes a few minutes.")
        result = gmail_sync.sync_inbox(limit=50)
        print(f"Classified {len(result['classified'])}, failed {result['failed']}.")
    print(f"\nDemo: http://localhost:{PORT}/app   (Ctrl+C to stop)\n")
    uvicorn.run(app, port=PORT)
