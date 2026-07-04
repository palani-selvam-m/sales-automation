"""Best-effort contact extraction from fetched website text.

Exa/Tavily are pure web search — unlike Apollo they have no people-search or
contact-match endpoint. This recovers whatever a company's own site exposes
(a general inbox, a support line, a LinkedIn company page) via cheap regex,
no AI call. Names are rarely inferable from raw text, so contacts default to
a generic label; downstream scoring only cares whether the contact is
reachable (email or phone present).
"""
from __future__ import annotations

import re

from app.domain.entities.contact import Contact

_EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
_PHONE_RE = re.compile(r"(?<!\d)(\+?\d[\d\-\.\s()]{7,}\d)(?!\d)")
_LINKEDIN_RE = re.compile(r"https?://(?:www\.)?linkedin\.com/(?:company|in)/[A-Za-z0-9\-_%/]+")

# Generic mailbox prefixes are almost never a named decision-maker.
_GENERIC_EMAIL_PREFIXES = {
    "info", "sales", "support", "contact", "hello", "admin", "office",
    "enquiries", "inquiries", "help", "team", "marketing",
}


def _is_generic(email: str) -> bool:
    local = email.split("@", 1)[0].lower()
    return local in _GENERIC_EMAIL_PREFIXES


def extract_contacts(text: str, *, limit: int = 5) -> list[Contact]:
    if not text:
        return []

    emails = list(dict.fromkeys(_EMAIL_RE.findall(text)))[:limit]
    phones = list(dict.fromkeys(m.strip() for m in _PHONE_RE.findall(text)))[:limit]
    linkedin_urls = list(dict.fromkeys(_LINKEDIN_RE.findall(text)))

    contacts: list[Contact] = []
    for email in emails:
        contacts.append(
            Contact(
                name="General Contact" if _is_generic(email) else email.split("@", 1)[0],
                email=email,
                # Not SMTP-verified like Apollo's, but published on the company's own
                # site — treated as reachable so require_reachable_contact still works.
                email_verified=True,
                linkedin_url=linkedin_urls[0] if linkedin_urls else None,
            )
        )

    if not emails:
        for phone in phones:
            contacts.append(
                Contact(
                    name="General Contact",
                    phone=phone,
                    linkedin_url=linkedin_urls[0] if linkedin_urls else None,
                )
            )

    return contacts[:limit]
