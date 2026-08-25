from backend.domain.model.test_run import Verdict
from backend.domain.ports.app_driver import AppDriver
from backend.infrastructure.settings import settings


class OpenRouterAgent:
    """NOT IMPLEMENTED. This is the piece you build.

    You get:
      - `instruction`: the check in plain English.
      - `driver`: the app under test. `observe()` returns the current screen,
        `tap(id)`, `type(id, text)` and `back()` act on it. It raises ValueError
        if you touch an element that is not on the current screen.
      - `settings.openrouter_*`: credentials and model for the OpenAI-compatible
        chat completions endpoint at `{base_url}/chat/completions`.

    You must return a `Verdict(outcome, reasoning, steps)`.
    """

    def __init__(self) -> None:
        self._model = settings.openrouter_model
        self._base_url = settings.openrouter_base_url
        self._api_key = settings.openrouter_api_key

    async def run(self, instruction: str, driver: AppDriver) -> Verdict:
        # TODO: look at the screen, decide an action, act, repeat, then conclude.
        raise NotImplementedError("OpenRouterAgent.run is not implemented yet")
