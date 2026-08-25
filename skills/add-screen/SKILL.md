---
name: add-screen
description: Add a screen or a flow to the simulated app. Use when the app under test needs a new screen, a new element, or a whole new flow to exercise.
---

# Add a screen

The simulated app lives in `backend/infrastructure/driver/screens.py`. It is plain data. No logic, no branching, no conditionals.

## Model

- `Element(id, type, label)` is one thing on a screen. `type` is `input`, `button`, or `text`.
- `ScreenDef(name, elements, on_tap)` is one screen. `on_tap` maps a button id to the screen you land on after tapping it.
- `FlowDef(start, screens)` is a named journey. `screens` maps screen name to `ScreenDef`.
- `FLOWS` maps the flow name used by the API to its `FlowDef`.

A button with no entry in `on_tap` does nothing when tapped. That is a valid state to model.

## Add a screen to an existing flow

1. Define the screen and add it to that flow's `screens` dict.
2. Point an existing button at it through that screen's `on_tap`.

```python
SETTINGS = ScreenDef(
    name="settings",
    elements=[
        Element(id="title", type="text", label="Settings"),
        Element(id="back", type="button", label="Back"),
    ],
    on_tap={"back": "home"},
)
```

Then in the flow that should reach it:

```python
LOGIN = FlowDef(
    start="login",
    screens={"login": LOGIN_SCREEN, "home": HOME, "settings": SETTINGS},
)
```

and add `"settings": "settings"` to the `on_tap` of whichever screen has the button.

## Add a new flow

1. Build the `ScreenDef`s.
2. Build the `FlowDef` with the screen you start on.
3. Register it in `FLOWS` under the name callers will pass as `flow`.

```python
FLOWS = {"login": LOGIN, "checkout": CHECKOUT, "settings": SETTINGS_FLOW}
```

## Rules

- Element ids are unique within a screen. They are what `tap` and `type` address.
- Every screen named in an `on_tap` must exist in the same flow, otherwise the driver raises at runtime.
- `SimulatedAppDriver` rejects a `tap` or `type` on an element that is not on the current screen. Do not add code to soften that.
- Do not import anything from `backend/application` or `backend/api` here.

## Check it

```bash
uv run pytest
```

Add a test in `backend/tests/` that walks the new screens with `SimulatedAppDriver` and asserts where you land.
