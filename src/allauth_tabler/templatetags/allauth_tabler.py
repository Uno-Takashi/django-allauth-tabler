"""What the templates of the theme need besides allauth's own tags."""

from typing import Any, NamedTuple

from django import forms, template
from django.contrib.sites.shortcuts import get_current_site
from django.forms.boundfield import BoundField
from django.template.loader import render_to_string
from django.templatetags.static import static
from django.urls import NoReverseMatch, reverse
from django.utils.html import format_html
from django.utils.safestring import SafeString, mark_safe
from django.utils.translation import gettext

from .._icons import ICONS
from ..conf import option
from ..kit import WIDGETS, stylesheet

register = template.Library()

# The entries of allauth's own menu
MANAGE = (
    ("account_email", "Change Email"),
    ("account_change_password", "Change Password"),
    ("socialaccount_connections", "Account Connections"),
    ("mfa_index", "Two-Factor Authentication"),
    ("usersessions_list", "Sessions"),
)
LOGOUT = (("account_logout", "Sign Out"),)
ENTRANCE = (("account_login", "Sign In"), ("account_signup", "Sign Up"))


class Entry(NamedTuple):
    url: str
    label: str
    is_current: bool


def _address(name: str) -> str:
    """Static files by name; addresses stay as they are."""
    return name if name.startswith(("/", "http://", "https://", "data:")) else static(name)


@register.simple_tag(takes_context=True)
def theme(context: template.Context) -> dict[str, Any]:
    """`{% theme as theme %}`: the options for the layouts."""
    request = context.get("request")
    name = option("SITE_NAME")
    if name is None:
        name = get_current_site(request).name if request else ""
    logo, scheme = option("LOGO"), option("COLOR_SCHEME")
    return {
        "site_name": name,
        "logo": _address(logo) if logo else "",
        "home_url": option("HOME_URL"),
        "scheme": "" if scheme == "auto" else scheme,
        "stylesheets": [static(stylesheet(option)), *map(_address, option("STYLESHEETS"))],
    }


@register.simple_tag(takes_context=True)
def menu(context: template.Context, name: str) -> list[Entry]:
    """The pages that exist in this project, as `allauth/layouts/base.html` of allauth lists them."""
    path = getattr(context.get("request"), "path", "")
    entries = []
    for view, label in {"manage": MANAGE, "logout": LOGOUT, "entrance": ENTRANCE}[name]:
        try:
            url = reverse(view)
        except NoReverseMatch:
            continue
        is_current = path == url or (name == "manage" and path.startswith(url))
        entries.append(Entry(url, gettext(label), is_current))
    return entries


@register.filter
def kind(field: BoundField) -> str:
    """`choices`, `checkbox`, `select`, `textarea`, `file` or `text`."""
    widget = field.field.widget
    if isinstance(widget, forms.RadioSelect | forms.CheckboxSelectMultiple):
        return "choices"
    if isinstance(widget, forms.CheckboxInput):
        return "checkbox"
    if isinstance(widget, forms.Select):
        return "select"
    if isinstance(widget, forms.Textarea):
        return "textarea"
    if isinstance(widget, forms.FileInput):
        return "file"
    return "text"


@register.filter
def styled(field: BoundField) -> SafeString:
    """The widget with the class of Tabler, beside the classes that the form gave it."""
    names = [field.field.widget.attrs.get("class"), WIDGETS.get(kind(field))]
    if field.errors:
        names.append(WIDGETS.get("invalid"))
    classes = " ".join(filter(None, names))
    return field.as_widget(attrs={"class": classes} if classes else None)


class FormElement:
    """A form that is shown with the element `fields` where a page has `{{ form }}`."""

    def __init__(self, form: forms.BaseForm) -> None:
        self._form = form

    def __getattr__(self, name: str) -> Any:
        return getattr(self._form, name)

    def __str__(self) -> SafeString:
        return render_to_string("allauth/elements/fields.html", {"attrs": {"form": self._form}})


@register.filter
def as_element(form: forms.BaseForm) -> FormElement:
    return FormElement(form)


@register.simple_tag
def provider_icon(provider_id: str | None) -> str:
    """The logo of a provider from Simple Icons, or nothing."""
    path = ICONS.get(provider_id or "")
    if path is None:
        return ""
    return format_html(
        '<svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor" aria-hidden="true"><path d="{}"/></svg>',
        mark_safe(path),  # noqa: S308
    )
