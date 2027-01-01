import pytest
from django import forms
from django.contrib.auth.models import AnonymousUser
from django.template import Context
from django.test import RequestFactory

from allauth_tabler.kit import WIDGETS
from allauth_tabler.templatetags import allauth_tabler as tags


class Everything(forms.Form):
    text = forms.CharField()
    marked = forms.CharField(widget=forms.TextInput(attrs={"class": "own"}))
    long = forms.CharField(widget=forms.Textarea)
    one = forms.ChoiceField(choices=[("a", "A")])
    radio = forms.ChoiceField(choices=[("a", "A")], widget=forms.RadioSelect)
    several = forms.MultipleChoiceField(choices=[("a", "A")], widget=forms.CheckboxSelectMultiple)
    yes = forms.BooleanField()
    file = forms.FileField()


@pytest.mark.parametrize(
    ("name", "kind"),
    [
        ("text", "text"),
        ("long", "textarea"),
        ("one", "select"),
        ("radio", "choices"),
        ("several", "choices"),
        ("yes", "checkbox"),
        ("file", "file"),
    ],
)
def test_kind(name, kind):
    assert tags.kind(Everything()[name]) == kind


@pytest.mark.parametrize("name", ["text", "long", "one", "yes", "file"])
def test_each_widget_has_its_class(name):
    field = Everything()[name]
    expected = WIDGETS.get(tags.kind(field), "")
    html = tags.styled(field)
    assert f'class="{expected}"' in html if expected else "class=" not in html


def test_the_class_of_the_form_stays():
    expected = f"own {WIDGETS.get('text', '')}".strip()
    assert f'class="{expected}"' in tags.styled(Everything()["marked"])


def test_logos():
    assert "<svg" in tags.provider_icon("github")
    assert tags.provider_icon("no-such-provider") == ""
    assert tags.provider_icon(None) == ""


def entries(path, name):
    request = RequestFactory().get(path)
    request.user = AnonymousUser()
    return tags.menu(Context({"request": request}), name)


def test_the_menu_marks_the_page():
    current = [entry.url for entry in entries("/accounts/2fa/totp/activate/", "manage") if entry.is_current]
    assert current == ["/accounts/2fa/"]


def test_a_page_of_an_app_that_is_not_installed_is_left_out(settings):
    settings.ROOT_URLCONF = "allauth.account.urls"
    assert [entry.label for entry in entries("/", "manage")] == ["Change Email", "Change Password"]


def test_the_menu_is_translated():
    from django.utils.translation import override

    with override("de"):
        labels = [entry.label for entry in entries("/", "entrance")]
    assert labels[1] == "Registrieren"
