"""What has to change here when allauth changes."""

import re
from pathlib import Path

import allauth

import allauth_tabler

THEIRS = Path(allauth.__file__).parent / "templates"
OURS = Path(allauth_tabler.__file__).parent / "templates"


def test_every_element_and_layout_is_covered():
    for folder in ("allauth/elements", "allauth/layouts"):
        theirs, ours = ({path.name for path in (root / folder).iterdir()} for root in (THEIRS, OURS))
        missing = theirs - ours
        assert not missing, f"allauth has new templates in {folder}: {missing}"


def test_the_blocks_of_the_layouts_are_there():
    for name in ("base", "entrance", "manage"):
        blocks = [
            set(re.findall(r"{% block (\w+)", (root / f"allauth/layouts/{name}.html").read_text("utf-8")))
            for root in (THEIRS, OURS)
        ]
        assert blocks[0] <= blocks[1]


def test_no_other_page_has_visible_fields_outside_of_the_elements():
    """These forms have hidden fields or none."""
    known = {
        "idp/oidc/authorization_form.html",
        "idp/oidc/device_authorization_confirm_form.html",
        "idp/oidc/logout.html",
        "mfa/recovery_codes/generate.html",
        "mfa/totp/deactivate_form.html",
    }
    found = {
        path.relative_to(THEIRS).as_posix()
        for path in THEIRS.rglob("*.html")
        if "elements" not in path.parts and re.search(r"{{ *form(\.as_\w+)? *}}", path.read_text("utf-8"))
    }
    assert found <= known
