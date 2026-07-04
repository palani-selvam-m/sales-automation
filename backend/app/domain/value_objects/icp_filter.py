"""ICP filter — the Apollo search parameters for a campaign."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class ICPFilter:
    """Firmographic filters passed to Apollo's people search.

    Mirrors the fields Apollo's /mixed_people/search accepts. Kept as a
    pure value object so the application layer can build/validate it without
    any Apollo SDK knowledge.
    """

    industries: list[str] = field(default_factory=list)
    locations: list[str] = field(default_factory=list)         # e.g. ["India", "United States"]
    employee_ranges: list[str] = field(default_factory=list)   # e.g. ["51,200", "201,500"]
    seniorities: list[str] = field(default_factory=list)       # e.g. ["director", "vp", "c_suite"]
    titles: list[str] = field(default_factory=list)            # e.g. ["Head of Operations"]
    keywords: list[str] = field(default_factory=list)
    per_page: int = 25
    max_pages: int = 4
    # Free-text seed for web-search providers (Exa/Tavily); ignored by Apollo.
    # Populated from QualificationCriteria.icp_description at campaign creation.
    query_hint: str = ""

    def to_apollo_params(self) -> dict:
        """Serialize to Apollo API query parameters."""
        params: dict = {"per_page": self.per_page}
        if self.industries:
            params["organization_industry_tag_ids"] = self.industries
        if self.locations:
            params["person_locations"] = self.locations
        if self.employee_ranges:
            params["organization_num_employees_ranges"] = self.employee_ranges
        if self.seniorities:
            params["person_seniorities"] = self.seniorities
        if self.titles:
            params["person_titles"] = self.titles
        if self.keywords:
            params["q_keywords"] = " ".join(self.keywords)
        return params
