from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Element:
    id: str
    type: str
    label: str | None = None


@dataclass(frozen=True)
class Screen:
    name: str
    elements: list[Element]

    def to_dict(self) -> dict:
        return {
            "screen": self.name,
            "elements": [
                {"id": e.id, "type": e.type, "label": e.label} for e in self.elements
            ],
        }


class AppDriver(Protocol):
    """Controls the app under test. One session per run."""

    def observe(self) -> Screen:
        """Current screen and what is on it."""
        ...

    def tap(self, element_id: str) -> None: ...

    def type(self, element_id: str, text: str) -> None: ...

    def back(self) -> None: ...
