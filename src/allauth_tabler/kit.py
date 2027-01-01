"""What is particular to Tabler."""

from collections.abc import Callable
from typing import Any

# Option: its default and the values that it can have
OPTIONS: dict[str, tuple[Any, tuple[str, ...]]] = {}

# The class of a form field, by `kind` in the template tags
WIDGETS = {
    "text": "form-control",
    "file": "form-control",
    "checkbox": "form-check-input",
    "select": "form-select",
    "textarea": "form-control",
    "invalid": "is-invalid",
}


def stylesheet(option: Callable[[str], Any]) -> str:
    return "allauth_tabler/css/tabler.css"
