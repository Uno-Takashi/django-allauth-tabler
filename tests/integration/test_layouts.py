import pytest
from django.contrib.messages import constants
from django.template import Origin, RequestContext, engines
from django.template.base import Template
from django.test import RequestFactory, override_settings
from django.urls import reverse
from states import STATES, sign_in


def render(source: str, **context) -> str:
    engine = engines["django"].engine
    template = Template(source, Origin("test.html", "test.html"), engine=engine)
    values = RequestContext(RequestFactory().get("/"))
    with values.bind_template(template):
        values.update(context)
        return template._render(values)


@pytest.mark.parametrize(
    ("level", "role"), [(constants.INFO, "status"), (constants.SUCCESS, "status"), (constants.ERROR, "alert")]
)
def test_messages(level, role):
    from django.contrib.messages.storage.base import Message

    html = render('{% include "allauth_tabler/messages.html" %}', messages=[Message(level, "<b>Saved</b>")])
    assert f'role="{role}"' in html
    assert "&lt;b&gt;Saved" in html


def test_languages(accounts, visitor):
    html = visitor.get(reverse("account_login"), headers={"accept-language": "ar"}).text
    assert '<html lang="ar" dir="rtl">' in html


def test_a_fixed_colour_scheme(accounts, visitor):
    with override_settings(ALLAUTH_TABLER={"COLOR_SCHEME": "dark"}):
        html = visitor.get(reverse("account_login")).text
    assert 'data-scheme="dark"' in html
    assert 'content="dark"' in html


def test_a_logo_has_the_name_as_its_text(accounts, visitor):
    with override_settings(ALLAUTH_TABLER={"SITE_NAME": "Shop", "LOGO": "/logo.svg"}):
        assert '<img src="/logo.svg" alt="Shop">' in visitor.get(reverse("account_login")).text


def test_no_empty_frame_without_a_name(accounts, visitor):
    with override_settings(ALLAUTH_TABLER={"SITE_NAME": ""}):
        assert "aa-brand" not in visitor.get(reverse("account_login")).text


def test_own_stylesheets_come_last(accounts, visitor):
    with override_settings(ALLAUTH_TABLER={"STYLESHEETS": ["own.css"]}):
        html = visitor.get(reverse("account_login")).text
    assert html.index("/allauth_tabler/css/") < html.index("/static/own.css")


def test_the_menu_of_an_account(accounts, visitor):
    sign_in(visitor, "ada")
    html = visitor.get(reverse("account_email")).text
    assert html.count('aria-current="page"') == 1
    for name in ("account_change_password", "socialaccount_connections", "mfa_index", "usersessions_list"):
        assert f'href="{reverse(name)}"' in html
    assert f'href="{reverse("account_logout")}"' in html


def test_errors_belong_to_their_fields(accounts, visitor):
    html = STATES["signup-error"](visitor).html
    assert html.count('aria-invalid="true"') >= 2
    assert 'role="alert"' in html


def test_a_hidden_field_with_an_error_is_not_silent():
    from django import forms

    class Form(forms.Form):
        token = forms.CharField(widget=forms.HiddenInput)

    source = "{% load allauth %}{% element fields form=form %}{% endelement %}"
    assert "This field is required." in render(source, form=Form({}))
