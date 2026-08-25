from backend.domain.ports.app_driver import Screen
from backend.infrastructure.driver.screens import FLOWS


class SimulatedAppDriver:
    """A fake mobile app. One instance per run, holds its own navigation state."""

    def __init__(self, flow: str) -> None:
        if flow not in FLOWS:
            raise ValueError(f"unknown flow {flow!r}, known: {sorted(FLOWS)}")
        self._flow = FLOWS[flow]
        self._current = self._flow.start
        self._history: list[str] = []
        self._inputs: dict[str, str] = {}

    def observe(self) -> Screen:
        screen = self._flow.screens[self._current]
        return Screen(name=screen.name, elements=list(screen.elements))

    def tap(self, element_id: str) -> None:
        screen = self._flow.screens[self._current]
        self._require(screen, element_id)
        target = screen.on_tap.get(element_id)
        if target is None:
            return
        self._history.append(self._current)
        self._current = target

    def type(self, element_id: str, text: str) -> None:
        screen = self._flow.screens[self._current]
        self._require(screen, element_id)
        self._inputs[element_id] = text

    def back(self) -> None:
        if self._history:
            self._current = self._history.pop()

    def _require(self, screen, element_id: str) -> None:
        ids = [e.id for e in screen.elements]
        if element_id not in ids:
            raise ValueError(
                f"no element {element_id!r} on screen {screen.name!r}, available: {ids}"
            )
