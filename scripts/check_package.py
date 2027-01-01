"""Checks the installed package in a new, empty project that follows the README.

    python scripts/check_package.py EMPTY_FOLDER

`uv run nox -s package` builds the wheel, installs it with nothing but its dependencies and runs this.
"""

import os
import re
import subprocess
import sys
from importlib.metadata import metadata
from pathlib import Path

PRODUCTION = """
INSTALLED_APPS = ["allauth_tabler", *INSTALLED_APPS, "allauth", "allauth.account"]
MIDDLEWARE += ["allauth.account.middleware.AccountMiddleware"]
AUTHENTICATION_BACKENDS = ["allauth.account.auth_backends.AuthenticationBackend"]
DEBUG = False
ALLOWED_HOSTS = ["*"]
STATIC_ROOT = BASE_DIR / "collected"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.ManifestStaticFilesStorage"},
}
ALLAUTH_TABLER = {"SITE_NAME": "Bookshop"}
"""
URLS = """
from django.urls import include, path

urlpatterns = [path("accounts/", include("allauth.urls"))]
"""


def manage(folder: Path, *arguments: str) -> None:
    subprocess.run([sys.executable, "-W", "error", "manage.py", *arguments], cwd=folder, check=True)


def create_project(folder: Path) -> None:
    subprocess.run([sys.executable, "-m", "django", "startproject", "shop", str(folder)], check=True)
    with (folder / "shop" / "settings.py").open("a", encoding="utf-8") as settings:
        settings.write(PRODUCTION)
    (folder / "shop" / "urls.py").write_text(URLS, encoding="utf-8")
    manage(folder, "check", "--fail-level", "WARNING")
    manage(folder, "migrate", "--verbosity", "0")
    manage(folder, "collectstatic", "--no-input", "--verbosity", "0")


def check_installation() -> None:
    import allauth_tabler

    assert "site-packages" in allauth_tabler.__file__, "This is not the installed package"
    description = metadata("django-allauth-tabler").get_payload()
    assert "](https://" in description
    assert not re.search(r"\]\((?!http)", description), "The page on PyPI has a link into the repository"


def check_page(html: str, folder: Path) -> None:
    assert "Bookshop" in html
    files = re.findall(r'href="(/static/allauth_tabler/[^"]+)"', html)
    assert files, "The page has no stylesheet of the theme"
    for url in files:
        file = folder / "collected" / url.removeprefix("/static/")
        assert re.search(r"\.[0-9a-f]{12}\.css$", url), f"{url} has no hash"
        css = file.read_text(encoding="utf-8")
        for name in re.findall(r"url\((?![\"']?(?:data:|#))[\"']?([^\"')]+)", css):
            assert (file.parent / name.partition("#")[0].partition("?")[0]).is_file(), f"{name} does not exist"


def main() -> None:
    folder = Path(sys.argv[1]).resolve()
    create_project(folder)
    sys.path.insert(0, str(folder))
    os.environ["DJANGO_SETTINGS_MODULE"] = "shop.settings"
    import django

    django.setup()
    from django.contrib.auth.models import User
    from django.test import Client

    check_installation()
    visitor, user = Client(), Client()
    user.force_login(
        User.objects.create_user("ada", "ada@example.com"), "allauth.account.auth_backends.AuthenticationBackend"
    )
    pages = [
        *((visitor, page) for page in ("login/", "signup/", "password/reset/")),
        *((user, page) for page in ("email/", "logout/", "password/set/")),
    ]
    for client, page in pages:
        response = client.get(f"/accounts/{page}")
        assert response.status_code == 200, f"/accounts/{page}: {response.status_code}"
        check_page(response.text, folder)
    print(f"Django {django.get_version()}: {len(pages)} pages.")


if __name__ == "__main__":
    main()
