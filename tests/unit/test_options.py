import pytest
from django.template import Context
from django.test import RequestFactory

from allauth_tabler import checks, conf
from allauth_tabler.templatetags import allauth_tabler as tags


@pytest.fixture
def options(settings):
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


def test_checks_accept_the_defaults(options):
    options(**conf.DEFAULTS)
    assert checks.check_options() == []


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
    assert [message.id for message in checks.check_options()] == [expected]


def test_checks_accept_this_order():
    assert checks.check_order() == []


def test_checks_find_the_wrong_order(monkeypatch):
    class App:
        def __init__(self, name):
            self.name = name

    monkeypatch.setattr(checks.apps, "get_app_configs", lambda: [App("allauth"), App("allauth_tabler")])
    assert [message.id for message in checks.check_order()] == ["allauth_tabler.E001"]
