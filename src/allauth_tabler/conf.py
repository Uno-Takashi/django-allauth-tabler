"""The options in the setting `ALLAUTH_TABLER`."""

from typing import Any

from django.conf import settings

from .kit import OPTIONS as KIT_OPTIONS

SETTING = "ALLAUTH_TABLER"
SCHEMES = ("auto", "light", "dark")

DEFAULTS: dict[str, Any] = {
    # Shown above the forms. By default the name of the site, or the host of the request.
    "SITE_NAME": None,
    # The address of a picture, or its name among the static files
    "LOGO": None,
    # Where the name and the logo lead to
    "HOME_URL": "/",
    # "auto" follows the system of the visitor.
    "COLOR_SCHEME": "auto",
    # Own stylesheets, loaded after that of the theme: addresses, or names among the static files
    "STYLESHEETS": (),
    **{name: default for name, (default, _) in KIT_OPTIONS.items()},
}
# The values that an option can have, for those that have a list
CHOICES: dict[str, tuple[str, ...]] = {
    "COLOR_SCHEME": SCHEMES,
    **{name: choices for name, (_, choices) in KIT_OPTIONS.items()},
}


def given() -> dict[str, Any]:
    return getattr(settings, SETTING, None) or {}


def option(name: str) -> Any:
    return given().get(name, DEFAULTS[name])
