"""Entity extraction models representing structured named entities and topics."""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional


@dataclass
class Entity:
    """Individual extracted entity item."""

    name: str
    entity_type: str
    confidence: float = 1.0
    value: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "entity_type": self.entity_type,
            "confidence": self.confidence,
            "value": self.value or self.name,
        }


@dataclass
class ExtractedEntities:
    """Structured container holding all extracted entities grouped by category."""

    people: List[str] = field(default_factory=list)
    organizations: List[str] = field(default_factory=list)
    locations: List[str] = field(default_factory=list)
    dates: List[str] = field(default_factory=list)
    times: List[str] = field(default_factory=list)
    phone_numbers: List[str] = field(default_factory=list)
    urls: List[str] = field(default_factory=list)
    money: List[str] = field(default_factory=list)
    reference_ids: List[str] = field(default_factory=list)
    keywords: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, List[str]]:
        return {
            "people": self.people,
            "organizations": self.organizations,
            "locations": self.locations,
            "dates": self.dates,
            "times": self.times,
            "phone_numbers": self.phone_numbers,
            "urls": self.urls,
            "money": self.money,
            "reference_ids": self.reference_ids,
            "keywords": self.keywords,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ExtractedEntities":
        if not data or not isinstance(data, dict):
            return cls()
        return cls(
            people=list(data.get("people", [])),
            organizations=list(data.get("organizations", [])),
            locations=list(data.get("locations", [])),
            dates=list(data.get("dates", [])),
            times=list(data.get("times", [])),
            phone_numbers=list(data.get("phone_numbers", [])),
            urls=list(data.get("urls", [])),
            money=list(data.get("money", [])),
            reference_ids=list(data.get("reference_ids", [])),
            keywords=list(data.get("keywords", [])),
        )

    def merge(self, other: Optional["ExtractedEntities"]) -> "ExtractedEntities":
        """Merge another ExtractedEntities instance into a new combined instance with deduplication."""
        if not other:
            return self

        def _unique_combine(list1: List[str], list2: List[str]) -> List[str]:
            seen = set()
            result = []
            for item in list1 + list2:
                cleaned = item.strip() if isinstance(item, str) else str(item)
                if cleaned and cleaned.lower() not in seen:
                    seen.add(cleaned.lower())
                    result.append(cleaned)
            return result

        return ExtractedEntities(
            people=_unique_combine(self.people, other.people),
            organizations=_unique_combine(self.organizations, other.organizations),
            locations=_unique_combine(self.locations, other.locations),
            dates=_unique_combine(self.dates, other.dates),
            times=_unique_combine(self.times, other.times),
            phone_numbers=_unique_combine(self.phone_numbers, other.phone_numbers),
            urls=_unique_combine(self.urls, other.urls),
            money=_unique_combine(self.money, other.money),
            reference_ids=_unique_combine(self.reference_ids, other.reference_ids),
            keywords=_unique_combine(self.keywords, other.keywords),
        )
