"""In-memory 'fake backend' for the prototype.

Nothing is written to disk or sent anywhere. Everything disappears when the
app closes. Swap these functions for real API calls later if needed.
"""
from __future__ import annotations

import datetime as dt
import re
import secrets

_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # no 0/O/1/I confusion

POSTS: list[dict] = []
PRAYERS: list[dict] = []
ASSISTANCE: list[dict] = []
FOLLOWUPS: list[dict] = []

# ---- Limits ----------------------------------------------------------------
MAX_POST = 500
MAX_PRAYER = 600
MAX_ASSIST = 600

# ---- Light-weight PII guard (anonymous-only kiosk) --------------------------
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
_PH_MOBILE = re.compile(r"(?:\+?63|0)?\s?9\d{2}[\s-]?\d{3}[\s-]?\d{4}")
_LONG_NUMBER = re.compile(r"\d[\d\s\-]{7,}\d")
_URL = re.compile(r"https?://|www\.", re.I)


def find_pii(text: str) -> str | None:
    """Return a human-readable reason if the text looks like it has contact info."""
    if _EMAIL.search(text):
        return "an email address"
    if _PH_MOBILE.search(text) or _LONG_NUMBER.search(text):
        return "a phone or ID number"
    if _URL.search(text):
        return "a web link"
    return None


_PHONE_JUNK = re.compile(r"[\s\-().]")


def valid_contact(value: str) -> bool:
    """True if value looks like a phone number (7-15 digits, optional leading +)."""
    digits = _PHONE_JUNK.sub("", value.strip())
    if digits.startswith("+"):
        digits = digits[1:]
    return digits.isdigit() and 7 <= len(digits) <= 15


def _new_code(prefix: str, existing: list[dict]) -> str:
    used = {item["code"] for item in existing}
    while True:
        code = f"{prefix}-" + "".join(secrets.choice(_ALPHABET) for _ in range(5))
        if code not in used:
            return code


# ---- Posts -----------------------------------------------------------------
def add_post(title: str, body: str) -> dict:
    post = {"title": title.strip(), "body": body.strip(), "time": dt.datetime.now()}
    POSTS.insert(0, post)  # newest first
    return post


def add_prayer(for_whom: str, category: str, text: str, public: bool,
               contact: str = "") -> str:
    """public=True also shows the request (anonymously) on the community feed.
    contact is optional, is for the prayer team only and is never shown publicly."""
    code = _new_code("PRY", PRAYERS)
    PRAYERS.append(
        {
            "code": code,
            "for": for_whom,
            "category": category,
            "text": text.strip(),
            "public": public,
            "contact": contact.strip(),
            "time": dt.datetime.now(),
            "status": "New",
        }
    )
    if public:
        add_post(f"Prayer request: {category}", text)
    return code


def add_assistance(kind: str, urgency: str, people: str, details: str, pickup: str) -> str:
    code = _new_code("AST", ASSISTANCE)
    ASSISTANCE.append(
        {
            "code": code,
            "kind": kind,
            "urgency": urgency,
            "people": people,
            "details": details.strip(),
            "pickup": pickup,
            "extra": None,  # filled in by the requester after the request is accepted
            "time": dt.datetime.now(),
            "status": "New",
        }
    )
    return code


def seed() -> None:
    """Pre-load the sample post from the mockup."""
    if POSTS:
        return
    add_post(
        "✨A NEW DAY, A NEW BLESSING✨",
        "Every morning is another opportunity to grow, to heal, to love, and to be "
        "grateful for the blessings we receive. No matter what challenges we face, "
        "may we continue to have faith, courage, and hope. God is always with us, "
        "guiding our steps and giving us strength. “The Lord bless you and keep "
        "you.” — Numbers 6:24 Have a blessed day, everyone!\n"
        "#Blessed #Faith #Hope #Gratitude #NewDay",
    )


# ---- Admin (DEMO ONLY - hardcoded credentials, not real security) ----------
ADMIN_USER = "admin"
ADMIN_PASS = "demo123"

PRAYER_STATUSES = ["New", "Prayed"]
ASSIST_STATUSES = ["New", "Accepted", "In progress", "Resolved"]
FOLLOWUP_STATUSES = ["New", "Done"]

# What the requester sees when they look up their code on the Contact Us page
PRAYER_HELP = {
    "New": "We received your request. Our prayer team will pray for you.",
    "Prayed": "Our prayer team has prayed for your request.",
}
ASSIST_HELP = {
    "New": "Your request is being reviewed. Please check back soon.",
    "Accepted": "Good news, your request was accepted! Please send the details below "
                "so we can arrange your help.",
    "In progress": "Your help is being prepared. Please follow the instructions from our team.",
    "Resolved": "This request is complete. Thank you for letting us serve you.",
}
_URGENCY_RANK = {"Urgent": 0, "Soon": 1, "Can wait": 2}


def check_admin(user: str, password: str) -> bool:
    return user.strip() == ADMIN_USER and password == ADMIN_PASS


def find_by_code(code: str):
    """Return (kind, record) for a reference code, or None. kind is 'prayer' or 'assistance'."""
    code = code.strip().upper()
    for kind, records in (("prayer", PRAYERS), ("assistance", ASSISTANCE)):
        for rec in records:
            if rec["code"] == code:
                return kind, rec
    return None


def save_assist_details(rec: dict, name: str, contact: str, when: str, notes: str) -> None:
    rec["extra"] = {"name": name.strip(), "contact": contact.strip(), "when": when.strip(),
                    "notes": notes.strip(), "time": dt.datetime.now()}


def add_followup(ref: str, kind: str, message: str, contact: str) -> str:
    code = _new_code("MSG", FOLLOWUPS)
    FOLLOWUPS.append({"code": code, "ref": ref, "kind": kind, "message": message.strip(),
                      "contact": contact.strip(), "time": dt.datetime.now(), "status": "New"})
    return code


def set_status(records: list[dict], code: str, status: str) -> None:
    for rec in records:
        if rec["code"] == code:
            rec["status"] = status
            return


def delete_post(post: dict) -> None:
    if post in POSTS:
        POSTS.remove(post)


def assistance_sorted() -> list[dict]:
    """Open + urgent first, resolved last, newest first within a group."""
    return sorted(
        ASSISTANCE,
        key=lambda r: (r["status"] == "Resolved", _URGENCY_RANK.get(r["urgency"], 9),
                       -r["time"].timestamp()),
    )


def seed_admin_demo() -> None:
    """A few sample requests so the admin dashboard isn't empty during the demo."""
    if PRAYERS or ASSISTANCE:
        return
    add_prayer("Family", "Healing & health",
               "Please pray for a family member who is recovering from surgery this week.",
               False, "0917 123 4567")
    add_prayer("Myself", "Guidance & decisions",
               "I am facing a big decision about my work and need peace and clarity.", False)
    add_assistance("Food / groceries", "Urgent", "3-5 people",
                   "Our household needs groceries for about a week after a loss of income.",
                   "Pick up at the kiosk desk")
    add_assistance("School needs", "Soon", "Just me",
                   "Help with school supplies and fees for the coming term.",
                   "Visit the church office")
    ASSISTANCE[0]["status"] = "Accepted"  # demo: shows the "send details" flow
    add_followup(ASSISTANCE[1]["code"], "assistance",
                 "Hello, may I ask when my request will be reviewed? Thank you.", "0918 555 0123")
