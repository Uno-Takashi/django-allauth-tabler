import pytest
from django.core.checks import run_checks
from django.template import Context
from django.test import RequestFactory

from allauth_tabler import conf
from allauth_tabler.templatetags import allauth_tabler as tags


@pytest.fixture
def options(db, settings):
    def change(**values):
        settings.ALLAUTH_TABLER = values

    change()
    return change


def test_defaults(options, db):
    theme = tags.theme(Context({"request": RequestFactory().get("/")}))
    assert theme["site_name"] == "example.com"
    assert theme["home_url"] == "/"
    assert theme["scheme"] == ""
    assert theme["logo"] == ""
    assert len(theme["stylesheets"]) == 1


def test_a_page_without_a_request_has_no_name(options):
    assert tags.theme(Context())["site_name"] == ""


def test_own_values(options):
    options(
        SITE_NAME="Shop",
        LOGO="shop/logo.svg",
        HOME_URL="/start/",
        COLOR_SCHEME="dark",
        STYLESHEETS=["shop/login.css", "https://example.com/a.css"],
    )
    theme = tags.theme(Context())
    assert theme["site_name"] == "Shop"
    assert theme["logo"] == "/static/shop/logo.svg"
    assert theme["home_url"] == "/start/"
    assert theme["scheme"] == "dark"
    assert theme["stylesheets"][1:] == ["/static/shop/login.css", "https://example.com/a.css"]


def test_the_name_can_be_left_out(options):
    options(SITE_NAME="")
    assert tags.theme(Context({"request": RequestFactory().get("/")}))["site_name"] == ""


def messages() -> list[str]:
    """What `manage.py check` says about the theme."""
    return [message.id for message in run_checks() if message.id.startswith("allauth_tabler.")]


def test_checks_accept_the_defaults(options):
    options(**conf.DEFAULTS)
    assert messages() == []


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        ({"SITENAME": "Shop"}, "allauth_tabler.W001"),
        ({"COLOR_SCHEME": "black"}, "allauth_tabler.E002"),
        ({"STYLESHEETS": "shop/login.css"}, "allauth_tabler.E003"),
    ],
)
def test_checks_find_mistakes(options, values, expected):
    options(**values)
    assert messages() == [expected]


def test_checks_find_the_wrong_order(options, settings):
    others = [name for name in settings.INSTALLED_APPS if name != "allauth_tabler"]
    settings.INSTALLED_APPS = [*others, "allauth_tabler"]
    assert messages() == ["allauth_tabler.E001"]
