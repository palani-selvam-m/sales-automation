"""Port: fetch and extract clean text from a company website."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass(slots=True)
class WebsiteContent:
    url: str
    text: str                                   # cleaned main-content text
    pages_fetched: list[str] = field(default_factory=list)
    ok: bool = True
    error: str | None = None


class IWebsiteFetchService(ABC):
    @abstractmethod
    async def fetch(self, url: str) -> WebsiteContent:
        """Fetch homepage + key subpages and return extracted text."""
