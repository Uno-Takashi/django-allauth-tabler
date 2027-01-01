"""Every page of the example, with the theme and as allauth has it."""

import re
from html.parser import HTMLParser

import pytest
from django.core.cache import cache
from django.db import transaction
from django.template import engines
from django.test import Client
from states import STATES

FRAME = {"Messages", "Menu", "Change Email", "Change Password", "Account Connections", "Two-Factor Authentication"}
FRAME |= {"Sessions", "Sign In", "Sign Up", "Sign Out"}
# The time and the signature in an address
SIGNATURE = re.compile(r":\w{6}:[\w-]{43}(?=/)")


class Reader(HTMLParser):
    """What a page offers: its controls, addresses, scripts and texts."""

    def __init__(self, html: str) -> None:
        super().__init__()
        self.controls, self.links, self.texts, self.scripts, self.ids = [], set(), set(), [], []
        self._inside = ""
        self.feed(html)

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        self._inside = tag
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "a":
            self.links.add(attrs.get("href"))
        elif tag == "script":
            self.scripts.append((attrs.get("src"), attrs.get("data-allauth-onload")))
        elif tag in ("input", "button", "select", "textarea", "form"):
            value = None if attrs.get("name") in ("csrfmiddlewaretoken", "request") else attrs.get("value")
            if tag == "form":
                attrs.pop("id", None)
                attrs["action"] = SIGNATURE.sub("", attrs.get("action") or "")
            names = ("id", "name", "type", "form", "action", "method", "autocomplete", "placeholder")
            flags = tuple(flag in attrs for flag in ("checked", "required", "disabled", "readonly"))
            self.controls.append((tag, value, *(attrs.get(name) for name in names), *flags))

    def handle_data(self, data):
        text = " ".join(data.split()).removesuffix(":")
        if text and self._inside not in ("script", "style"):
            self.texts.add(text)


@pytest.fixture
def plain(settings):
    """allauth without the theme."""

    def switch():
        settings.INSTALLED_APPS = [name for name in settings.INSTALLED_APPS if name != "allauth_tabler"]
        for engine in engines.all():
            for loader in engine.engine.template_loaders:
                loader.reset()

    return switch


@pytest.mark.parametrize("name", STATES)
def test_nothing_is_lost(name, accounts, visitor, plain):
    with transaction.atomic():
        themed = STATES[name](visitor)
        transaction.set_rollback(True)
    cache.clear()
    plain()
    original = STATES[name](Client())

    assert "/allauth_tabler/css/" in themed.html
    assert "/allauth_tabler/css/" not in original.html
    ours, theirs = Reader(themed.html), Reader(original.html)
    volatile = {"totp-activate", "recovery-codes"}
    if name not in volatile:
        assert sorted(map(str, ours.controls)) == sorted(map(str, theirs.controls))
        missing = theirs.texts - ours.texts - FRAME
        assert not {text for text in missing if not is_in(text, themed.html)}
    assert ours.scripts == theirs.scripts
    assert len(ours.ids) == len(set(ours.ids)), "An id is there twice"


def is_in(text: str, html: str) -> bool:
    """Texts can be cut differently around elements."""
    return text in " ".join(re.sub(r"<[^>]+>", " ", html).split())


@pytest.mark.parametrize("name", STATES)
def test_the_frame(name, accounts, visitor):
    html = STATES[name](visitor).html
    assert html.lstrip().startswith("<!DOCTYPE html>")
    assert '<html lang="en">' in html
    assert len(re.findall(r"<main\b", html)) == 1
    assert len(re.findall(r"<h1\b", html)) == 1
    assert not re.search(r"\sstyle=|<style|\son[a-z]+=", html)
    assert not re.search(r"<script(?![^>]*(?:src=|application/json))", html)
