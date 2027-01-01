"""The accounts of the example."""

import hashlib

from allauth.account.models import EmailAddress
from allauth.mfa.models import Authenticator
from allauth.mfa.recovery_codes.internal.auth import RecoveryCodes
from allauth.mfa.totp.internal.auth import TOTP
from allauth.socialaccount.models import SocialAccount
from django.apps import apps
from django.contrib.auth.models import User
from fido2.cose import ES256
from fido2.utils import websafe_encode
from fido2.webauthn import AttestationObject, AttestedCredentialData, AuthenticatorData

PASSWORD = "correct horse battery"
# The key of the authenticator app of `mfa@example.com`
TOTP_SECRET = "JBSWY3DPEHPK3PXP"


def make_user(name: str) -> User:
    email = f"{name}@example.com"
    user = User.objects.create_user(name, email, PASSWORD)
    EmailAddress.objects.create(user=user, email=email, primary=True, verified=True)
    return user


def fill() -> None:
    """`ada` with several addresses and accounts, `mfa` with all second factors, `ben` with nothing."""
    ada, mfa = make_user("ada"), make_user("mfa")
    make_user("ben")
    EmailAddress.objects.create(user=ada, email="ada.lovelace@analytical-engine.example.org", verified=False)
    EmailAddress.objects.create(user=ada, email="countess@example.com", verified=True)
    for provider, uid, extra in (
        ("github", "1815", {"login": "ada", "name": "Ada Lovelace"}),
        ("google", "1852", {"email": "ada@example.com", "name": "Ada Lovelace"}),
    ):
        SocialAccount.objects.create(user=ada, provider=provider, uid=uid, extra_data=extra)

    TOTP.activate(mfa, TOTP_SECRET)
    RecoveryCodes.activate(mfa)
    for name, is_passkey in (("Laptop", True), ("Blue key", False), ("Old key", None)):
        add_key(mfa, name, is_passkey)

    if apps.is_installed("allauth.idp.oidc"):
        add_client("reading-list", "Reading list", "confidential", "authorization_code")
        add_client("television", "Television", "public", "urn:ietf:params:oauth:grant-type:device_code")


def add_client(identifier: str, name: str, client_type: str, grant: str) -> None:
    """An application that lets people sign in with their account here."""
    client = apps.get_model("allauth_idp_oidc", "Client")(
        id=identifier, name=name, type=client_type, skip_consent=False
    )
    client.set_secret("example")
    client.set_scopes(["openid", "profile", "email"])
    client.set_default_scopes(["openid"])
    client.set_redirect_uris([f"https://{identifier}.example.com/callback"])
    client.set_response_types(["code"])
    client.set_grant_types([grant])
    client.save()


def add_key(user: User, name: str, is_passkey: bool | None) -> None:
    """A security key for the list, without its private key."""
    identifier = name.encode()
    public_key = ES256({1: 2, 3: -7, -1: 1, -2: bytes(32), -3: bytes(32)})
    data = AuthenticatorData.create(
        hashlib.sha256(b"localhost").digest(),
        AuthenticatorData.FLAG.UP | AuthenticatorData.FLAG.AT,
        0,
        AttestedCredentialData.create(bytes(16), identifier, public_key),
    )
    credential = {
        "id": websafe_encode(identifier),
        "rawId": websafe_encode(identifier),
        "type": "public-key",
        "response": {
            "clientDataJSON": websafe_encode(
                b'{"type": "webauthn.create", "challenge": "", "origin": "http://localhost"}'
            ),
            "attestationObject": websafe_encode(AttestationObject.create("none", data, {})),
        },
        "clientExtensionResults": {} if is_passkey is None else {"credProps": {"rk": is_passkey}},
    }
    Authenticator.objects.create(
        user=user, type=Authenticator.Type.WEBAUTHN, data={"name": name, "credential": credential}
    )
