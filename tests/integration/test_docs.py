"""The examples in the documents work."""

import re
from pathlib import Path

import pytest
from django import forms
from django.template import engines
from django.test import RequestFactory
from django.urls import reverse

DOCS = Path(__file__).parents[2] / "docs"


def examples(name: str, language: str) -> list[str]:
    return re.findall(rf"```{language}\n(.*?)```", (DOCS / name).read_text("utf-8"), re.DOTALL)


@pytest.fixture
def own_templates(tmp_path, settings):
    settings.TEMPLATES = [{**settings.TEMPLATES[0], "DIRS": [tmp_path]}]
    return tmp_path


def test_a_footer_on_every_page_for_visitors(accounts, visitor, own_templates):
    (own_templates / "account").mkdir()
    (own_templates / "account/base_entrance.html").write_text(examples("installation.md", "django")[0], "utf-8")
    for page in ("account_login", "account_signup", "account_reset_password"):
        assert "<footer>Bookshop Ltd</footer>" in visitor.get(reverse(page)).text


def test_a_page_of_the_project(accounts, own_templates):
    class Form(forms.Form):
        topics = forms.CharField()

    (own_templates / "newsletter.html").write_text(examples("installation.md", "django")[1], "utf-8")
    html = engines["django"].get_template("newsletter.html").render({"form": Form()}, RequestFactory().get("/"))
    assert 'name="topics"' in html
    assert "aa-button" in html


def test_the_options():
    from allauth_tabler.conf import DEFAULTS

    text = (DOCS / "options.md").read_text("utf-8")
    assert set(re.findall(r"^\| `(\w+)`", text, re.MULTILINE)) == set(DEFAULTS)


def test_links_between_the_documents():
    root = DOCS.parent
    for path in [root / "README.md", root / "CHANGELOG.md", *DOCS.glob("*.md"), *(root / "specs").rglob("*.md")]:
        for link in re.findall(r"\]\((?!http|#)([^)#]+)", path.read_text("utf-8")):
            assert (path.parent / link).exists(), f"{path.name}: {link}"
