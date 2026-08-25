"""The app under test, as data.

Each flow is a small screen graph. `on_tap` maps an element id to the screen
you land on. See skills/add-screen/SKILL.md to add one.
"""

from dataclasses import dataclass, field

from backend.domain.ports.app_driver import Element


@dataclass(frozen=True)
class ScreenDef:
    name: str
    elements: list[Element]
    on_tap: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class FlowDef:
    start: str
    screens: dict[str, ScreenDef]


LOGIN = FlowDef(
    start="login",
    screens={
        "login": ScreenDef(
            name="login",
            elements=[
                Element(id="email", type="input", label="Email"),
                Element(id="password", type="input", label="Password"),
                Element(id="submit", type="button", label="Log in"),
            ],
            on_tap={"submit": "home"},
        ),
        "home": ScreenDef(
            name="home",
            elements=[
                Element(id="greeting", type="text", label="Welcome back"),
                Element(id="orders", type="button", label="My orders"),
                Element(id="logout", type="button", label="Log out"),
            ],
            on_tap={"logout": "login"},
        ),
    },
)

CHECKOUT = FlowDef(
    start="cart",
    screens={
        "cart": ScreenDef(
            name="cart",
            elements=[
                Element(id="item", type="text", label="1 x Blue Shirt, 29.00"),
                Element(id="checkout", type="button", label="Checkout"),
            ],
            on_tap={"checkout": "payment"},
        ),
        "payment": ScreenDef(
            name="payment",
            elements=[
                Element(id="card", type="input", label="Card number"),
                Element(id="pay", type="button", label="Pay now"),
            ],
            on_tap={"pay": "payment"},
        ),
        "confirmation": ScreenDef(
            name="confirmation",
            elements=[
                Element(id="receipt", type="text", label="Order confirmed"),
                Element(id="done", type="button", label="Done"),
            ],
        ),
    },
)

FLOWS: dict[str, FlowDef] = {"login": LOGIN, "checkout": CHECKOUT}
