"""Pure domain normalization logic — no external dependencies."""
from __future__ import annotations

import re

_SCHEME_RE = re.compile(r"^[a-z]+://", re.IGNORECASE)
_WWW_RE = re.compile(r"^www\.", re.IGNORECASE)


def normalize_domain(raw: str | None) -> str | None:
    """Reduce a URL or domain string to its bare registered domain.

    "https://www.Acme.in/home?x=1" -> "acme.in"
    Returns None for empty / unparseable input.
    """
    if not raw:
        return None
    value = raw.strip().lower()
    if not value:
        return None
    # Drop scheme
    value = _SCHEME_RE.sub("", value)
    # Drop everything after the first slash, question mark, or hash
    value = re.split(r"[/?#]", value, maxsplit=1)[0]
    # Drop leading www.
    value = _WWW_RE.sub("", value)
    # Drop port
    value = value.split(":", 1)[0]
    value = value.strip(".")
    return value or None


def domain_root(domain: str | None) -> str | None:
    """Best-effort registrable root (naive: last two labels).

    Good enough for dedup/matching, not a public-suffix-accurate parser.
    "mail.acme.co.in" -> "co.in" is wrong, but "shop.acme.com" -> "acme.com".
    Callers needing PSL accuracy should swap in `tldextract`.
    """
    normalized = normalize_domain(domain)
    if not normalized:
        return None
    parts = normalized.split(".")
    if len(parts) <= 2:
        return normalized
    return ".".join(parts[-2:])
