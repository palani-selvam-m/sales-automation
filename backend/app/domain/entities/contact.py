"""Contact entity — a reachable person at a lead's company."""
from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID


@dataclass(slots=True)
class Contact:
    name: str
    title: str | None = None
    email: str | None = None
    phone: str | None = None
    linkedin_url: str | None = None
    seniority: str | None = None
    email_verified: bool = False
    id: UUID | None = None
    lead_id: UUID | None = None

    @property
    def is_reachable(self) -> bool:
        """A contact we can actually act on: a verified email or a direct phone."""
        return bool((self.email and self.email_verified) or self.phone)

    @property
    def is_decision_maker(self) -> bool:
        senior = {"director", "vp", "c_suite", "owner", "partner", "head", "founder"}
        s = (self.seniority or "").lower()
        return any(k in s for k in senior)
