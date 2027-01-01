"""The pages in use, against a running server."""

import re

import pytest
from allauth.mfa.models import Authenticator
from demo.data import PASSWORD, fill
from django.contrib.auth.models import User
from django.core.cache import cache
from playwright.sync_api import Page, expect
from states import totp_code

from .conftest import BROWSER


@pytest.fixture
def site(live_server, transactional_db, settings, new_page):
    cache.clear()
    fill()
    page = new_page(base_url=live_server.url.replace("127.0.0.1", "localhost"))
    yield page
    page.goto("about:blank")


def sign_in(page: Page, name: str) -> None:
    page.goto("/accounts/login/")
    page.get_by_label("Email", exact=True).fill(f"{name}@example.com")
    page.get_by_label("Password", exact=True).fill(PASSWORD)
    page.get_by_role("button", name="Sign In", exact=True).click()


def test_sign_in_and_out(site):
    sign_in(site, "ada")
    expect(site.get_by_role("heading", name="Email Addresses")).to_be_visible()
    expect(site.get_by_role("status")).to_contain_text("Successfully signed in as ada")
    site.get_by_role("banner").get_by_role("link", name="Sign Out").click()
    site.get_by_role("button", name="Sign Out").click()
    expect(site.get_by_role("heading", name="Sign Out")).to_have_count(0)


def test_a_wrong_password(site):
    site.goto("/accounts/login/")
    site.get_by_label("Email", exact=True).fill("ada@example.com")
    site.get_by_label("Password", exact=True).fill("wrong")
    site.keyboard.press("Enter")
    expect(site.get_by_role("alert")).to_contain_text("are not correct")


def test_sign_up_with_a_code(site):
    site.goto("/accounts/signup/")
    site.get_by_label("Email", exact=True).fill("grace@example.com")
    site.get_by_label("Password", exact=True).fill(PASSWORD)
    site.get_by_label("Password (again)", exact=True).fill(PASSWORD)
    site.get_by_role("button", name="Sign Up", exact=True).click()
    site.get_by_label("Code", exact=True).fill("ABC-DEF")
    site.get_by_role("button", name="Confirm").click()
    expect(site.get_by_role("banner")).to_contain_text("grace")
    assert User.objects.filter(email="grace@example.com").exists()


def test_an_address_is_removed_after_a_question(site):
    sign_in(site, "ada")
    site.get_by_label(re.compile("countess@example.com")).check()
    site.once("dialog", lambda dialog: dialog.accept())
    site.get_by_role("button", name="Remove").click()
    expect(site.get_by_label(re.compile("countess@example.com"))).to_have_count(0)


def test_an_authenticator_app(site):
    sign_in(site, "mfa")
    site.get_by_label("Code", exact=True).fill(totp_code())
    site.get_by_role("button", name="Sign In", exact=True).click()
    site.get_by_role("button", name="Don't Trust").click()
    expect(site.get_by_role("banner")).to_contain_text("mfa")


@pytest.mark.skipif(BROWSER != "chromium", reason="Only Chromium has a virtual security key")
def test_a_passkey(site):
    session = site.context.new_cdp_session(site)
    session.send("WebAuthn.enable")
    options = {"protocol": "ctap2", "transport": "internal", "hasResidentKey": True, "hasUserVerification": True}
    options |= {"isUserVerified": True, "automaticPresenceSimulation": True}
    session.send("WebAuthn.addVirtualAuthenticator", {"options": options})

    sign_in(site, "ben")
    site.get_by_role("link", name="Two-Factor Authentication").click()
    site.get_by_role("link", name="Add").click()
    password, passwordless = site.get_by_label("Password", exact=True), site.get_by_label("Passwordless")
    expect(password.or_(passwordless)).to_be_visible()
    if password.is_visible():
        password.fill(PASSWORD)
        site.get_by_role("button", name="Confirm").click()
    passwordless.check()
    site.get_by_role("button", name="Add").click()
    expect(site.get_by_role("heading", name="Recovery Codes")).to_be_visible()
    assert Authenticator.objects.filter(user__username="ben", type=Authenticator.Type.WEBAUTHN).exists()

    site.context.clear_cookies()
    site.goto("/accounts/login/")
    site.get_by_role("button", name="Sign in with a passkey").click()
    expect(site.get_by_role("banner")).to_contain_text("ben")
