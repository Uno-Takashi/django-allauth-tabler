"""System checks for the settings."""

from collections.abc import Iterator
from typing import Any

from django.apps import apps
from django.core.checks import CheckMessage, Error, Warning, register

from .conf import CHOICES, DEFAULTS, SETTING, given


@register
def check_order(app_configs: Any = None, **kwargs: Any) -> list[CheckMessage]:
    """The theme stands before `allauth`."""
    names = [config.name for config in apps.get_app_configs()]
    if "allauth" in names and names.index("allauth") < names.index("allauth_tabler"):
        return [
            Error(
                "'allauth_tabler' stands after 'allauth' in INSTALLED_APPS, so the pages keep allauth's look.",
                hint="Move 'allauth_tabler' before 'allauth'.",
                id="allauth_tabler.E001",
            )
        ]
    return []


@register
def check_options(app_configs: Any = None, **kwargs: Any) -> list[CheckMessage]:
    return list(_wrong_options())


def _wrong_options() -> Iterator[CheckMessage]:
    for name, value in given().items():
        if name not in DEFAULTS:
            yield Warning(
                f"{SETTING} has the unknown option {name!r}.",
                hint=f"The options are {', '.join(sorted(DEFAULTS))}.",
                id="allauth_tabler.W001",
            )
        elif name in CHOICES and value not in CHOICES[name]:
            yield Error(
                f"{SETTING}[{name!r}] is {value!r}.",
                hint=f"It can be {', '.join(map(repr, CHOICES[name]))}.",
                id="allauth_tabler.E002",
            )
        elif name == "STYLESHEETS" and isinstance(value, str):
            yield Error(
                f"{SETTING}['STYLESHEETS'] is a string, not a list.",
                hint=f"Write [{value!r}].",
                id="allauth_tabler.E003",
            )
